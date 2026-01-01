from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="YouTube Virality Predictor")

# Allow Streamlit to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "../model/virality_model.pkl"

model = joblib.load(MODEL_PATH)

# -------- INPUT SCHEMA --------
class VideoInput(BaseModel):
    title_length: int
    emotional_words: int
    video_length_sec: int
    upload_hour: int
    upload_day: int
    thumbnail_quality: float
    channel_subscribers: int
    monthly_uploads: int
    is_short: int  # 1 = Short, 0 = Long

@app.get("/")
def health():
    return {"status": "Backend running OK"}

@app.post("/predict")
def predict(data: VideoInput):
    X = np.array([[
        data.title_length,
        data.emotional_words,
        data.video_length_sec,
        data.upload_hour,
        data.upload_day,
        data.thumbnail_quality,
        data.channel_subscribers,
        data.monthly_uploads,
        data.is_short
    ]])

    prediction = model.predict(X)[0]
    score = int(np.clip(prediction, 0, 100))
    return {"virality_score": score}
