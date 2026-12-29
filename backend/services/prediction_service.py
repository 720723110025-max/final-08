import os
import cv2
import torch
import numpy as np
from PIL import Image
from torchvision import transforms
from ..models.cnn_model import DeepFakeCNN
from .face_detection import RetinaFaceDetector
from .gradcam_service import GradCAM


class PredictionService:
    def __init__(self, checkpoint_folder, output_folder):
        self.output_folder = output_folder
        self.checkpoint = os.path.join(checkpoint_folder, "best_cnn_model.pth")
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.gradcam = None
        self.face_detector = None
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    def is_ready(self):
        return os.path.isfile(self.checkpoint)

    def load(self):
        if not self.is_ready():
            raise RuntimeError("The CNN checkpoint is missing. Train the model and save best_cnn_model.pth first.")
        if self.model is None:
            self.model = DeepFakeCNN()
            self.model.load_checkpoint(self.checkpoint, self.device)
        if self.face_detector is None:
            self.face_detector = RetinaFaceDetector()
        if self.gradcam is None:
            self.gradcam = GradCAM(self.model)

    def predict(self, image_bgr, heatmap_name):
        self.load()
        faces = self.face_detector.detect_faces(image_bgr)
        if not faces:
            raise RuntimeError("No face was detected by RetinaFace.")
        face = faces[0]["face"]
        face_rgb = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(face_rgb)
        tensor = self.transform(pil_image).unsqueeze(0).to(self.device)
        with torch.enable_grad():
            logits = self.model(tensor)
            probabilities = torch.softmax(logits, dim=1)[0]
        fake_index = 1
        fake_score = float(probabilities[fake_index].item())
        prediction = "FAKE" if fake_score >= 0.5 else "REAL"
        confidence = fake_score if prediction == "FAKE" else 1.0 - fake_score
        heatmap_path = os.path.join(self.output_folder, heatmap_name)
        self.gradcam.generate(tensor, face, heatmap_path)
        return {
            "prediction": prediction,
            "confidence": round(confidence * 100, 2),
            "heatmap_path": heatmap_path,
            "face_detected": True,
            "faces_detected": len(faces),
        }
