from sqlalchemy import select, text
from sqlalchemy.orm import Session
from .session import engine
from .models import Metrics, Tag, Embedding
from embedding.embedding import embed_text


def seed_image_embedding(batch_size: int = 50) -> None:
    skipped = 0
    done = 0

    with Session(engine) as session:
        
        #session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        #session.commit()

        stmt = (
            select(Tag)
            .where(Tag.status == "active", ~Tag.embedding.has())
            .limit(batch_size)
        )
        pending_tags = session.scalars(stmt).all()

        if not pending_tags:
            print("No unembedded active tags found.")
            return

        for tag in pending_tags:
            result_metric = embed_text(tag.caption)
            result=result_metric[0]
            metric = result_metric[1]
            if isinstance(result, dict) and "Error" in result:
                print(f"Skipping tag {tag.id}: {result['Error']}")
                skipped += 1
                continue

            try:
                meta = {
                    "image_id": tag.image_id,
                    "location": tag.image.location,
                    "subject": tag.subject,
                    "caption" : tag.caption,
                    "category": tag.category,
                    "attributes": tag.attributes,
                    "confidence": tag.confidence,
                }
                emd = Embedding(tag_id=tag.id, embedding=result, meta=meta)
                met = Metrics(**metric)
                session.add_all([emd,met])
                session.commit()
                done += 1
                print(f"[{done}/{len(pending_tags)}] Embedded tag {tag.id}")

            except Exception as e:
                session.rollback()
                print(f"DB error for tag {tag.id}: {e}")
                skipped += 1
                continue

    print(f"Batch complete. Done: {done}, Skipped: {skipped}")


def fix_embedding_meta():
    with Session(engine) as session:
        rows = session.scalars(select(Embedding)).all()

        for emb in rows:
            tag = emb.tag
            emb.meta = {
                "image_id": tag.image_id,
                "location": tag.image.location,
                "subject": tag.subject,
                "caption" : tag.caption,
                "category": tag.category,
                "attributes": tag.attributes,
                "confidence": tag.confidence,
                
            }

        session.commit()
        print(f"Updated meta for {len(rows)} embeddings.")


    
if __name__ == "__main__":
    seed_image_embedding()
    #fix_embedding_meta()