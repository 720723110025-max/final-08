import os
import time
import uuid
import cv2
from flask import Blueprint, request, session, jsonify, send_from_directory, current_app
from ..extensions import db
from ..models.database_models import DetectionHistory
from ..utils.security import login_required
from ..utils.validators import allowed_file, safe_filename
from ..services.image_processing import read_and_validate_image
from ..services.video_processing import extract_representative_frames
from ..services.prediction_service import PredictionService

prediction_bp = Blueprint("prediction", __name__)


def service():
    return PredictionService(current_app.config["CHECKPOINT_FOLDER"], current_app.config["OUTPUT_FOLDER"])


def save_record(filename, file_type, result, processing_time, original_path, heatmap_path):
    record = DetectionHistory(
        user_id=session["user_id"],
        filename=filename,
        file_type=file_type,
        prediction=result["prediction"],
        confidence=result["confidence"],
        processing_time=processing_time,
        original_file_path=original_path,
        heatmap_file_path=heatmap_path,
    )
    db.session.add(record)
    db.session.commit()
    return record


@prediction_bp.post("/image")
@login_required
def predict_image():
    if "file" not in request.files:
        return jsonify({"error": "No image file was uploaded"}), 400
    upload = request.files["file"]
    if not upload.filename or not allowed_file(upload.filename, current_app.config["ALLOWED_IMAGE_EXTENSIONS"]):
        return jsonify({"error": "Only JPG, JPEG and PNG images are allowed"}), 400
    start = time.perf_counter()
    filename = f"{uuid.uuid4().hex}_{safe_filename(upload.filename)}"
    original_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    upload.save(original_path)
    try:
        image = read_and_validate_image(original_path)
        result = service().predict(image, f"{uuid.uuid4().hex}_heatmap.jpg")
    except RuntimeError as exc:
        os.remove(original_path)
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        os.remove(original_path)
        return jsonify({"error": f"Prediction failed: {exc}"}), 500
    processing_time = round(time.perf_counter() - start, 3)
    record = save_record(upload.filename, "image", result, processing_time, original_path, result["heatmap_path"])
    return jsonify({
        "id": record.id,
        "prediction": result["prediction"],
        "confidence": result["confidence"],
        "processing_time": processing_time,
        "faces_detected": result["faces_detected"],
        "original_file": f"/api/predict/files/upload/{filename}",
        "heatmap_file": f"/api/predict/files/output/{os.path.basename(result['heatmap_path'])}",
        "model": "ResNet18 CNN",
        "face_detector": "RetinaFace",
        "resolution": f"{image.shape[1]} x {image.shape[0]}",
    })


@prediction_bp.post("/video")
@login_required
def predict_video():
    if "file" not in request.files:
        return jsonify({"error": "No video file was uploaded"}), 400
    upload = request.files["file"]
    if not upload.filename or not allowed_file(upload.filename, current_app.config["ALLOWED_VIDEO_EXTENSIONS"]):
        return jsonify({"error": "Only MP4, AVI and MOV videos are allowed"}), 400
    start = time.perf_counter()
    filename = f"{uuid.uuid4().hex}_{safe_filename(upload.filename)}"
    original_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    upload.save(original_path)
    try:
        frames = extract_representative_frames(original_path)
        if not frames:
            raise RuntimeError("No readable frames were found in the video.")
        predictor = service()
        frame_results = []
        for index, frame in enumerate(frames):
            frame_result = predictor.predict(frame, f"{uuid.uuid4().hex}_frame_heatmap.jpg")
            frame_results.append(frame_result)
        fake_votes = sum(r["prediction"] == "FAKE" for r in frame_results)
        overall = "FAKE" if fake_votes > len(frame_results) / 2 else "REAL"
        confidences = [r["confidence"] for r in frame_results]
        confidence = round(sum(confidences) / len(confidences), 2)
        heatmap_path = frame_results[-1]["heatmap_path"]
    except RuntimeError as exc:
        os.remove(original_path)
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        os.remove(original_path)
        return jsonify({"error": f"Video prediction failed: {exc}"}), 500
    processing_time = round(time.perf_counter() - start, 3)
    result = {"prediction": overall, "confidence": confidence}
    record = save_record(upload.filename, "video", result, processing_time, original_path, heatmap_path)
    return jsonify({
        "id": record.id,
        "prediction": overall,
        "confidence": confidence,
        "processing_time": processing_time,
        "frames_processed": len(frames),
        "faces_detected": sum(r["faces_detected"] for r in frame_results),
        "frame_results": [{"prediction": r["prediction"], "confidence": r["confidence"]} for r in frame_results],
        "original_file": f"/api/predict/files/upload/{filename}",
        "heatmap_file": f"/api/predict/files/output/{os.path.basename(heatmap_path)}",
        "model": "ResNet18 CNN",
        "face_detector": "RetinaFace",
    })


@prediction_bp.get("/files/<kind>/<filename>")
@login_required
def serve_file(kind, filename):
    folder = current_app.config["UPLOAD_FOLDER"] if kind == "upload" else current_app.config["OUTPUT_FOLDER"]
    return send_from_directory(folder, filename)
