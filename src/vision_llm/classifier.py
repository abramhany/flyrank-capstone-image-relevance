from groq import Groq
from dotenv import load_dotenv
import os
from groq import APITimeoutError
from prompt.system_prompt import SYSTEM_PROMPT
from schema.image_class import ImageClassification
import time
import json
load_dotenv()

metrics_histroy = []

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def image_class(image, timeout=30.0, max_retries=2, retry_delay=2.0):
    """
    Takes a base64-encoded image and outputs a classification.
    Retries up to `max_retries` times with a delay if the request fails or times out.
    """
    last_error = None
    start_timer = time.perf_counter()
    for attempt in range(max_retries + 1):
        try:
            chat_completion = client.with_options(
                timeout=timeout,
                max_retries=0,  # Disable SDK's hidden retries so your loop controls them
            ).chat.completions.create(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "What's in this image?"},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image}",
                                },
                            },
                        ],
                    },
                ],
                temperature=0,
                model="qwen/qwen3.8-27b",
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "image_classification",
                        "strict": True,
                        "schema": ImageClassification.model_json_schema(),
                    },
                },
            )
            result = chat_completion.choices[0].message.content
            result = json.loads(result)
            latency_ms = round((time.perf_counter() - start_timer) * 1000, 2)
            metrics = {
             "total_tokens": chat_completion.usage.total_tokens,
             "prompt_tokens": chat_completion.usage.prompt_tokens,
             "completion_tokens": chat_completion.usage.completion_tokens,
             "latency_ms": latency_ms,
             "api_total_time_s": getattr(chat_completion.usage, "total_time", None),  # Groq's server-side execution time
             "cost_usd": 0.0,  
                                }
            confidence = result.get('confidence','')
            if confidence >= 0.5:
                result['status'] = "success"
            else :
                result['status'] = "low_confidence"
            return [result,metrics]

        except APITimeoutError as e:
            last_error = f"Request timed out after {timeout}s: {e}"
        except Exception as e:
            last_error = str(e)

        if attempt < max_retries:
            print(f"Attempt {attempt + 1} failed ({last_error}). Retrying in {retry_delay}s...")
            time.sleep(retry_delay)

    return {"Error": last_error}



