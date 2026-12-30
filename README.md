# 🎬 Script to Storyboard

Type a topic and get a short video plan: a script, scenes, matching image and motion prompts, and a timed preview.

AI video tools make one clip at a time, so characters and styles often change between scenes. This app writes all the prompts together and repeats the character and style in each one. The preview lets you fix the pacing before you spend credits on video.

Run `python render.py` to make the sample storyboard and video.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Click **Show the sample** to try it without a key. Add a [Gemini API key](https://aistudio.google.com) to write your own.

## Use your own pictures

Generate a picture for each scene, save them as `scene-1.png`, `scene-2.png` and so on, then run:

```python
from pathlib import Path
from plan import sample_plan
from render import animatic

animatic(sample_plan(), Path("video.mp4"), Path("my-pictures"))
```

## How it works

1. `plan.py` asks Gemini for a plan in a fixed structure and checks it with Pydantic.
2. Each scene's length comes from its word count, at about 2.5 spoken words a second.
3. `render.py` draws the frames and joins them with FFmpeg.

Tests: `pytest`

## Limits

The preview has no sound, and it shows prompts until you add pictures.

Written with AI assistance (Claude).
