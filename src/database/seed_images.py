from .models import Images
from .session import engine
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from pathlib import Path
"""
load and saves images in the database images table
"""

image_path = Path(r"src\images")


supported_ext = {".jpg", ".jpeg", ".png", ".webp"}
def seed_images():
    if not image_path.exists():
        print(f"Directory not found: {image_path}")
        return
    
    images = sorted(
        image.as_posix()
        for image in image_path.iterdir() 
        if  image.is_file() and image.suffix.lower() in supported_ext
    )
    
    if not images:
        print("No supported images found.")
        return
    rows = [{"location": loc} for loc in images]
    with Session(engine) as session:
        saved_images =(
            insert(Images).values(rows).on_conflict_do_nothing(index_elements=['location'])
        )
        result = session.execute(saved_images)
        session.commit()
        print(f"Scanned {len(images)} files. Inserted {result.rowcount} new images.")

if __name__ == "__main__":
    seed_images()


