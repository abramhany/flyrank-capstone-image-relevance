from sqlalchemy import select, text , insert
from .session import engine
from sqlalchemy.orm import Session
from embedding.embedding import embed_text
from .models import Tag,Embedding

session = Session(engine)
session.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))


def seed_embedding(batch_size:int=50):
    
    skipped = 0
    done = 0
    with Session(engine) as session:

        stmt = select(Tag).where(~Tag.embedding.has()).limit(batch_size)
        pending_tags = session.scalars(stmt).all()

        for tag in pending_tags:


            if not tag:

                print("error tag not found")
                skipped+=1

                continue

            try:

                tag_embed= embed_text(tag.caption)
                done+=1

            except Exception as e:

                print(e)
                skipped+=1

                continue
            
            try:

                meta = [tag.image_id,tag.image.location,tag.attributes,tag.confidence]
                emd= Embedding(tag_id=tag.id,embedding=tag_embed,meta=meta)
                session.add(emd)
                session.commit()

            except Exception as e:
                print(e)
                skipped+=1
                continue

        session.close()
if __name__ == "__main__":
    seed_embedding()