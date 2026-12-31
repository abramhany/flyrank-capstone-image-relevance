from sqlalchemy.orm import Session

from database.models import PostEmbedding , Tag
from schema.guardresult import GuardResult

def verify_post_embedding_match(
    session: Session,
    post_embedding: PostEmbedding,
    candidate_tag: Tag,
    similarity: float,
    classify_post_fn,  # Your text LLM function: content -> {"subject": ..., "category": ...}
    min_similarity: float = 0.50,
    min_confidence: float = 0.50,
) -> GuardResult:
    """
    1. Fetches the original Posts row using post_embedding.post_id.
    2. Classifies the post content on the fly (no DB schema change needed).
    3. Verifies the candidate image's Tag against the post's subject/category,
       tag confidence/status, and cosine similarity.
    """
    # 1. Load the original post from the DB
    post = session.get(Posts, post_embedding.post_id)
    if not post or not post.content or not post.content.strip():
        return GuardResult(
            accepted=False,
            reason=f"Original post {post_embedding.post_id} not found or has empty content.",
        )

    # 2. Classify the original post content on the fly
    intent = classify_post_fn(post.content)
    if not intent or (isinstance(intent, dict) and "Error" in intent):
        err = intent.get("Error") if isinstance(intent, dict) else "empty response"
        return GuardResult(
            accepted=False,
            reason=f"Failed to classify post {post.id}: {err}",
        )

    post_subject = intent["subject"].strip().lower()
    post_category = intent["category"].strip().lower()

    # 3. Check image tag status & confidence
    if candidate_tag.status != "active" or candidate_tag.confidence < min_confidence:
        return GuardResult(
            accepted=False,
            post_subject=post_subject,
            post_category=post_category,
            reason=(
                f"Image tag flagged or low confidence "
                f"({candidate_tag.confidence:.2f} < {min_confidence:.2f})."
            ),
        )

    # 4. Check semantic similarity threshold
    if similarity < min_similarity:
        return GuardResult(
            accepted=False,
            post_subject=post_subject,
            post_category=post_category,
            reason=f"Similarity ({similarity:.2f}) is below threshold ({min_similarity:.2f}).",
        )

    # 5. Check category match
    image_category = candidate_tag.category.strip().lower()
    if post_category != image_category:
        return GuardResult(
            accepted=False,
            post_subject=post_subject,
            post_category=post_category,
            reason=f"Category mismatch: expected {post_category}, detected {image_category}.",
        )

    # 6. Check subject match (allows "red fox" <-> "fox", rejects "wolf" <-> "fox")
    image_subject = candidate_tag.subject.strip().lower()
    if post_subject == image_subject or post_subject in image_subject or image_subject in post_subject:
        return GuardResult(
            accepted=True,
            post_subject=post_subject,
            post_category=post_category,
            reason=(
                f"Match confirmed: {image_subject} ({image_category}), "
                f"similarity={similarity:.2f}, confidence={candidate_tag.confidence:.2f}."
            ),
        )

    return GuardResult(
        accepted=False,
        post_subject=post_subject,
        post_category=post_category,
        reason=f"{post_category.capitalize()} mismatch: expected {post_subject}, detected {image_subject}.",