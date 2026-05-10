# Brat — Voice AI Assistant

A voice-first AI assistant modelled after JARVIS from Iron Man. Speak to it, it listens, thinks, and talks back — entirely free, runs locally on your Mac.

**Stack:** Faster-Whisper (speech-to-text) → Llama 3.2 via Ollama (AI brain) → macOS `say` command (text-to-speech)

---

## Files

| File | What it does |
|---|---|
| `main.py` | Entry point. Runs the loop: listen → transcribe → chat → speak |
| `listen.py` | Records mic audio and stops when you go silent |
| `transcribe.py` | Converts your recorded audio to text using Whisper (tiny model) |
| `agent.py` | Sends your text to Llama 3.2 via Ollama and returns a reply |
| `speak.py` | Reads the reply aloud using the macOS `say` command (Daniel voice) |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for environment variables (none needed currently) |
| `STARTUP.md` | Quick reference for startup commands |

## Folders

| Folder | What it does |
|---|---|
| `venv/` | Python virtual environment (not committed to git) |
| `__pycache__/` | Python bytecode cache (auto-generated, ignore) |

---

## Quickstart

**Terminal 1:**
```bash
ollama serve
```

**Terminal 2:**
```bash
cd /Users/bharatsingh/Desktop/AI_Agent/brat
source venv/bin/activate
python main.py
```

Press `Ctrl+C` to shut down.

---

## How it works

1. **listen.py** opens the mic and records until it detects 0.8s of silence
2. **transcribe.py** runs the audio through OpenAI's Whisper (tiny, local, free)
3. **agent.py** sends the transcript to Llama 3.2 running locally via Ollama
4. **speak.py** reads the response aloud using the built-in macOS `say -v Daniel` command

No cloud APIs. No API keys. No cost.
