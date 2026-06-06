# Brat — Web Mode

Opens at `http://localhost:8000` in your browser.

## Every time

```bash
cd /Users/bharatsingh/Desktop/AI_Agent/brat
source venv/bin/activate
python -m uvicorn server:app --reload
```

> Ollama runs automatically in the background — no need to start it manually.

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
