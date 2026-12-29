import os
from flask import Flask, jsonify
from flask_cors import CORS
from .config import Config
from .extensions import db
from .routes.auth_routes import auth_bp
from .routes.prediction_routes import prediction_bp
from .routes.history_routes import history_bp
from .routes.statistics_routes import statistics_bp


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["OUTPUT_FOLDER"], exist_ok=True)
    os.makedirs(app.config["CHECKPOINT_FOLDER"], exist_ok=True)

    CORS(app, supports_credentials=True)
    db.init_app(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(prediction_bp, url_prefix="/api/predict")
    app.register_blueprint(history_bp, url_prefix="/api/history")
    app.register_blueprint(statistics_bp, url_prefix="/api")

    with app.app_context():
        db.create_all()

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "database": "connected"})

    @app.get("/api/model-info")
    def model_info():
        checkpoint = os.path.join(app.config["CHECKPOINT_FOLDER"], "best_cnn_model.pth")
        return jsonify({
            "model": "ResNet18 CNN",
            "faceDetector": "RetinaFace",
            "explainability": "Grad-CAM",
            "trained": os.path.isfile(checkpoint),
            "framework": "PyTorch",
        })

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify({"error": "File exceeds the maximum upload size"}), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
