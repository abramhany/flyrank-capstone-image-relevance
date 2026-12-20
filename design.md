## Matching Strategy & Mismatch Guard
- **Eligible Pool:** Only images where `tag.status == "active"` (`confidence >= 0.50`).
- **Ranking:** Cosine similarity between `embed(post_text)` and `embed(caption + subject + attributes)`; take Top-3.
- **Guard Rules (all must pass):**
  1. `confidence >= 0.50`
  2. `similarity >= <tuned_threshold>` (to be calibrated on the 10-post eval set)
  3. `subject` / `category` compatibility (e.g., wolf rejected for a fox post)
- **Fallback:** If all Top-3 fail, return `"no confident match"` with per-candidate rejection reasons.

## Database schema
![Database ERD](docs/ERD.svg)