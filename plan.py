"""Turn a topic into a short video plan: script, scenes and image/video prompts."""
import os
from pathlib import Path

from pydantic import BaseModel, Field

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
SAMPLE = Path(__file__).parent / "samples" / "monsoon-chai.json"


class Scene(BaseModel):
    narration: str = Field(description="One spoken sentence, at most 18 words")
    caption: str = Field(description="On-screen text, at most 6 words")
    camera: str = Field(description="Shot type and movement, such as 'slow push in'")
    image_prompt: str = Field(description="Prompt for an image model: subject, setting, light, style")
    motion_prompt: str = Field(description="Prompt for an image-to-video model: what moves and how")


class Plan(BaseModel):
    title: str
    style: str = Field(description="One visual style shared by every scene")
    colors: list[str] = Field(description="Two hex colours that fit the mood", min_length=2, max_length=2)
    scenes: list[Scene] = Field(min_length=1, max_length=8)


def seconds(scene: Scene) -> float:
    """Give each scene enough time to be read aloud at about 2.5 words a second."""
    return round(max(2.5, len(scene.narration.split()) / 2.5 + 0.6), 1)


def write_plan(api_key: str, topic: str, scenes: int = 5, tone: str = "warm") -> Plan:
    from google import genai
    from google.genai import types

    prompt = (
        f"Plan a vertical short video about: {topic}\nTone: {tone}\nScenes: {scenes}\n"
        "Open with a hook in the first scene. Tell one clear story and end with a takeaway. "
        "Repeat the main character and the visual style in every image prompt so the scenes match. "
        "Do not use real people, brands or invented statistics."
    )
    response = genai.Client(api_key=api_key).models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=Plan),
    )
    return Plan.model_validate_json(response.text)


def sample_plan() -> Plan:
    return Plan.model_validate_json(SAMPLE.read_text(encoding="utf-8"))
