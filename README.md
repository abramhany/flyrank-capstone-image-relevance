# IRMT — AI Image Understanding & Content Matching Engine

IRMT is a work-in-progress backend capstone for the FlyRank Internship Backend Track. Its goal is to classify a small image collection, embed image descriptions and posts, and suggest relevant images while refusing unsafe matches.

**Current state:** Core database models, seed/embedding scripts, and a basic similarity matcher are present. The mismatch guard, review API, and labeled evaluation are not complete. Status below reflects source-code inspection; it does not claim that the full pipeline has been run successfully against a live database.

## Capstone progress

### Implemented in the repository

- [x] **Image corpus:** 51 local image files are in `src/images/`, exceeding the 40-image minimum. The repository does not include processed labels proving that the images cover four or more categories.
- [x] **Classification schema:** `ImageClassification` defines `subject`, `category`, `attributes`, `caption`, and bounded `confidence` fields. The Groq request asks for strict JSON-schema output.
- [x] **Confidence status:** Classification results with confidence at least `0.50` are marked `active`; lower-confidence results are marked `flagged`.
- [x] **Database foundation:** SQLAlchemy models and Alembic migrations define images, tags, posts, image/post embeddings, and AI-call metrics. Tag subject, category, and status columns have indexes.
- [x] **Embedding and basic retrieval code:** Gemini text-embedding code and PostgreSQL/pgvector persistence exist. The matching routine uses cosine distance, a similarity threshold, and stores up to five candidate image IDs per post. It returns a generic `no_confident_match` result when no candidate clears the threshold.
- [x] **Seed data:** `src/database/posts.json` contains 20 sample post texts. It is not a labeled evaluation set because expected image IDs are not supplied.
- [x] **Database diagram:** `docs/ERD.svg` documents the current database relationships.

### Partially implemented; needs completion or verification

- [x] **Trusted vision output:** The provider is given a strict schema, but parsed output is not explicitly re-validated locally with `ImageClassification` before it is saved.
- [ ] **Batch processing:** Image and embedding batch scripts exist and the vision client retries failed requests. They are command-line scripts, not a background job system; successful end-to-end processing has not been demonstrated here.
- [ ] **Semantic matching:** Vector ranking is implemented, but semantic equivalents (for example, “red fox” and “Vulpes vulpes”) and ranking quality have not been measured.
- [x] **Metrics:** Successful calls record token counts and latency in the database. Monetary cost per call is not calculated, and complete tracking for failed calls has not been established.
- [ ] **No-match behavior:** The matcher has a generic no-match response, but it does not report a human-readable reason for each rejected candidate.

### Still required to finish the capstone

- [x] Verify and label at least four image categories in the corpus; keep the corpus at 40 or more images.
- [x] Locally validate every vision response against the Pydantic schema; ensure invalid output is never persisted or used.
- [ ] Implement and test a mismatch guard that checks semantic/category compatibility, including a wolf candidate being rejected for a fox post.
- [ ] Return ranked suggestions with clear per-candidate explanations, and return “no confident match” with reasons when none qualify.
- [ ] Add API endpoints for matching and the review workflow: inspect suggestions, approve one, and reject suggestions with a reason.
- [ ] Add a labeled evaluation set with at least 10 posts and one correct image per post; implement evaluation and record measured top-1 precision here.
- [x] Record per-call vision and embedding costs in addition to token and latency metrics.
- [ ] Add focused tests for schema validation, low confidence, mismatch rejection, no-match explanations, review actions, and evaluation.
- [ ] Add an architecture explanation/diagram and document verified setup and evaluation results.

**Top-1 precision:** Not measured — no labeled evaluation set or evaluation runner is currently present.

## Technology

- Python 3.13+
- PostgreSQL with `pgvector`, SQLAlchemy, and Alembic
- Groq vision classification (`qwen/qwen3.8-27b`)
- Gemini text embeddings
- Pydantic classification schema

## Repository layout

```text
IRMT/
├── .env                                      # Local credentials/config; ignored by Git
├── .gitignore
├── .python-version
├── README.md
├── alembic.ini
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
├── alembic/
│   ├── README
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── e97403edf2af_made_suggsted_images_nullable.py
│       └── f24429fdafed_initial_migration.py
├── docs/
│   ├── design.md
│   ├── ERD.svg
│   └── project.pdf
└── src/
    ├── classifier/
    │   ├── __init__.py
    │   └── classifier.py
    ├── database/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── posts.json
    │   ├── seed_embedding.py
    │   ├── seed_images.py
    │   ├── seed_posts.py
    │   ├── seed_posts_embedding.py
    │   ├── seed_tag.py
    │   └── session.py
    ├── embedding/
    │   └── embedding.py
    ├── images/                               # 51 image files
    │   ├── a1.jpg ... a5.jpg
    │   ├── c1.jpeg ... c10.jpeg
    │   ├── i1.jpg ... i10.jpg
    │   ├── image1.png ... image10.png
    │   ├── l10.jpeg ... l20.jpeg
    │   └── w1.jpg ... w5.jpg
    ├── irmt/
    │   ├── __init__.py
    │   └── main.py
    ├── prompt/
    │   └── system_prompt.py
    ├── schema/
    │   ├── image_class.py
    │   └── structured_output.py
    ├── service/
    │   └── matching.py
    └── tools/
        └── image_encoder.py
```

The image names above use ranges to keep the tree readable. There is no `tests/` directory, FastAPI application, review UI, `.env.example`, or `requirements.txt` in the current repository.

## Local setup

1. Install Python 3.13, Docker, and `uv`.
2. From the repository root, install the locked project dependencies:

   ```powershell
   uv sync
   ```

3. Create a local `.env` file (do not commit credentials). The database code reads `PSQL_URL`; Docker Compose also needs `PSQL_PASS` and `PSQL_DB`. The AI jobs need provider credentials and an embedding model:

   ```env
   PSQL_URL=postgresql+psycopg://postgres:change-me@localhost:5431/irmt
   PSQL_PASS=change-me
   PSQL_DB=irmt
   GROQ_API_KEY=replace-me
   GEMINI_API_KEY=replace-me
   EMBEDDING_MODEL=replace-with-supported-gemini-embedding-model
   ```

4. Make the `src` modules importable in the current terminal:

   ```powershell
   $env:PYTHONPATH = ".;src"
   ```

5. Start PostgreSQL and apply the migrations:

   ```powershell
   docker compose up -d
   uv run alembic upgrade head
   ```

6. Seed image paths and run the current classification/embedding jobs as needed:

   ```powershell
   uv run python -m database.seed_images
   uv run python -m database.seed_tag
   uv run python -m database.seed_embedding
   uv run python -m database.seed_posts_embedding
   ```

These are the existing scripts, not a verified one-command pipeline. The posts in `src/database/posts.json` do not yet have an automated import into the database or correct-image labels. No API server command is provided because the API has not been implemented.

## Current database entities

- `images`: image path and upload timestamp.
- `tag`: one classification per image, including category, attributes, caption, confidence, and status.
- `embedding`: vector and metadata for an image tag.
- `posts`: post content, suggested image IDs, and an approved image ID field.
- `post_embedding`: vector for a post.
- `metrics`: call type, token counts, latency, and timestamp.

The approved-image field is database storage only; approval/rejection endpoints and workflow are still to be built.

## Documentation and evaluation

The matching approach is described in [docs/design.md](docs/design.md), and the current schema is shown in [docs/ERD.svg](docs/ERD.svg). Update the progress checklist and top-1 precision above as each remaining gate is implemented and tested.

## License

MIT
