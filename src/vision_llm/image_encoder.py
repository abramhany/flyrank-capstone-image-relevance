import base64


def image_encode(image_path):
    with open(image_path,'rb')as image:
        return base64.b64encode(image.read()).decode('utf-8')