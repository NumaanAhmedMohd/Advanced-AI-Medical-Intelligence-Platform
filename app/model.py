import numpy as np
import os
from PIL import Image

_model = None
CLASS_NAMES = ['Normal', 'Pneumonia']


def get_model():
    global _model
    if _model is None:
        import tensorflow as tf
        from flask import current_app
        model_path = current_app.config['MODEL_PATH']
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model weights not found at {model_path}. "
                "Run train_model.py or create_demo_model.py first."
            )
        _model = tf.keras.models.load_model(model_path)
    return _model


def preprocess(image_path):
    img = Image.open(image_path).convert('RGB')
    img = img.resize((224, 224))
    arr = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0)


def predict(image_path):
    model = get_model()
    arr = preprocess(image_path)
    raw = model.predict(arr, verbose=0)
    score = float(raw[0][0])

    if score >= 0.5:
        label = 'Pneumonia'
        confidence = score
    else:
        label = 'Normal'
        confidence = 1.0 - score

    return label, confidence
