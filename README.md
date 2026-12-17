# TTS & STT Python Clients (`tts.ai`)

Simple interactive Python scripts for **Text-to-Speech** (`tts_client.py`) and **Speech-to-Text** (`stt_client.py`) using the [tts.ai](https://tts.ai) API.

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Maaz-22/tts-stt-stt.ai-.git
   cd tts-stt-stt.ai-
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Linux/macOS
   # .venv\Scripts\activate    # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your `tts.ai` API key**
   ```bash
   cp .env.example .env
   ```
   Open `.env` and replace `sk-tts-your-api-key-here` with your `tts.ai` API key.

## Usage

### Text-to-Speech (`tts_client.py`)
```bash
python tts_client.py
```
* Paste your text, choose a model (`kokoro`, `pocket-tts`, or `piper`), pick a voice, and it saves `output.wav`.

### Speech-to-Text (`stt_client.py`)
```bash
python stt_client.py
```
* Select an audio file (`.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`, `.webm`) and an STT model (`faster-whisper`, `whisper`, or `sensevoice`) to print the transcript.
