import os
import numpy as np
import tensorflow as tf
# pyrefly: ignore [missing-import]
from tensorflow.keras.applications import VGG16
# pyrefly: ignore [missing-import]
from tensorflow.keras import layers, models

OUTPUT_PATH = './models/chest_xray.h5'


def build_model():
    base = VGG16(weights='imagenet', include_top=False, input_shape=(224, 224, 3))

    for layer in base.layers:
        layer.trainable = False

    x = base.output
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.4)(x)
    output = layers.Dense(1, activation='sigmoid')(x)

    model = models.Model(inputs=base.input, outputs=output)
    return model


if __name__ == '__main__':
    os.makedirs('./models', exist_ok=True)

    print("Building model with VGG16 ImageNet weights...")
    model = build_model()
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    model.save(OUTPUT_PATH)
    print(f"Demo model saved to {OUTPUT_PATH}")
    print("NOTE: This model uses ImageNet weights only and is not fine-tuned.")
    print("Run train_model.py with the Kaggle chest X-ray dataset for accurate predictions.")
