from flask import Blueprint, session, jsonify
from sqlalchemy import func
from ..extensions import db
from ..models.database_models import DetectionHistory
from ..utils.security import login_required

statistics_bp = Blueprint("statistics", __name__)


@statistics_bp.get("/statistics")
@login_required
def statistics():
    rows = db.session.query(
        DetectionHistory.prediction,
        func.count(DetectionHistory.id),
    ).filter_by(user_id=session["user_id"]).group_by(DetectionHistory.prediction).all()
    counts = {name: 0 for name in ("REAL", "FAKE")}
    for prediction, count in rows:
        counts[prediction] = count
    total = sum(counts.values())
    recent = DetectionHistory.query.filter_by(user_id=session["user_id"]).order_by(
        DetectionHistory.created_at.desc()
    ).limit(7).all()
    trend = [{"date": r.created_at.date().isoformat(), "prediction": r.prediction} for r in reversed(recent)]
    return jsonify({
        "total": total,
        "real": counts["REAL"],
        "fake": counts["FAKE"],
        "real_percentage": round(counts["REAL"] * 100 / total, 2) if total else 0,
        "fake_percentage": round(counts["FAKE"] * 100 / total, 2) if total else 0,
        "trend": trend,
    })
