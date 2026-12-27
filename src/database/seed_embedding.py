from sqlalchemy import select, text
from sqlalchemy.orm import Session

from .session import engine
from .models import Tag, Embedding
from embedding.embedding import embed_text


def seed_embedding(batch_size: int = 50) -> None:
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
            tag_embed = embed_text(tag.caption)

            if isinstance(tag_embed, dict) and "Error" in tag_embed:
                print(f"Skipping tag {tag.id}: {tag_embed['Error']}")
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
                emd = Embedding(tag_id=tag.id, embedding=tag_embed, meta=meta)
                session.add(emd)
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
    seed_embedding()
    #fix_embedding_meta()