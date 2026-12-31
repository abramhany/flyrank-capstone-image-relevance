from sqlalchemy import select,update
from sqlalchemy.orm import Session

from service.post_classification import classify_post
from src.database.session import engine
from src.database.models import Posts, PostEmbedding, Embedding, Tag, Images



def find_similar_images(
    batch_size: int = 50,
    min_similarity: float = 0.50,
    min_confidence: float = 0.50,
    top_k: int = 5,
) -> list[dict]:
    """
    1. Loads up to `batch_size` posts that have a PostEmbedding and no approved image.
    2. Classifies each post's original content once via `classify_post`.
    3. Ranks top_k active image embeddings by cosine distance.
    4. Runs the mismatch guard on each candidate (category, subject, confidence, similarity).
    5. Saves approved candidate IDs to `Posts.suggsted_images_id` and returns per-post results.
    """
    max_distance = 1.0 - min_similarity
    results = []

    with Session(engine) as session:
        stmt = (
            select(PostEmbedding)
            .join(Posts, PostEmbedding.post_id == Posts.id)
            .where(Posts.aproved_image_id.is_(None))
            .limit(batch_size)
        )

        posts_embeddings = session.scalars(stmt).all()

        if not posts_embeddings:
            return [{"status": "empty", "message": "No unlinked posts with embeddings found."}]

        for post_embedding in posts_embeddings:
            # 1. Load original post content and classify once
            post = session.get(Posts, post_embedding.post_id)
            if not post or not post.content or not post.content.strip():
                results.append({
                    "post_id": post_embedding.post_id,
                    "status": "error",
                    "reason": "Original post not found or has empty content.",
                })
                continue

            post_intent = classify_post(post.content)
            if not post_intent or (isinstance(post_intent, dict) and "Error" in post_intent):
                err = post_intent.get("Error") if isinstance(post_intent, dict) else "empty response"
                results.append({
                    "post_id": post_embedding.post_id,
                    "status": "error",
                    "reason": f"Post classification failed: {err}",
                })
                continue

            post_subject = post_intent["subject"].strip().lower()
            post_category = post_intent["category"].strip().lower()

            # 2. Fetch top_k active image candidates by cosine distance
            distance = Embedding.embedding.cosine_distance(post_embedding.embedding)

            stmt = (
                select(Images, Tag, distance.label("distance"))
                .select_from(Embedding)
                .join(Tag, Tag.id == Embedding.tag_id)
                .join(Images, Tag.image_id == Images.id)
                .where(Tag.status == "active")
                .filter(distance <= max_distance)
                .order_by(distance)
                .limit(top_k)
            )
            candidates = session.execute(stmt).all()

            if not candidates:
                results.append({
                    "post_id": post_embedding.post_id,
                    "post_subject": post_subject,
                    "post_category": post_category,
                    "status": "no_confident_match",
                    "reason": f"No active image embedding cleared min_similarity ({min_similarity}).",
                })
                continue

            # 3. Run mismatch guard across the top_k candidates
            suggested_images = []
            rejection_reasons = []

            for image, tag, dist in candidates:
                similarity = round(1.0 - float(dist), 4)
                image_category = tag.category.strip().lower()
                image_subject = tag.subject.strip().lower()

                if tag.confidence < min_confidence:
                    rejection_reasons.append(
                        f"image {image.id} ({image_subject}): low confidence ({tag.confidence:.2f} < {min_confidence:.2f})."
                    )
                    continue

                if post_category != image_category:
                    rejection_reasons.append(
                        f"image {image.id} ({image_subject}): category mismatch — expected {post_category}, detected {image_category}."
                    )
                    continue

                if (
                    post_subject == image_subject
                    or post_subject in image_subject
                    or image_subject in post_subject
                ):
                    suggested_images.append(int(image.id))
                else:
                    rejection_reasons.append(
                        f"image {image.id} ({image_subject}): {post_category} mismatch — expected {post_subject}, detected {image_subject}."
                    )

            # 4. Handle case where vector search found candidates, but all failed the guard
            if not suggested_images:
                results.append({
                    "post_id": post_embedding.post_id,
                    "post_subject": post_subject,
                    "post_category": post_category,
                    "status": "no_confident_match",
                    "reasons": rejection_reasons,
                })
                continue

            # 5. Save only guard-approved suggested image IDs
            update_stmt = (
                update(Posts)
                .where(Posts.id == post_embedding.post_id)
                .values(suggsted_images_id=suggested_images)
                .returning(Posts)
            )
            updated_post = session.scalars(update_stmt).first()
            session.commit()

            results.append({
                "post_id": updated_post.id,
                "post_subject": post_subject,
                "post_category": post_category,
                "suggested_image_ids": suggested_images,
                "rejected": rejection_reasons,
                "status": "matched",
            })

    return results

if __name__ == "__main__":
    result = find_similar_images(min_similarity=0.50)
    print(result)