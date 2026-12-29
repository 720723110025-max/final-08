import cv2
import numpy as np


class RetinaFaceDetector:
    def __init__(self):
        try:
            from retinaface import RetinaFace
            self.detector = RetinaFace
        except Exception as exc:
            raise RuntimeError(
                "RetinaFace could not be initialized. Install retina-face and its dependencies "
                "from the backend requirements file."
            ) from exc

    def detect_faces(self, image):
        faces = self.detector.detect_faces(image)
        if not isinstance(faces, dict):
            return []
        results = []
        for info in faces.values():
            if not isinstance(info, dict):
                continue
            area = info.get("facial_area")
            if not area or len(area) < 4:
                continue
            x1, y1, x2, y2 = map(int, area)
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(image.shape[1], x2), min(image.shape[0], y2)
            crop = image[y1:y2, x1:x2]
            if crop.size:
                results.append({"box": [x1, y1, x2, y2], "face": crop})
        return results
