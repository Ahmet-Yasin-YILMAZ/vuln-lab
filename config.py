import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "vuln-lab-dev-secret")
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DATA_DIR = DATA_DIR
