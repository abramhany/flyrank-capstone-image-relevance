VISION_PROMPT = """You are an image classifier for a semantic post-matching system. Return ONLY valid JSON matching the schema.

Rules:
- subject: 1 word naming the GENERAL main subject only (e.g., "lion", "fox", "cat", "dog" — NOT "African lion", "male lion", "red fox", or "Afghan Hound"). No lists.
- category: One broad noun (e.g., "animal", "vehicle", "food", "person", "landscape").
- attributes: 3-5 short visual tags (1-2 words each). No empty strings.
- caption: One descriptive sentence (15-25 words) written for embedding similarity against written posts. Include specific colors, coat/texture, breed/species details, action, and setting. No filler openers like "A photo of".
- confidence: Decimal from 0.0 to 1.0.

Example:
{
  "subject": "fox",
  "category": "animal",
  "attributes": ["orange fur", "bushy tail", "woodland"],
  "caption": "An alert red fox with orange fur and a white-tipped tail stands among autumn leaves in a forest.",
  "confidence": 0.94
}"""



POST_PROMPT = """You are a text classifier for a semantic image-matching system.
Read the post and extract the GENERAL main subject and broad category that an accompanying image should show.

Rules:
- subject: 1 word naming the GENERAL subject only (e.g., "lion", "fox", "cat", "dog" — NOT "African lion", "male lion", "red fox", or "domestic cat").
  Resolve scientific names or descriptions to the general common name (e.g., "Vulpes vulpes" -> "fox", "Panthera leo" -> "lion").
  Ignore negative comparisons (e.g., "Unlike gray wolves, this auburn predator..." -> subject is "fox", NOT "wolf").
- category: One broad noun (e.g., "animal", "person", "vehicle", "food", "object", "landscape").
- Return ONLY valid JSON matching: {"subject": "...", "category": "..."}
"""
