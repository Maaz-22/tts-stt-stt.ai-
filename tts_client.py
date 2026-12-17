import base64
import io
import json
import os
import wave
from pathlib import Path

import requests
from dotenv import load_dotenv
BASE_URL = "https://api.tts.ai/v1"
FREE_MODELS = ["kokoro", "pocket-tts", "piper"]


def pick_option(prompt: str, count: int) -> int:
    """Prompt the user for a 1-based menu number (defaults to 1)."""
    choice = input(prompt).strip() or "1"
    idx = int(choice) - 1
    if not 0 <= idx < count:
        raise ValueError(f"Choose a number between 1 and {count}.")
    return idx


def save_wav(chunks: list[bytes], out_path: str = "output.wav") -> None:
    """Save one or more WAV chunks into a single valid WAV file."""
    if len(chunks) == 1:
        Path(out_path).write_bytes(chunks[0])
        return

    buf = io.BytesIO()
    with wave.open(buf, "wb") as dst:
        for i, chunk in enumerate(chunks):
            with wave.open(io.BytesIO(chunk), "rb") as src:
                if i == 0:
                    dst.setparams(src.getparams())
                dst.writeframes(src.readframes(src.getnframes()))
    Path(out_path).write_bytes(buf.getvalue())


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    api_key = os.getenv("TTS_API_KEY")
    if not api_key:
        raise SystemExit("TTS_API_KEY not found in .env")

    headers = {"Authorization": f"Bearer {api_key}"}

    text = input("Paste text: ").strip()
    if not text:
        raise SystemExit("No text entered.")

    print("\nBest free models:")
    for i, model in enumerate(FREE_MODELS, 1):
        print(f"  {i}. {model}")
    model = FREE_MODELS[pick_option("Select model [1]: ", len(FREE_MODELS))]

    voices_resp = requests.get(f"{BASE_URL}/voices/", params={"model": model}, headers=headers, timeout=15)
    voices_resp.raise_for_status()
    voices = voices_resp.json().get("voices", [])

    print(f"\nAvailable voices for {model}:")
    for i, v in enumerate(voices, 1):
        print(f"  {i}. {v['id']} - {v['name']} ({v.get('language')}, {v.get('gender')})")
    voice = voices[pick_option("Select voice [1]: ", len(voices))]["id"]

    resp = requests.post(
        f"{BASE_URL}/tts/stream/",
        headers=headers,
        json={"text": text, "model": model, "voice": voice, "format": "wav"},
        stream=True,
        timeout=60,
    )
    resp.raise_for_status()

    content_type = resp.headers.get("Content-Type", "").lower()
    if "application/json" in content_type:
        data = resp.json()
        if data.get("error"):
            raise SystemExit(f"API error: {data['error']}")
        audio_resp = requests.get(data["result_url"], timeout=60)
        audio_resp.raise_for_status()
        chunks = [audio_resp.content]
    else:
        chunks = []
        for line in resp.iter_lines(decode_unicode=True):
            if line and line.startswith("data:"):
                event = json.loads(line[5:].strip())
                if event.get("error"):
                    raise SystemExit(f"Stream error: {event['error']}")
                if "chunk" in event:
                    chunks.append(base64.b64decode(event["chunk"]))

    if not chunks:
        raise SystemExit("No audio returned from TTS.ai.")

    save_wav(chunks, "output.wav")
    print("Saved output.wav")


if __name__ == "__main__":
    main()

