# Brat — Terminal Mode

## Every time

**Terminal 1 — Start Ollama:**
```bash
ollama serve
```

**Terminal 2 — Run Brat:**
```bash
cd /Users/bharatsingh/Desktop/AI_Agent/brat
source venv/bin/activate
python main.py
```

Press `Ctrl+C` to shut down.

---

## First-time setup (already done)

```bash
brew install python3
/usr/local/bin/python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:14b
```
