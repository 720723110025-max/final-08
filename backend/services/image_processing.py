import cv2
import numpy as np


def read_and_validate_image(path):
    image = cv2.imread(path)
    if image is None:
        raise RuntimeError("The uploaded image could not be decoded.")
    if max(image.shape[:2]) > 5000:
        scale = 5000 / max(image.shape[:2])
        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return image
