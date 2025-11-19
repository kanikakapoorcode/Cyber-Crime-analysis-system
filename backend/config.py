
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = "postgresql+psycopg2://postgres:root@localhost:5432/cybercrime"

# Simple secret key for JWT (demo only).
JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-demo-key")
JWT_ALGO = "HS256"
TOKEN_EXP_MINUTES = 60

UPLOAD_ROOT = os.path.join(BASE_DIR, "uploads")
EVIDENCE_UPLOAD_DIR = os.path.join(UPLOAD_ROOT, "evidence")
os.makedirs(EVIDENCE_UPLOAD_DIR, exist_ok=True)
EVIDENCE_PUBLIC_PATH = os.path.relpath(EVIDENCE_UPLOAD_DIR, BASE_DIR)
ALLOWED_EVIDENCE_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}
DEFAULT_IP_ADDRESS = "0.0.0.0"
