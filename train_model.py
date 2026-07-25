import os
import sys
import tensorflow as tf
# pyrefly: ignore [missing-import]
from tensorflow.keras.applications import VGG16
# pyrefly: ignore [missing-import]
from tensorflow.keras import layers, models, optimizers
# pyrefly: ignore [missing-import]
from tensorflow.keras.preprocessing.image import ImageDataGenerator

DATASET_PATH = sys.argv[1] if len(sys.argv) > 1 else './chest_xray'
MODEL_SAVE_PATH = './models/chest_xray.h5'
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 10


def build_model():
    base = VGG16(weights='imagenet', include_top=False, input_shape=(224, 224, 3))

    for layer in base.layers[:-4]:
        layer.trainable = False

    x = base.output
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.4)(x)
    output = layers.Dense(1, activation='sigmoid')(x)

    model = models.Model(inputs=base.input, outputs=output)
    return model


def main():
    train_dir = os.path.join(DATASET_PATH, 'train')
    val_dir = os.path.join(DATASET_PATH, 'val')
    test_dir = os.path.join(DATASET_PATH, 'test')

    if not os.path.exists(train_dir):
        print(f"Dataset not found at {DATASET_PATH}")
        print("Download from: https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia")
        sys.exit(1)

    train_gen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=15,
        width_shift_range=0.1,
        height_shift_range=0.1,
        horizontal_flip=True
    )

    val_gen = ImageDataGenerator(rescale=1.0 / 255)

    train_data = train_gen.flow_from_directory(
        train_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary'
    )

    val_data = val_gen.flow_from_directory(
        val_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary'
    )

    test_data = val_gen.flow_from_directory(
        test_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary'
    )

    model = build_model()
    model.compile(
        optimizer=optimizers.Adam(learning_rate=1e-4),
        loss='binary_crossentropy',
        metrics=['accuracy']
    )

    model.summary()

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            MODEL_SAVE_PATH, save_best_only=True, monitor='val_accuracy', verbose=1
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor='val_loss', patience=3, restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss', factor=0.5, patience=2, verbose=1
        )
    ]

    os.makedirs('./models', exist_ok=True)

    history = model.fit(
        train_data,
        validation_data=val_data,
        epochs=EPOCHS,
        callbacks=callbacks
    )

    loss, accuracy = model.evaluate(test_data, verbose=0)
    print(f"\nTest Accuracy: {accuracy * 100:.2f}%")
    print(f"Model saved to {MODEL_SAVE_PATH}")

    return history


if __name__ == '__main__':
    main()
