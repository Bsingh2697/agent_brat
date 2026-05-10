# Brat — Web Mode

Opens at `http://localhost:8000` in your browser.

## Every time

**Terminal 1 — Start Ollama:**
```bash
ollama serve
```

**Terminal 2 — Start the web server:**
```bash
cd /Users/bharatsingh/Desktop/AI_Agent/brat
source venv/bin/activate
python -m uvicorn server:app --reload
```

Then open `http://localhost:8000` in your browser.

Press `Ctrl+C` to shut down the server.

---

## First-time setup (already done)

```bash
brew install python3
/usr/local/bin/python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:14b
```
