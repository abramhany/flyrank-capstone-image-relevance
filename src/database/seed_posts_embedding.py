from sqlalchemy import select, text
from sqlalchemy.orm import Session
from .session import engine
from .models import Metrics, Posts, PostEmbedding , Metrics
from embedding.embedding import embed_text


def embed_and_save_post(post_id: int, content: str) -> bool:
    """
    Embeds a single post and saves it to the post_embedding table.
    Returns True on success, False on failure.
    Reusable for both the batch script and FastAPI BackgroundTasks.
    """
    result_metric = embed_text(content)
    vector = result_metric[0]
    metric = result_metric[1]
    metric['call_type'] = "Post embedding"
    if isinstance(vector, dict) and "Error" in vector:
        print(f"Skipping post {post_id}: {vector['Error']}")
        return False

    with Session(engine) as session:
        try:
            
            post_emb = PostEmbedding(post_id=post_id, embedding=vector)
            met = Metrics(**metric)
            session.add_all([post_emb,met])
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"DB error for post {post_id}: {e}")
            return False


def seed_post_embeddings(batch_size: int = 50) -> None:
    """
    Finds all posts that do not have a row in post_embedding yet,
    generates their embeddings with Gemini, and saves them.
    """
    done = 0
    skipped = 0

    with Session(engine) as session:
        session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        session.commit()

        # Uses a LEFT OUTER JOIN so it works whether or not you named the
        # relationship on Posts, returning only posts with no PostEmbedding row.
        stmt = (
            select(Posts)
            .outerjoin(PostEmbedding, PostEmbedding.post_id == Posts.id)
            .where(PostEmbedding.id.is_(None))
            .limit(batch_size)
        )
        pending_posts = session.scalars(stmt).all()

    if not pending_posts:
        print("No unembedded posts found.")
        return

    for post in pending_posts:
        if not post.content or not post.content.strip():
            print(f"Skipping post {post.id}: empty content.")
            skipped += 1
            continue

        if embed_and_save_post(post.id, post.content):
            done += 1
            print(f"[{done}/{len(pending_posts)}] Embedded post {post.id}")
        else:
            skipped += 1

    print(f"Batch complete. Done: {done}, Skipped: {skipped}")


if __name__ == "__main__":
    seed_post_embeddings()