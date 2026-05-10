# Brat — Startup Commands

## Every time you want to run Brat

**Terminal 1 — Start Ollama:**
```bash
ollama serve
```

**Terminal 2 — Start Brat:**
```bash
cd /Users/bharatsingh/Desktop/AI_Agent/brat
source venv/bin/activate
python main.py
```

Press `Ctrl+C` to shut down Brat.

---

## First-time setup only (already done)

```bash
brew install python3
/usr/local/bin/python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
ollama pull llama3.2
```
