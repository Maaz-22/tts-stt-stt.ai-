import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_URL = "https://api.tts.ai/v1"
STT_MODELS = ["faster-whisper", "whisper", "sensevoice"]
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".webm"}


def pick_option(prompt: str, count: int) -> int:
    """Prompt the user for a 1-based menu number (defaults to 1)."""
    choice = input(prompt).strip() or "1"
    idx = int(choice) - 1
    if not 0 <= idx < count:
        raise ValueError(f"Choose a number between 1 and {count}.")
    return idx


def choose_audio_file() -> Path:
    """Let the user pick an audio file in the current folder or enter a path."""
    files = sorted(p for p in Path(".").iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTS)
    if files:
        print("Audio files found:")
        for i, p in enumerate(files, 1):
            print(f"  {i}. {p.name}")
        print(f"  {len(files) + 1}. Enter custom file path")
        choice = pick_option("Select file [1]: ", len(files) + 1)
        if choice < len(files):
            return files[choice]

    raw = input("Enter audio file path: ").strip()
    path = Path(raw)
    if not path.is_file():
        raise SystemExit(f"File not found: {path}")
    return path


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    api_key = os.getenv("TTS_API_KEY")
    if not api_key:
        raise SystemExit("TTS_API_KEY not found in .env")

    headers = {"Authorization": f"Bearer {api_key}"}

    audio_path = choose_audio_file()

    print("\nSTT models:")
    for i, model in enumerate(STT_MODELS, 1):
        print(f"  {i}. {model}")
    model = STT_MODELS[pick_option("Select model [1]: ", len(STT_MODELS))]

    print(f"\nUploading {audio_path.name} ({model})...")
    with audio_path.open("rb") as f:
        resp = requests.post(
            f"{BASE_URL}/stt/",
            headers=headers,
            files={"file": (audio_path.name, f)},
            data={"model": model},
            timeout=60,
        )
    resp.raise_for_status()
    job = resp.json()
    job_uuid = job.get("uuid") or job.get("job_id")
    if not job_uuid:
        raise SystemExit(f"Unexpected response: {job}")

    print(f"Queued (credits used: {job.get('credits_used', '?')}).")
    for sec in range(1, 121):
        res = requests.get(
            f"{BASE_URL}/speech/results/",
            params={"uuid": job_uuid},
            headers=headers,
            timeout=15,
        )
        res.raise_for_status()
        data = res.json()
        status = data.get("status", "unknown")
        print(f"\rStatus: {status} ({sec}s)...", end="", flush=True)
        if status == "completed":
            print()
            segments = data.get("segments", [])
            transcript = " ".join(s.get("text", "").strip() for s in segments).strip() or data.get("text", "")
            print(f"\nLanguage: {data.get('language', 'unknown')}")
            print(f"Transcript:\n{transcript}")
            return
        if status == "failed":
            print()
            raise SystemExit(f"Transcription failed: {data}")
        time.sleep(1)

    print()
    raise SystemExit("Timed out waiting for transcription.")


if __name__ == "__main__":
    main()
