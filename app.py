import os
import tempfile
from pathlib import Path

import streamlit as st

from plan import sample_plan, seconds, write_plan
from render import animatic, sheet

st.set_page_config(page_title="Script to Storyboard", page_icon="🎬", layout="wide")
st.title("🎬 Script to Storyboard")
st.caption("Type a topic. Get a script, scene prompts and a timed preview for a short AI video.")

with st.sidebar:
    key = st.text_input("Gemini API key", type="password") or os.getenv("GEMINI_API_KEY", "")
    count = st.slider("Scenes", 3, 8, 5)
    tone = st.selectbox("Tone", ["warm", "funny", "dramatic", "calm", "educational"])

topic = st.text_input("What is your video about?")
left, right = st.columns(2)
if left.button("Write my storyboard", type="primary", disabled=not (key and topic)):
    try:
        with st.spinner("Writing the scenes…"):
            st.session_state.plan = write_plan(key, topic, count, tone)
    except Exception as error:
        st.error(f"Gemini could not write the plan: {error}")
if right.button("Show the sample (no key needed)"):
    st.session_state.plan = sample_plan()

if plan := st.session_state.get("plan"):
    st.image(sheet(plan))
    for number, scene in enumerate(plan.scenes, start=1):
        with st.expander(f"Scene {number}: {scene.caption} ({seconds(scene)} s)"):
            st.write(scene.narration)
            st.markdown("**Image prompt**")
            st.code(scene.image_prompt, language=None, wrap_lines=True)
            st.markdown("**Motion prompt**")
            st.code(scene.motion_prompt, language=None, wrap_lines=True)
    st.download_button("Download the plan", plan.model_dump_json(indent=2), "storyboard.json")
    if st.button("Make the preview video"):
        with st.spinner("Rendering…"), tempfile.TemporaryDirectory() as folder:
            st.session_state.video = animatic(plan, Path(folder) / "animatic.mp4").read_bytes()
            st.session_state.video_title = plan.title
    if st.session_state.get("video_title") == plan.title:
        st.video(st.session_state.video)
