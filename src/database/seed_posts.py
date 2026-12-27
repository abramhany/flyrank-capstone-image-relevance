from sqlalchemy import text
from sqlalchemy.orm import Session
import json
from pathlib import Path
from .session import engine
from .models import Posts



def read_josn(file_path):

    if not file_path:
        return "Error no file was found"
    
    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return data

def seed_posts(posts_list: list[dict]) -> None:
    

    """
    Takes a list of post dictionaries and inserts each into the posts table.
    """
    if not posts_list:
        print("No posts provided.")
        return

    added = 0
    skipped = 0

    with Session(engine) as session:
        session.execute(text("TRUNCATE TABLE posts RESTART IDENTITY CASCADE;"))
        session.commit()
        for post_data in posts_list:
            try:
                post = Posts(**post_data)
                session.add(post)
                session.commit()
                added += 1
                print(f"[{added}/{len(posts_list)}] Added post ID {post.id}")

            except Exception as e:
                session.rollback()
                print(f"Skipping post ({post_data}): {e}")
                skipped += 1
                continue

    print(f"Done. Added: {added}, Skipped: {skipped}")


if __name__ == "__main__":
  seed_posts(data)