from groq import Groq
from dotenv import load_dotenv
import os
from groq import APITimeoutError
from prompt.system_prompt import VISION_PROMPT
from schema.image_class import ImageClassification
import time
import json

from tools.api_price_clac import calculate_cost_usd
load_dotenv()

metrics_histroy = []

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
VISION_MODEL = os.environ.get("VISION_MODEL")
def image_classifier(image, timeout=30.0, max_retries=2, retry_delay=2.0):
    """
    Takes a base64-encoded image and outputs a classification.
    Retries up to `max_retries` times with a delay if the request fails or times out.
    output the result and the metric in a list with 2 dict
    """
    last_error = None
    start_timer = time.perf_counter()
    for attempt in range(max_retries + 1):
        if last_error:
            time.sleep(timeout)
        try:
            
            chat_completion = client.with_options(
                timeout=timeout,
                max_retries=0,  # Disable SDK's hidden retries so your loop controls them
            ).chat.completions.create(
                messages=[
                    {"role": "system", "content": VISION_PROMPT},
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
                model=VISION_MODEL,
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
            try:
                result = ImageClassification.model_validate_json(result)
                result = result.model_dump()
            except Exception as e:
                return {"Error":e}
            latency_ms = round((time.perf_counter() - start_timer) * 1000, 2)

            metrics = {
             "call_type": "vision_classification",
             "prompt_tokens": chat_completion.usage.prompt_tokens,
             "completion_tokens": chat_completion.usage.completion_tokens,
             "latency_ms": latency_ms,
             "cost_per_call": calculate_cost_usd(VISION_MODEL,completion_tokens=chat_completion.usage.completion_tokens,prompt_tokens=chat_completion.usage.prompt_tokens),
                                }
            
            confidence = result.get('confidence','')

            if confidence >= 0.5:
                result['status'] = "active"
            else :
                result['status'] = "flagged"

                last_error = None

            return [result,metrics]

        except APITimeoutError as e:
            last_error = f"Request timed out after {timeout}s: {e}"
        except Exception as e:
            last_error = str(e)

        if attempt < max_retries:
            print(f"Attempt {attempt + 1} failed ({last_error}). Retrying in {retry_delay}s...")
            time.sleep(retry_delay)

    return {"Error": last_error}



