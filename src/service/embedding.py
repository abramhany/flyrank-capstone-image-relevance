import time
from google import genai
from google.genai import errors, types
import os
from dotenv import load_dotenv
import time
from tools.api_price_clac import calculate_cost_usd

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = os.getenv("EMBEDDING_MODEL")

def embed_text(
    text: str,
    timeout: float = 30.0,
    max_retries: int = 2,
    retry_delay: float = 2.0,
):
    """
    Generates an embedding vector for the given text with timeout and retries.
    Returns the embedding list on success, or {"Error": ...} on failure.
    """
    if not text or not text.strip():
        return {"Error": "Input text is empty."}

    last_error = None

    for attempt in range(max_retries + 1):
        start_timer = time.perf_counter()
        if last_error:
            time.sleep(timeout)
            last_error=None
        try:
            result = client.models.embed_content(
                model=model,
                contents=text,
                config=types.EmbedContentConfig(
                    task_type="SEMANTIC_SIMILARITY",
                    http_options=types.HttpOptions(timeout=int(timeout * 1000)),

                ),
            )
            latency_ms = round((time.perf_counter() - start_timer) * 1000, 2)
            metrics = {
                         "call_type": "Caption_Embedding",
                         "prompt_tokens": result.usage_metadata.prompt_token_count,
                         "completion_tokens": 0,
                         "latency_ms": latency_ms,
                         "cost_per_call": calculate_cost_usd(model,completion_tokens=0,prompt_tokens=result.usage_metadata.prompt_token_count),
                                            }
            return [result.embeddings[0].values,metrics]

        except errors.APIError as e:
            last_error = f"API error ({e.code}): {e.message}"
        except Exception as e:
            last_error = f"Request failed or timed out: {e}"

        if attempt < max_retries:
            wait = retry_delay * (2 ** attempt)  # simple exponential backoff
            print(f"Attempt {attempt + 1} failed ({last_error}). Retrying in {wait}s...")
            time.sleep(wait)

    return {"Error": last_error}