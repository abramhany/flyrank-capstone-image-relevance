# IRMT — AI Image Understanding & Content Matching Engine

A backend AI decision system built for the **FlyRank Internship · Backend Track Capstone**. Instead of matching images to articles by filenames or keywords, this engine understands what is actually inside each image, stores structured tags and embeddings in PostgreSQL (`pgvector`), and uses a deterministic **Mismatch Guard** to safely reject wrong or uncertain matches.

> **Core Principle:** Good suggestions when confident, safe rejection when uncertain — a red-fox article gets the red-fox photo, never the wolf.

---

## Features

- **Vision Classification Pipeline:** Encodes local images and classifies them into structured JSON (`subject`, `category`, `attributes`, `caption`, `confidence`) using Groq (`qwen/qwen3.8-27b`) with strict Pydantic JSON schema validation and retries.
- **Application-Level Batch Worker:** Processes untagged images in configurable chunks (default: `50`), skips already-tagged rows for idempotency, paces requests to respect Groq's input token-per-minute limits, and commits per image.
- **Semantic Vector Matching:** Stores embeddings alongside relational metadata in **PostgreSQL + `pgvector`** so blog posts match concepts (e.g., *"red fox"*, *"Vulpes vulpes"*) rather than exact keywords.
- **Mismatch Guard:** Deterministic safety layer that combines category/tag validation, semantic similarity thresholds, and confidence scores (`>= 0.50` active, `< 0.50` flagged) to reject wrong candidates with clear explanations.
- **Per-Call Metrics & Cost Logging:** Every vision/embedding call logs `call_type`, `prompt_tokens`, `completion_tokens`, `latency_ms`, and timestamp/cost tracking in PostgreSQL.

---

## Tech Stack

- **Language & API:** Python, FastAPI, Pydantic
- **Database & Migrations:** PostgreSQL + `pgvector` (Docker), SQLAlchemy, Alembic, `psycopg`
- **Vision LLM:** Groq API (`qwen/qwen3.8-27b`, free tier)
- **Cost:** $0 (no credit card required)

---

## Project Structure

```text
IRMT/
├── alembic/                    # Alembic migration config
│   └── versions/               # Versioned schema migrations
├── data/
│   └── images/                 # Source image corpus (~50 images)
├── src/
│   ├── main.py                 # FastAPI entrypoint & router registration
│   ├── config.py               # Environment variable loader
│   ├── classifier/
│   │   └── classifier.py       # Groq vision client, retries & metrics capture
│   ├── database/
│   │   ├── session.py          # SQLAlchemy engine & Session setup
│   │   ├── models.py           # ORM models: Images, Tag, Posts, Metrics
│   │   ├── seed_images.py      # Scans local images & inserts into DB
│   │   └── seed_tag.py         # Batch job: classifies untagged images -> Tag & Metrics
│   ├── prompt/
│   │   └── system_prompt.py    # Vision classification system prompt
│   ├── schemas/
│   │   └── image_class.py      # Pydantic schema for structured LLM output
│   ├── services/
│   │   ├── matching.py         # Vector similarity ranking
│   │   └── guard.py            # Mismatch Guard decision logic
│   └── tools/
│       └── image_encoder.py    # Base64 image encoding helper
├── tests/                      # Unit tests & evaluation script
├── alembic.ini
├── docker-compose.yml          # PostgreSQL + pgvector container
├── .env.example                # Safe env var template
└── README.md
```

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/abramhany/IRMT
cd IRMT
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required variables:

```env
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=postgresql+psycopg://postgres:your_password@localhost:5431/your_db
```

### 4. Start PostgreSQL (`pgvector`) & Run Migrations

```bash
docker compose up -d
alembic upgrade head
```

---

## Usage

### 1. Seed Image Paths into the Database

Scans your local image directory and inserts unique file paths into the `images` table (safe to re-run):

```bash
python -m src.database.seed_images
```

### 2. Run the Batch Tagging Job

Fetches up to `50` untagged images, encodes and classifies each via Groq, sets `status` (`active` if `confidence >= 0.50`, else `flagged`), and records both `tag` and `metrics` rows per image:

```bash
python -m src.database.seed_tag
```

> **Rate-Limit Note:** Groq's `qwen/qwen3.8-27b` on-demand tier enforces a `7,000` input-tokens-per-minute (ITPM) limit, and each image uses ~2,000–2,300 input tokens. The batch runner paces calls with a `21s` delay between requests (~3 images/minute) and skips failed images safely so re-running picks up right where it left off.

### 3. Start the FastAPI Server *(once routers are wired)*

```bash
uvicorn src.main:app --reload
```

---

## Evaluation & Acceptance Criteria

Target probes from the FlyRank Capstone Brief:

| Probe | Expected Behavior | Status |
| :--- | :--- | :--- |
| **Probe 1** | Batch job tags all images with schema-valid output; low-confidence images are flagged, not guessed | In progress |
| **Probe 2** | Querying a "red fox" post ranks the fox image first; wolf and dog rank clearly lower | Pending |
| **Probe 3** | Forcing a wolf candidate for a fox post triggers a category-mismatch rejection | Pending |
| **Probe 4** | Querying a post with no suitable image returns "no confident match" with reasons | Pending |
| **Probe 5** | Eval script reports top-1 precision on the labeled set (record score here once measured) | Pending |
| **Probe 6** | Every vision/embedding call is logged in `metrics` with token/latency/cost attribution | In progress |

**Top-1 Precision:** _TBD — update after running the eval script._

---

## Database Schema Summary

- **`images`**: Stores unique `id`, normalized `location`, and `upload_date`.
- **`tag`**: 1-to-1 with `images` (`image_id`, `subject`, `category`, `attributes` JSON, `caption`, `confidence`, `status`).
- **`posts`**: Blog posts linked to matched images.
- **`metrics`**: Per-call AI observability (`call_type`, `prompt_tokens`, `completion_tokens`, `latency_ms`, `created_at`).

---

## License

MIT