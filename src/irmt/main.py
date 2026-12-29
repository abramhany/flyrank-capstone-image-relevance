from database import (seed_image_embedding , tag_image , seed_images , seed_posts ,seed_post_embeddings)
from service.matching import  find_similar_images
import json
from pathlib import Path

file_path = Path(r"src\database\posts.json")

with file_path.open("r", encoding="utf-8") as f:
    data: list[dict] = json.load(f)




if __name__ == "__main__":
    find_similar_images()