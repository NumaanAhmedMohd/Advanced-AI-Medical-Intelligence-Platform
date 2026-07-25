import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'x9k2p7m4n1q8r3s6')
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'predictions.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    MODEL_PATH = os.path.join(BASE_DIR, 'models', 'chest_xray.h5')
    GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
