from datetime import datetime
from . import db


class Prediction(db.Model):
    __tablename__ = 'predictions'

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    original_filename = db.Column(db.String(200))
    predicted_class = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    gradcam_path = db.Column(db.String(200))
    report = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'predicted_class': self.predicted_class,
            'confidence': round(self.confidence * 100, 2),
            'gradcam_path': self.gradcam_path,
            'report': self.report,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        }
