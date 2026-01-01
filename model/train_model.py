import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split

# ---------- SYNTHETIC DATA ----------
np.random.seed(42)
ROWS = 50000

df = pd.DataFrame({
    "title_length": np.random.randint(3, 20, ROWS),
    "emotional_words": np.random.randint(0, 6, ROWS),
    "video_length_sec": np.random.randint(30, 3600, ROWS),
    "upload_hour": np.random.randint(0, 24, ROWS),
    "upload_day": np.random.randint(0, 7, ROWS),
    "thumbnail_quality": np.random.uniform(0.3, 1.0, ROWS),
    "channel_subscribers": np.random.randint(100, 1_000_000, ROWS),
    "monthly_uploads": np.random.randint(1, 40, ROWS),
    "is_short": np.random.randint(0, 2, ROWS),
})

df["virality_score"] = (
    df["emotional_words"] * 10 +
    df["thumbnail_quality"] * 30 +
    np.log1p(df["channel_subscribers"]) * 5 +
    np.random.normal(0, 10, ROWS)
).clip(0, 100)

# ---------- TRAIN ----------
X = df.drop("virality_score", axis=1)
y = df["virality_score"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = GradientBoostingRegressor(
    n_estimators=200,
    learning_rate=0.08,
    max_depth=4
)

model.fit(X_train, y_train)

joblib.dump(model, "virality_model.pkl")

print("✅ Model trained and saved!")
