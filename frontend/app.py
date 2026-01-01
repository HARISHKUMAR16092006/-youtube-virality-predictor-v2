import streamlit as st
import requests
import plotly.graph_objects as go
from PIL import Image

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="YouTube Virality Predictor",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BACKEND_URL = "http://127.0.0.1:9000/predict"

# ---------------- STYLE ----------------
st.markdown("""
<style>
.main {background-color: #0e1117;}
h1, h2, h3, h4, label {color: white;}
.stButton>button {
    background-color: #00c853;
    color: black;
    font-weight: bold;
    font-size: 18px;
    height: 50px;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.title("📈 YouTube Virality Predictor")
st.caption("AI-powered prediction for your video performance")

# ---------------- INPUT SECTION ----------------
st.subheader("🎯 Video Details")

col1, col2, col3 = st.columns(3)

with col1:
    title = st.text_input("Video Title")
    upload_hour = st.slider("Upload Hour", 0, 23, 18)
    upload_day = st.selectbox("Upload Day", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])

with col2:
    subscribers = st.number_input("Channel Subscribers", min_value=0, value=10000)
    monthly_uploads = st.slider("Videos Uploaded This Month", 1, 60, 8)
    is_short = st.radio("Video Type", ["Normal Video", "Short"])

with col3:
    thumbnail_quality = st.slider("Thumbnail Quality (Manual)", 0.0, 1.0, 0.6)
    video_minutes = st.number_input("Video Length (Minutes)", min_value=0, value=5)
    video_seconds = st.number_input("Video Length (Seconds)", min_value=0, max_value=59, value=0)

video_length_sec = video_minutes * 60 + video_seconds

# ---------------- THUMBNAIL UPLOAD ----------------
st.subheader("🖼 Thumbnail Upload (Optional)")
thumbnail = st.file_uploader("Upload Thumbnail", type=["png", "jpg", "jpeg"])

if thumbnail:
    image = Image.open(thumbnail)
    st.image(image, caption="Uploaded Thumbnail", width="stretch")

# ---------------- TITLE ANALYSIS ----------------
emotional_words_list = [
    "amazing", "shocking", "insane", "crazy", "secret",
    "unbelievable", "best", "worst", "warning", "hidden"
]

title_words = title.lower().split()
title_length = len(title_words)
emotional_words = sum(1 for w in title_words if w in emotional_words_list)

st.markdown(f"""
- **Title Words:** {title_length}
- **Emotional Words Detected:** {emotional_words}
""")

# ---------------- PREDICT BUTTON ----------------
st.markdown("<br>", unsafe_allow_html=True)
predict = st.button("🚀 Predict Virality", width="stretch")

# ---------------- PREDICTION ----------------
if predict:
    payload = {
        "title_length": title_length,
        "emotional_words": emotional_words,
        "video_length_sec": video_length_sec,
        "upload_hour": upload_hour,
        "upload_day": ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].index(upload_day),
        "thumbnail_quality": thumbnail_quality,
        "channel_subscribers": subscribers,
        "monthly_uploads": monthly_uploads,
        "is_short": 1 if is_short == "Short" else 0
    }

    try:
        res = requests.post(BACKEND_URL, json=payload)
        score = int(res.json()["virality_score"])

        # ---------------- SPEEDOMETER ----------------
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%"},  # 🔥 FIX HERE
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "white"},
                "steps": [
                    {"range": [0, 40], "color": "#ff4d4d"},
                    {"range": [40, 70], "color": "#ffcc00"},
                    {"range": [70, 100], "color": "#00e676"}
                ]
            }
        ))

        fig.update_layout(
            paper_bgcolor="#0e1117",
            font={"color": "white"}
        )

        st.plotly_chart(fig, width="stretch")

        # ---------------- RECOMMENDATIONS ----------------
        st.subheader("💡 Recommendations")

        if score < 40:
            st.error("Improve title emotion, thumbnail quality, and posting strategy.")
        elif score < 70:
            st.warning("Good potential — refine title and increase consistency.")
        else:
            st.success("High virality potential 🚀 Keep it up!")

    except Exception as e:
        st.error(f"❌ Backend connection failed: {e}")
