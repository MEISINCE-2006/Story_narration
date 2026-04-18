import os
import re
import time
import requests
import urllib.parse
from PIL import Image, ImageDraw
from io import BytesIO
from dotenv import load_dotenv
import pyttsx3
from cerebras.cloud.sdk import Cerebras
load_dotenv()
API_KEY = os.getenv("CEREBRAS_API_KEY")

if not API_KEY:
    raise ValueError("CEREBRAS_API_KEY not found in .env")

client = Cerebras(api_key=API_KEY)
def generate_story(prompt):
    response = client.chat.completions.create(
        model="llama3.1-8b",
        messages=[{
            "role": "user",
            "content": f"""
Write a horror story in EXACTLY 5 scenes.

Format:
Scene 1: Title
Description

Scene 2: Title
Description

Scene 3: Title
Description

Scene 4: Title
Description

Scene 5: Title
Description

Story idea: {prompt}

Only output scenes.
"""
        }],
        temperature=0.8
    )

    return response.choices[0].message.content
def extract_scenes(story):
    return re.findall(r"Scene \d+:.*?(?=Scene \d+:|$)", story, re.DOTALL)
def generate_image(prompt, filename):
    os.makedirs("outputs", exist_ok=True)

    # Clean + shorten prompt
    clean_prompt = " ".join(prompt.split())[:50]
    encoded = urllib.parse.quote(clean_prompt)

    url = f"https://image.pollinations.ai/prompt/{encoded}"

    # Retry logic
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=8)

            if response.status_code == 200:
                img = Image.open(BytesIO(response.content)).convert("RGB")
                img.save(filename)
                return filename
            else:
                print(f"Attempt {attempt+1}: API failed {response.status_code}")

        except Exception as e:
            print(f"Attempt {attempt+1} error:", e)

        time.sleep(1)
    print("Using fallback image")

    img = Image.new("RGB", (720, 480), color=(30, 30, 60))
    draw = ImageDraw.Draw(img)
    draw.text((50, 200), "Image Unavailable", fill=(255, 255, 255))

    img.save(filename)

    return filename

def generate_audio(text, filename):
    engine = pyttsx3.init()
    engine.save_to_file(text, filename)
    engine.runAndWait()


# -------------------------------
# 5. Pipeline (ON DEMAND)
# -------------------------------
def process_scene(scene, index):
    parts = scene.split("\n", 1)
    title = parts[0]
    description = parts[1] if len(parts) > 1 else ""

    img_path = f"outputs/scene_{index}.png"
    audio_path = f"outputs/scene_{index}.mp3"

    generate_image(
        f"horror, dark lighting, {description[:50]}",
        img_path
    )

    generate_audio(description, audio_path)

    return {
        "title": title,
        "description": description,
        "image": img_path,
        "audio": audio_path
    }