from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Embedding
from .session import engine


def embedding_retrever(post_embedding,search_algorithm,limit:int = 5):
    if not post_embedding:
        return {"error":"no embedding was found"}
    with Session(engine) as session:

        if search_algorithm == "l1_distance":
            embedding = session.scalars(select(Embedding).where(Embedding.tag.statues == "active").order_by(Embedding.embedding.l1_distance(post_embedding)).limit(limit))
        elif search_algorithm =="l2_distance":
            embedding = session.scalars(select(Embedding).where(Embedding.tag.statues == "active").order_by(Embedding.embedding.l2_distance(post_embedding)).limit(limit))
        elif search_algorithm == 'cosine_distance':
            embedding = session.scalars(select(Embedding).where(Embedding.tag.statues == "active").order_by(Embedding.embedding.cosine_distance(post_embedding)).limit(limit))

    return embedding