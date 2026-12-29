from sqlalchemy import select,update
from sqlalchemy.orm import Session

from src.database.session import engine
from src.database.models import Posts, PostEmbedding, Embedding, Tag, Images



def find_similar_images(
    batch_size: int = 50,
    min_similarity: float = 0.50,
    top_k: int = 5
) -> list[dict]:
    """
    1. Loads up to `batch_size` posts that have a PostEmbedding and no assigned image.
    2. Finds the closest active image embedding using cosine distance.
    3. Updates `Posts.image_id` if the match clears `min_similarity`.
    4. Returns a list of per-post results.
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
            distance = Embedding.embedding.cosine_distance(post_embedding.embedding)

            stmt = (
                select(Images)
                .select_from(Embedding)
                .join(Tag, Tag.id == Embedding.tag_id)
                .join(Images, Tag.image_id == Images.id)
                .where(Tag.status == "active")
                .filter(distance <= max_distance)
                .order_by(distance)
                .limit(top_k)
            )
            output_images = session.scalars(stmt).all()

            if not output_images:
                results.append({
                    "post_id": post_embedding.post_id,
                    "status": "no_confident_match",
                    "reason": f"No active image embedding cleared min_similarity ({min_similarity}).",
                })
                continue
            suggested_images = []
            for output_image in output_images:
                suggested_images.append(output_image.id)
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
                "image_id": output_image.id,
                "status": "matched",
            })

    return results

        

if __name__ == "__main__":
    result = find_similar_images(min_similarity=0.50)
    print(result)