"""Draw a storyboard sheet and an animatic (a timed preview video) from a plan."""
import subprocess
import tempfile
import textwrap
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

from plan import Plan, sample_plan, seconds

SIZE = (720, 1280)
FADE = 0.4


def font(size: int):
    return ImageFont.load_default(size=size)


def background(colors: list[str], shift: float, size=SIZE) -> Image.Image:
    top, bottom = (ImageColor.getrgb(c) for c in colors)
    strip = Image.new("RGB", (1, size[1]))
    for y in range(size[1]):
        mix = min(1, max(0, y / size[1] * 0.8 + shift * 0.4 - 0.1))
        strip.putpixel((0, y), tuple(round(a + (b - a) * mix) for a, b in zip(top, bottom)))
    return strip.resize(size)


def frame(plan: Plan, index: int, picture: Path | None = None) -> Image.Image:
    """Draw one scene. Uses your generated picture when there is one."""
    scene = plan.scenes[index]
    if picture and picture.exists():
        image = ImageOps.fit(Image.open(picture).convert("RGB"), SIZE)
        shade = Image.new("L", SIZE, 0)
        ImageDraw.Draw(shade).rectangle((0, 820, *SIZE), fill=150)
        image.paste((0, 0, 0), mask=shade)
    else:
        image = background(plan.colors, index / max(1, len(plan.scenes) - 1))
    draw = ImageDraw.Draw(image)
    draw.text((56, 64), f"SCENE {index + 1} / {len(plan.scenes)}", font=font(26), fill="white")
    if not (picture and picture.exists()):
        draw.rounded_rectangle((56, 130, 664, 780), 28, outline="white", width=3)
        body = "\n".join(textwrap.wrap(scene.image_prompt, 34))
        draw.multiline_text((90, 170), scene.camera.upper(), font=font(24), fill="white")
        draw.multiline_text((90, 230), body, font=font(32), fill="white", spacing=14)
    draw.multiline_text((56, 850), "\n".join(textwrap.wrap(scene.caption, 18)), font=font(66), fill="white", spacing=12)
    draw.multiline_text((56, 1080), "\n".join(textwrap.wrap(scene.narration, 44)), font=font(28), fill="white", spacing=10)
    return image


def pictures(folder: Path | None, count: int) -> list[Path | None]:
    """Find scene-1.png, scene-2.jpg and so on in a folder."""
    if not folder:
        return [None] * count
    return [next(iter(sorted(folder.glob(f"scene-{i}.*"))), None) for i in range(1, count + 1)]


def sheet(plan: Plan, folder: Path | None = None) -> Image.Image:
    files, width = pictures(folder, len(plan.scenes)), 300
    height = width * SIZE[1] // SIZE[0]
    page = Image.new("RGB", (40 + len(files) * (width + 20), height + 150), "white")
    draw = ImageDraw.Draw(page)
    draw.text((30, 24), plan.title, font=font(40), fill="#222222")
    for i, file in enumerate(files):
        x = 30 + i * (width + 20)
        page.paste(frame(plan, i, file).resize((width, height)), (x, 90))
        draw.text((x, height + 102), f"{seconds(plan.scenes[i])} seconds", font=font(20), fill="#555555")
    return page


def animatic(plan: Plan, output: Path, folder: Path | None = None) -> Path:
    """Join the scenes with crossfades and slow zooms. The video is silent."""
    lengths = [seconds(scene) for scene in plan.scenes]
    with tempfile.TemporaryDirectory() as temp:
        command = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error"]
        for i, file in enumerate(pictures(folder, len(lengths))):
            path = Path(temp) / f"{i}.png"
            frame(plan, i, file).save(path)
            command += ["-i", str(path)]
        steps = [
            f"[{i}]zoompan=z='1+0.0004*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={round(t * 25)}:s={SIZE[0]}x{SIZE[1]}:fps=25,format=yuv420p[v{i}]"
            for i, t in enumerate(lengths)
        ]
        last, start = "v0", 0.0
        for i in range(1, len(lengths)):
            start += lengths[i - 1] - FADE
            steps.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE}:offset={start:.2f}[x{i}]")
            last = f"x{i}"
        command += ["-filter_complex", ";".join(steps), "-map", f"[{last}]", "-c:v", "libx264", "-movflags", "+faststart", str(output)]
        subprocess.run(command, check=True)
    return output


if __name__ == "__main__":
    here = Path(__file__).parent / "samples"
    demo = sample_plan()
    sheet(demo).save(here / "storyboard.png")
    print(animatic(demo, here / "animatic.mp4"))
