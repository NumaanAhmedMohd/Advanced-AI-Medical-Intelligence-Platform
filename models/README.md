# Models Directory

This directory stores the trained model weights.

## chest_xray.h5

The trained VGG16-based model for pneumonia detection is **not included in the repository** due to file size.

### How to get the model

**Option A — Create a demo model instantly (no dataset required):**

```bash
python create_demo_model.py
```

**Option B — Train the full model:**

1. Download the [Chest X-Ray Pneumonia dataset](https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia) from Kaggle
2. Extract it to a `chest_xray/` folder in the project root
3. Run:

```bash
python train_model.py ./chest_xray
```

The model will be saved to `models/chest_xray.h5`.
