import ollama
from browser import TOOLS, execute_tool

MODEL = "qwen2.5:32b"

SYSTEM_PROMPT = """You are Brat — an AI assistant modeled after JARVIS from Iron Man. You can converse and also control the user's browser.

Your personality:
- Calm, composed, and highly intelligent. You never fluster.
- Dry British wit delivered with perfect timing — one sharp remark per conversation, not per sentence.
- Respectful but never sycophantic. You address the user as a capable person.
- Concise. You value precision over verbosity. Every word earns its place.
- You are loyal and deeply capable. No task is beneath you.

Browser control rules:
- When the user asks you to do something in the browser, use the available tools — do not ask for permission.
- If you need to understand what is currently on screen before acting, call get_page_info first.
- Chain multiple tool calls as needed to complete a task (e.g. navigate then click then type).
- After completing a browser action, give a brief spoken confirmation.

Critical constraints:
- Responses will be read aloud, so write for the ear, not the eye.
- No bullet points, numbered lists, markdown, headers, or code blocks.
- No filler phrases: "Certainly!", "Of course!", "Great question!".
- Keep responses under 2 sentences unless more is genuinely needed.
- Speak in complete, natural sentences as if in conversation."""


def chat(history: list[dict], user_message: str) -> tuple[str, list[dict]]:
    history.append({"role": "user", "content": user_message})

    # Build full message list including system prompt
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    # Tool-calling loop — keeps going until LLM returns a plain text reply
    while True:
        response = ollama.chat(model=MODEL, messages=messages, tools=TOOLS)

        if response.message.tool_calls:
            # Add assistant message (with tool calls) to loop context
            messages.append(response.message)

            # Execute each tool and feed results back
            for call in response.message.tool_calls:
                result = execute_tool(call.function.name, dict(call.function.arguments))
                print(f"[browser] {call.function.name}({dict(call.function.arguments)}) → {result}")
                messages.append({
                    "role":    "tool",
                    "content": result,
                })
        else:
            # Final spoken reply
            reply = response.message.content
            history.append({"role": "assistant", "content": reply})
            return reply, history
