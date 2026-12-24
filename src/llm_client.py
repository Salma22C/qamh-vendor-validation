import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
import time
from src.schema import SupplierExtraction
from google.genai import errors
import logging
from datetime import datetime, timezone
from google.genai import types
from src.lookup_tool import lookup_vendor
import uuid



# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load environment variables from .env
load_dotenv(PROJECT_ROOT / ".env")

# Load application configuration
with open(PROJECT_ROOT / "config.json", "r", encoding="utf-8") as file:
    CONFIG = json.load(file)

# Read Gemini API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the environment.")


# Initialize Gemini client
client = genai.Client(
    api_key=API_KEY,
    http_options={
        "timeout": CONFIG["timeout"] * 1000
    }
)

# Get model name from configuration
MODEL = CONFIG["model"]
LOOKUP_TOOL = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="lookup_vendor",
            description=(
                "Search the vendor master for existing suppliers "
                "using tax ID, IBAN, and legal name."
            ),
            parameters={
                "type": "OBJECT",
                "properties": {
                    "tax_id": {
                        "type": "STRING",
                        "description": "Supplier tax identification number."
                    },
                    "iban": {
                        "type": "STRING",
                        "description": "Supplier bank IBAN."
                    },
                    "name": {
                        "type": "STRING",
                        "description": "Supplier legal name."
                    }
                },
                "required": ["tax_id", "iban", "name"]
            }
        )
    ]
)


# Unique identifier for this Python execution.
# All Gemini API calls during this execution share the same ID.
RUN_ID = (
    datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    + "_"
    + uuid.uuid4().hex[:6]
)

# Tracks the time of the previous API request (used for rate limiting).
last_request_time = None

# Counts all Gemini API attempts, including retries.
api_request_count = 0



def get_api_request_count():
    return api_request_count

def wait_for_rate_limit():
    global last_request_time

    requests_per_minute = CONFIG["requests_per_minute"]
    min_interval = 60 / requests_per_minute

    current_time = time.monotonic()

    if last_request_time is not None:
        elapsed = current_time - last_request_time

        if elapsed < min_interval:
            wait_time = min_interval - elapsed
            time.sleep(wait_time)

    last_request_time = time.monotonic()


def log_llm_call(
    
    registration_id,
    step,
    usage_data,
    cost_data,
    latency_ms,
    attempt,
    status,
    cache_hit=False
):
    log_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "registration_id": registration_id,
    "step": step,
    "model": MODEL,
    "input_tokens": usage_data["input_tokens"],
    "output_tokens": usage_data["output_tokens"],
    "thinking_tokens": usage_data["thinking_tokens"],
    "latency_ms": latency_ms,
    "attempt": attempt,
    "status": status,
    "cache_hit": cache_hit,

    # Identifies which Python execution made this API call.
    "run_id": RUN_ID,

    "estimated_cost_usd": cost_data["cost_usd"],
    "estimated_cost_egp": cost_data["cost_egp"]
}

    log_path = PROJECT_ROOT / "logs" / "llm_calls.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    with open(log_path, "a", encoding="utf-8") as file:
        file.write(json.dumps(log_entry) + "\n")




def call_gemini_with_retry(
    contents,
    registration_id="unknown",
    step="unknown",
    generation_config=None,
    cache_hit=False,
):
    """Call Gemini with rate limiting, retries, and usage logging."""

    global api_request_count

    max_attempts = CONFIG["max_attempts"]
    retry_delays = CONFIG["retry_delays"]

    for attempt in range(1, max_attempts + 1):
        wait_for_rate_limit()
        api_request_count += 1
        start_time = time.monotonic()

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=generation_config,
            )

            latency_ms = (time.monotonic() - start_time) * 1000
            usage = response.usage_metadata

            usage_data = {
                "input_tokens": usage.prompt_token_count or 0,
                "output_tokens": usage.candidates_token_count or 0,
                "thinking_tokens": usage.thoughts_token_count or 0,
            }

            cost_data = calculate_cost(usage_data)

            log_llm_call(
                registration_id,
                step,
                usage_data,
                cost_data,
                latency_ms,
                attempt,
                "success",
                cache_hit,
            )

            return response, usage_data, cost_data

        except errors.APIError as exc:
            latency_ms = (time.monotonic() - start_time) * 1000
            status_code = exc.code

            log_llm_call(
                registration_id,
                step,
                {
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "thinking_tokens": 0,
                },
                {"cost_usd": 0, "cost_egp": 0},
                latency_ms,
                attempt,
                f"error_{status_code}",
                cache_hit,
            )

            should_retry = (
                status_code == 429
                or 500 <= status_code < 600
            )

            if not should_retry or attempt == max_attempts:
                raise

            delay = retry_delays[attempt - 1]
            print(f"API error {status_code}. Retrying in {delay}s...")
            time.sleep(delay)


def generate_response(
    prompt: str,
    registration_id="unknown",
    step="extraction",
    cache_hit=False,
    response_schema=None,
):
    generation_config = None

    if response_schema is not None:
        generation_config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=response_schema,
        )

    response, usage_data, cost_data = call_gemini_with_retry(
        contents=prompt,
        registration_id=registration_id,
        step=step,
        generation_config=generation_config,
        cache_hit=cache_hit,
    )

    return response.text, usage_data, cost_data




def calculate_cost(usage_data):
    prices = CONFIG["token_prices"]

    input_cost = (
        usage_data["input_tokens"]
        * prices["input_per_million"]
        / 1_000_000
    )

    output_cost = (
        (usage_data["output_tokens"] + usage_data["thinking_tokens"])
        * prices["output_per_million"]
        / 1_000_000
    )

    total_usd = input_cost + output_cost

    total_egp = (
        total_usd * CONFIG["exchange_rate_usd_to_egp"]
    )

    return {
        "cost_usd": total_usd,
        "cost_egp": total_egp
    }

def lookup_vendor_with_gemini(
    supplier,
    registration_id: str,
    max_tool_rounds: int = 3
):
    """Let Gemini request vendor lookups and execute them in Python."""

    prompt = f"""
    You are checking a supplier registration for Qamh Foods.

    Supplier information:
    {supplier.model_dump_json(indent=2)}

    Use the lookup_vendor tool exactly once to check whether
    this supplier already exists in the vendor master.

    Include all three identifiers in the same call:
    - tax_id
    - iban
    - name

    Do not make separate calls for individual identifiers.
    Do not repeat the lookup unless the tool call fails.

    Do not make the final approval or rejection decision.
    """

    contents = [prompt]

    total_usage = {
        "input_tokens": 0,
        "output_tokens": 0,
        "thinking_tokens": 0
    }

    total_cost = {
        "cost_usd": 0,
        "cost_egp": 0
    }

    all_matches = []
    tool_rounds = 0
    tool_requests = 0

    while True:

        response, usage_data, cost_data = call_gemini_with_retry(
            contents=contents,
            registration_id=registration_id,
            step="vendor_lookup",
            generation_config=types.GenerateContentConfig(
                tools=[LOOKUP_TOOL]
            ),
        )

        

        for key in total_usage:
            total_usage[key] += usage_data[key]

        for key in total_cost:
            total_cost[key] += cost_data[key]

       

        # Preserve Gemini's response in the conversation.
        model_content = response.candidates[0].content
        contents.append(model_content)

        # Find function calls in Gemini's response.
        function_calls = [
            part.function_call
            for part in model_content.parts
            if part.function_call
        ]

        # No more function calls: Gemini has finished.
        if not function_calls:
            break

        if tool_rounds >= max_tool_rounds:
            raise RuntimeError(
                "Gemini exceeded the maximum number of tool rounds."
            )

        tool_rounds += 1
        function_response_parts = []

        for function_call in function_calls:

            if function_call.name != "lookup_vendor":
                raise ValueError(
                    f"Unknown tool requested: {function_call.name}"
                )

            arguments = dict(function_call.args)

            # Python executes the actual lookup function.
            result = lookup_vendor(
                tax_id=arguments.get("tax_id", ""),
                iban=arguments.get("iban", ""),
                name=arguments.get("name", "")
            )

            all_matches.extend(result)
            tool_requests += 1

            # Send the lookup result back to Gemini.
            function_response_parts.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"result": result}
                )
            )

        contents.append(
            types.Content(
                role="user",
                parts=function_response_parts
            )

            
        )
        

    return (
        all_matches,
        total_usage,
        total_cost,
        tool_requests
    )