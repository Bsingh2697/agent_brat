import os
import sys
from listen import record_until_silence
from transcribe import transcribe
from agent import chat
from speak import speak


def run():
    print("=" * 52)
    print("  B R A T  —  AI Assistant")
    print("  Voice: Jarvis  |  Brain: Llama 3.2 (Ollama)")
    print("=" * 52)
    print("Press Ctrl+C to exit.\n")

    history = []

    greeting = (
        "Systems online. Good to see you. "
        "I'm Brat — at your service. How may I assist you?"
    )
    print(f"Brat: {greeting}\n")
    speak(greeting)

    while True:
        try:
            audio_path = record_until_silence()
            if not audio_path:
                continue

            user_text = transcribe(audio_path)
            os.unlink(audio_path)

            if not user_text:
                continue

            # Ignore very short noise artefacts
            if len(user_text.split()) < 2:
                continue

            print(f"You:  {user_text}")

            reply, history = chat(history, user_text)
            print(f"Brat: {reply}\n")

            speak(reply)

        except KeyboardInterrupt:
            farewell = "Shutting down. Goodbye."
            print(f"\nBrat: {farewell}")
            speak(farewell)
            sys.exit(0)
        except Exception as e:
            print(f"[Error] {e}")
            continue


if __name__ == "__main__":
    run()
