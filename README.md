# MedVision AI – Chest X-Ray Analysis Platform

A full-stack AI application that analyzes chest X-ray images to detect pneumonia using deep learning, generates Grad-CAM explainability heatmaps, produces AI-assisted medical reports, and stores all results via a REST API backed by SQLite.

---

## Features

- **Deep Learning Model** – VGG16-based CNN trained on the Kaggle Chest X-Ray (Pneumonia) dataset
- **Grad-CAM Explainability** – Highlights regions of the X-ray that influenced the prediction
- **AI Medical Reports** – Generated via Groq LLM (llama3-8b-8192) with a professional template fallback
- **REST API** – Flask endpoints for prediction, history, and statistics
- **SQLite Database** – Stores all predictions with timestamps
- **Web UI** – Clean dark-themed interface with drag-and-drop upload

---

## Project Structure

```
medical-ai-platform/
├── app/
│   ├── __init__.py       # Flask app factory
│   ├── routes.py         # API and page routes
│   ├── model.py          # Model loading and inference
│   ├── gradcam.py        # Grad-CAM implementation
│   ├── report.py         # LLM and template report generation
│   ├── database.py       # SQLAlchemy Prediction model
│   └── utils.py          # File handling helpers
├── models/               # Trained model weights (chest_xray.h5)
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── uploads/          # Uploaded and processed images
├── templates/
│   └── index.html
├── train_model.py        # Model training script
├── create_demo_model.py  # Quick model setup without training
├── config.py
├── run.py
├── requirements.txt
└── Dockerfile
```

---

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/NumaanAhmedMohd/Advanced-AI-Medical-Intelligence-Platform.git
cd Advanced-AI-Medical-Intelligence-Platform/medical-ai-platform
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your Groq API key (optional — a template report will be used without it):

```
GROQ_API_KEY=your_groq_key_here
SECRET_KEY=any_random_string
```

### 5. Prepare the model

**Option A – Train the model** (requires Kaggle Chest X-Ray dataset):

Download the dataset from [Kaggle](https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia) and extract it to a `chest_xray/` folder, then:

```bash
python train_model.py ./chest_xray
```

**Option B – Create demo model** (no dataset required, runs instantly):

```bash
python create_demo_model.py
```

### 6. Run the application

```bash
python run.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/predict` | Upload X-ray, returns prediction + Grad-CAM + report |
| `GET` | `/api/history` | Paginated list of past predictions |
| `GET` | `/api/prediction/<id>` | Single prediction by ID |
| `GET` | `/api/stats` | Aggregate counts |
| `DELETE` | `/api/prediction/<id>` | Delete a prediction record |

### Example – Predict

```bash
curl -X POST http://localhost:5000/api/predict \
  -F "image=@chest_xray.jpg"
```

Response:

```json
{
  "id": 1,
  "prediction": "Pneumonia",
  "confidence": 93.4,
  "image_url": "/static/uploads/abc123.jpg",
  "gradcam_url": "/static/uploads/cam_abc123.jpg",
  "report": "Imaging Impression: ...",
  "timestamp": "2025-01-15 10:30:00"
}
```

---

## Docker

```bash
docker build -t medvision-ai .
docker run -p 5000:5000 -e GROQ_API_KEY=your_key medvision-ai
```

---

## Model Details

- **Architecture**: VGG16 (ImageNet pre-trained) + Global Average Pooling + Dense (256) + Dropout (0.4) + Dense (1, sigmoid)
- **Task**: Binary classification — Normal vs. Pneumonia
- **Dataset**: [Chest X-Ray Images (Pneumonia)](https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia)
- **Input size**: 224 × 224 × 3
- **Explainability**: Grad-CAM on the last Conv2D layer

---

## Dataset

The model is trained on the publicly available [Chest X-Ray Images dataset](https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia) from Kaggle, which contains 5,863 labeled chest X-ray images across two classes: Normal and Pneumonia.

---

## Disclaimer

This application is intended for research and educational purposes only. It should not be used as a substitute for professional medical diagnosis. All AI-generated reports must be reviewed by a licensed medical professional.
