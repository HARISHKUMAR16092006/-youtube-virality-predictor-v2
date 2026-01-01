import streamlit as st
import joblib
import numpy as np
import plotly.graph_objects as go

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="YouTube Virality Predictor",
    layout="wide"
)

# ---------------- LOAD MODEL ----------------
MODEL_PATH = "../model/virality_model.pkl"

try:
    model = joblib.load(MODEL_PATH)
except:
    st.error("❌ Model file not found!")
    st.stop()

# ---------------- STYLES ----------------
st.markdown("""
<style>
.main {background-color: #0e1117;}
h1, h2, h3 {color: white;}
label {color: white;}
</style>
""", unsafe_allow_html=True)

st.title("📈 YouTube Virality Predictor")

# ---------------- INPUT SECTION ----------------
st.subheader("🎯 Video Details")

col1, col2, col3 = st.columns(3)

with col1:
    title = st.text_input("Video Title")
    video_length = st.number_input("Video Length (seconds)", 10, 7200, 300)
    upload_hour = st.slider("Upload Hour", 0, 23, 18)

with col2:
    subscribers = st.number_input("Channel Subscribers", 0, value=10000)
    upload_day = st.selectbox("Upload Day", ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])
    monthly_videos = st.slider("Videos Uploaded This Month", 1, 60, 8)

with col3:
    thumbnail_quality = st.slider("Thumbnail Quality", 0.0, 1.0, 0.6)
    consistency = st.slider("Channel Consistency", 0.0, 1.0, 0.7)
    is_short = st.radio("Video Type", ["Normal", "Short"])

# ---------------- TITLE ANALYSIS ----------------
emotional_words_list = [
    "amazing","shocking","insane","crazy","secret",
    "unbelievable","best","worst","warning"
]

title_words = title.lower().split()
emotional_words = sum(1 for w in title_words if w in emotional_words_list)
title_length = len(title_words)

# ---------------- PREDICT ----------------
st.markdown("<br>", unsafe_allow_html=True)

if st.button("🚀 Predict Virality", use_container_width=True):
    features = np.array([[
        title_length,
        emotional_words,
        video_length,
        upload_hour,
        ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].index(upload_day),
        thumbnail_quality,
        subscribers,
        monthly_videos,
        consistency,
        1 if is_short == "Short" else 0
    ]])

    score = int(np.clip(model.predict(features)[0], 0, 100))

    # ---------------- GAUGE ----------------
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": "%"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "white"},
            "steps": [
                {"range": [0, 40], "color": "red"},
                {"range": [40, 70], "color": "gold"},
                {"range": [70, 100], "color": "green"}
            ],
        }
    ))

    fig.update_layout(
        paper_bgcolor="#0e1117",
        font={"color": "white"}
    )

    st.plotly_chart(fig, width="stretch")

    # ---------------- FEEDBACK ----------------
    st.subheader("💡 Recommendation")

    if score < 40:
        st.error("Low virality potential. Improve title & thumbnail.")
    elif score < 70:
        st.warning("Moderate potential. Improve consistency & emotions.")
    else:
        st.success("High virality potential! 🚀")
