import streamlit as st
import threading
from video_engine import start_virtual_camera

st.set_page_config(page_title="Live Video Broadcaster", layout="centered")
st.title("🎥 Live Video Broadcaster")
st.markdown("Control your virtual camera with real-time background effects.")

st.sidebar.header("⚙️ Settings")
camera_index = st.sidebar.selectbox("Camera", [0, 1, 2])
mode = st.sidebar.radio("Background Mode", ["none", "blur", "image"])
blur_strength = st.sidebar.slider("Blur Strength", 15, 55, 31, step=2)
fps = st.sidebar.slider("FPS", 10, 30, 20)

bg_path = "assets/background.jpg"

if "running" not in st.session_state:
    st.session_state.running = False 

def stop_flag():
    return not st.session_state.running

def start_camera():
    start_virtual_camera(
        cam_index=camera_index,
        mode=mode,
        blur_strength=blur_strength,
        fps=fps,
        bg_image_path=bg_path,
        stop_flag=stop_flag
    )

col1, col2 = st.columns(2)

with col1:
    if st.button("▶️ Start Virtual Camera"):
        if not st.session_state.running:
            st.session_state.running = True
            threading.Thread(target=start_camera, daemon=True).start()
            st.success("Virtual camera started!")

with col2:
    if st.button("⏹️ Stop"):
        st.session_state.running = False
        st.warning("Virtual camera stopped")

st.info("Open Google Meet / Zoom / OBS → Camera → PyVirtualCam")