json_schema ={
  "type": "json_schema",
  "json_schema": {
    "name": "image_classification",
    "strict": True,
    "schema": {
      "type": "object",
      "properties": {
        "subject": {
          "type": "string",
          "description": "the animal name only"
        },
        "category": {
          "type": "string",
          "description": "Broad category of the subject (e.g., animal, object, person, landscape)"
        },
        "attributes": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Key visual features, colors, or environment tags"
        },
        "caption": {
          "type": "string",
          "description": "A concise one-sentence description of the image"
        },
        "confidence": {
          "type": "number",
          "description": "Confidence score from 0.0 to 1.0"
        }
      },
      "required": [
        "subject",
        "category",
        "attributes",
        "caption",
        "confidence"
      ],
      "additionalProperties": False
    }
  }
}