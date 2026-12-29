from flask import Blueprint, request, session, jsonify
from ..extensions import db
from ..models.database_models import DetectionHistory
from ..utils.security import login_required

history_bp = Blueprint("history", __name__)


@history_bp.get("/")
@login_required
def list_history():
    query = DetectionHistory.query.filter_by(user_id=session["user_id"])
    search = request.args.get("search", "").strip()
    prediction = request.args.get("prediction")
    if search:
        query = query.filter(DetectionHistory.filename.ilike(f"%{search}%"))
    if prediction in {"REAL", "FAKE"}:
        query = query.filter_by(prediction=prediction)
    page = max(int(request.args.get("page", 1)), 1)
    per_page = min(max(int(request.args.get("per_page", 10)), 1), 100)
    pagination = query.order_by(DetectionHistory.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    items = [{
        "id": item.id,
        "filename": item.filename,
        "file_type": item.file_type,
        "prediction": item.prediction,
        "confidence": item.confidence,
        "processing_time": item.processing_time,
        "created_at": item.created_at.isoformat(),
    } for item in pagination.items]
    return jsonify({"items": items, "total": pagination.total, "page": page, "pages": pagination.pages})


@history_bp.get("/<int:item_id>")
@login_required
def get_history(item_id):
    item = DetectionHistory.query.filter_by(id=item_id, user_id=session["user_id"]).first()
    if not item:
        return jsonify({"error": "History record not found"}), 404
    return jsonify({
        "id": item.id,
        "filename": item.filename,
        "file_type": item.file_type,
        "prediction": item.prediction,
        "confidence": item.confidence,
        "processing_time": item.processing_time,
        "original_file": "/api/predict/files/upload/" + __import__("os").path.basename(item.original_file_path),
        "heatmap_file": "/api/predict/files/output/" + (__import__("os").path.basename(item.heatmap_file_path) if item.heatmap_file_path else ""),
        "created_at": item.created_at.isoformat(),
        "model": "ResNet18 CNN",
        "face_detector": "RetinaFace",
    })


@history_bp.delete("/<int:item_id>")
@login_required
def delete_history(item_id):
    item = DetectionHistory.query.filter_by(id=item_id, user_id=session["user_id"]).first()
    if not item:
        return jsonify({"error": "History record not found"}), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Record deleted"})
