import json
import os
import time
from typing import Any
from prompt.system_prompt import POST_PROMPT
from dotenv import load_dotenv
from groq import APIConnectionError, APITimeoutError, Groq, RateLimitError
from pydantic import ValidationError
from schema.classifiction import PostClassification
from tools.api_price_clac import calculate_cost_usd
from tools.save_metrics import save_metrics_to_db
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Matches your vision classifier's core matching fields





def classify_post(
    post_content: str,
    model: str = "qwen/qwen3.8-27b",
    max_retries: int = 3,
    rate_limit_delay: int = 18,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """
    Classifies post text via Groq API, validates output with Pydantic,
    logs prompt_tokens, completion_tokens, latency_ms, and cost_usd to PostgreSQL,
    and returns a dict with `subject` and `category` (or `{"Error": ...}` on failure).
    Retries with an 18-second delay on 429 / RateLimitError.
    """
    if not post_content or not post_content.strip():
        return {"Error": "Post content is empty."}

    for attempt in range(1, max_retries + 1):
        try:
            start_time = time.perf_counter()

            response = client.with_options(
                timeout=timeout,
                max_retries=0,  # We handle retries and the 18s delay ourselves
            ).chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": POST_PROMPT},
                    {"role": "user", "content": post_content},
                ],
                response_format={"type": "json_object"},
                temperature=0,
            )

            latency_ms = int((time.perf_counter() - start_time) * 1000)

            # Extract usage and calculate cost
            usage = response.usage
            prompt_tokens = usage.prompt_tokens if usage else 0
            completion_tokens = usage.completion_tokens if usage else 0
            cost_usd = calculate_cost_usd(model, prompt_tokens, completion_tokens)

            # Log metrics to the standalone `metrics` table in PostgreSQL
            save_metrics_to_db(
                call_type="Post_Classification",
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
            )

            raw_content = response.choices[0].message.content
            if not raw_content:
                return {"Error": "Groq returned an empty response."}

            # Validate JSON against Pydantic schema
            parsed_json = json.loads(raw_content)
            validated = PostClassification.model_validate(parsed_json)

            return validated.model_dump()

        except RateLimitError as e:
            print(
                f"[Attempt {attempt}/{max_retries}] Groq rate limit (429): {e}. "
                f"Waiting {rate_limit_delay}s before retry..."
            )
            if attempt < max_retries:
                time.sleep(rate_limit_delay)
            else:
                return {"Error": f"Rate limit exceeded after {max_retries} attempts: {e}"}

        except (APITimeoutError, APIConnectionError) as e:
            print(
                f"[Attempt {attempt}/{max_retries}] Network/timeout error: {e}. "
                f"Waiting 3s before retry..."
            )
            if attempt < max_retries:
                time.sleep(3)
            else:
                return {"Error": f"Connection/timeout error after {max_retries} attempts: {e}"}

        except (json.JSONDecodeError, ValidationError) as e:
            print(f"[Attempt {attempt}/{max_retries}] Schema validation failed: {e}")
            if attempt < max_retries:
                time.sleep(1)
            else:
                return {"Error": f"Invalid JSON or schema from model: {e}"}

        except Exception as e:
            return {"Error": f"Unexpected error during post classification: {e}"}

    return {"Error": "Failed to classify post."}

if __name__ == "__main__":
    sample = "Unlike gray wolves, this small auburn predator has black legs, pointed dark-tipped ears, and a narrow snout."
    print(classify_post(sample))