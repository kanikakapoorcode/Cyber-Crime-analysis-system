from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from database import Base, engine, get_db
from routes.auth import auth_bp
from routes.crimes import crimes_bp
from routes.suspects import suspects_bp
from routes.victims import victims_bp
from routes.evidence import evidence_bp
from routes.reports import reports_bp
from routes.anomalies import anomalies_bp
from routes.forecasts import forecasts_bp
from routes.admin import admin_bp
from routes.user import user_bp
from seed import seed_database
from config import EVIDENCE_UPLOAD_DIR, JWT_SECRET

Base.metadata.create_all(bind=engine)

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = JWT_SECRET
app.config['UPLOAD_FOLDER'] = EVIDENCE_UPLOAD_DIR
CORS(app, origins=["http://localhost:3000"])
jwt = JWTManager(app)

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(crimes_bp, url_prefix='/api/crimes')
app.register_blueprint(suspects_bp, url_prefix='/api/suspects')
app.register_blueprint(victims_bp, url_prefix='/api/victims')
app.register_blueprint(evidence_bp, url_prefix='/api/evidence')
app.register_blueprint(anomalies_bp, url_prefix='/api/ml/anomalies')
app.register_blueprint(forecasts_bp, url_prefix='/api/ml/forecasts')
app.register_blueprint(reports_bp, url_prefix='/api/reports')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(user_bp, url_prefix='/api/user')

@app.route('/api/admin/seed', methods=['POST'])
def seed():
    try:
        crimes, suspects, victims, evidence = seed_database()
        # After seeding, run ML generation
        from ml.anomaly import generate_anomalies
        from ml.hotspot import generate_forecast
        db = next(get_db())
        generate_anomalies(db)
        generate_forecast(db)
        return jsonify({"message": "Database seeded and ML data generated successfully", "records": {"crimes": crimes, "suspects": suspects, "victims": victims, "evidence": evidence}}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
