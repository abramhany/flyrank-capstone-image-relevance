from sqlalchemy import select , insert
from .session import engine
from .models import Images , metrics, Tag
from sqlalchemy.orm import Session 
from pathlib import Path
from tools.image_encoder import image_encode
from classifier.classifier import image_classifier
import time


def tag_image(batch_size:int=50):

    done = 0
    skipped = 0

    with Session(engine) as session:

        stmt = select(Images).where(~Images.tag.has()).limit(batch_size)
        pending_images = session.scalars(stmt).all()

    
        for image in pending_images:
            image_path = Path(image.location)


            if not image_path.exists():
                    print(f"Directory not found: {image_path}")
                    skipped +=1
                    continue

                
            enc_image = image_encode(image_path=image_path)

            if not enc_image:
                print("Error image not encoded")
                skipped +=1
                continue

            try:
                result_metric = image_classifier(enc_image)
            except Exception as e:
                print(f"Classifier failed for image {image.id}: {e}")
                skipped += 1
                time.sleep(21)
                continue

            result = result_metric[0]

            metric = result_metric[1]
            metric = metrics(**metric)
            result = Tag(**result,image_id=image.id)
            session.add_all([metric,result])
            done+=1
            session.commit()
        
    print(f"number of completed tag {done} and the number of skiped tags {skipped}")
    
if __name__ == "__main__":
    tag_image()


        

