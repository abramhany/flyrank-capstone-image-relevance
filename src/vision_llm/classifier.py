from groq import Groq
from dotenv import load_dotenv
import os
from groq import APITimeoutError
from prompt.system_prompt import SYSTEM_PROMPT
from schema.image_class import ImageClassification
import time
load_dotenv()



client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def image_class(image, timeout=30.0, max_retries=2, retry_delay=2.0):
    """
    Takes a base64-encoded image and outputs a classification.
    Retries up to `max_retries` times with a delay if the request fails or times out.
    """
    last_error = None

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
            return chat_completion.choices[0].message.content

        except APITimeoutError as e:
            last_error = f"Request timed out after {timeout}s: {e}"
        except Exception as e:
            last_error = str(e)

        if attempt < max_retries:
            print(f"Attempt {attempt + 1} failed ({last_error}). Retrying in {retry_delay}s...")
            time.sleep(retry_delay)

    return {"Error": last_error}



