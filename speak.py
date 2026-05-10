import subprocess


# Daniel = British English male, closest free voice to Jarvis on macOS
# Other options: "Alex" (American), "Tom" (American, deeper)
# List all installed voices: say -v ?
VOICE = "Daniel"
RATE = 175  # words per minute (default ~175; lower = more deliberate)


def speak(text: str) -> None:
    subprocess.run(["say", "-v", VOICE, "-r", str(RATE), text], check=True)
