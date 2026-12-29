from database import seed_image_embedding
from database import seed_images
from  database import seed_posts
from database import seed_post_embeddings
from database import tag_image
import json
from pathlib import Path

file_path = Path(r"src\database\posts.json")

with file_path.open("r", encoding="utf-8") as f:
    data: list[dict] = json.load(f)




if __name__ == "__main__":
    print(data)
    #seed_posts(data)
    seed_images()
    tag_image()
    seed_image_embedding()
    seed_post_embeddings()