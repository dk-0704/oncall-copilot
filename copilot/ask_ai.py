# ============================================================
# 🧠 CONCEPTS USED IN THIS FILE
#   - LLM (Large Language Model): the "AI brain" we rent through an API
#   - API call: sending a letter to the AI and getting a reply
#   - System prompt: the AI's job description
#   - User message: the actual question
#   - Tokens: the small pieces of text the AI reads and writes (you pay per token)
#   - Config from environment: keep settings (API key, model) outside the code
#   - The naive approach: "just send some logs" and see where it breaks
# ============================================================

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from anthropic import Anthropic

# 🧠 Concept: config from environment. The key and model live in .env, not in code.
load_dotenv()
MODEL = os.getenv("MODEL")
if not MODEL:
    sys.exit("Add MODEL=<your Haiku model id> to your .env file")

client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment automatically

LOG_FILE = Path("data/logs/checkout.log")
LINES_TO_SEND = 50  # 🧠 Concept: the naive approach. Only the LAST 50 lines.

# 🧠 Concept: system prompt = the AI's job description.
SYSTEM_PROMPT = (
    "You are an on-call assistant helping an engineer during a production incident. "
    "Look at the logs and explain, in simple words: what is broken, "
    "the most likely root cause, and the evidence (quote the log lines). "
    "If the logs don't show the root cause, say so clearly. Do not guess."
)


def main():
    all_lines = LOG_FILE.read_text().splitlines()
    recent = all_lines[-LINES_TO_SEND:]

    print(f"Log file has {len(all_lines):,} lines ({LOG_FILE.stat().st_size / 1024:,.0f} KB)")
    print(f"Sending only the last {len(recent)} lines to the AI...\n")

    # 🧠 Concept: API call. One "letter" to the AI with a job description + a question.
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",  # 🧠 Concept: user message = the question
            "content": "Checkout is failing. What's wrong?\n\n<logs>\n" + "\n".join(recent) + "\n</logs>",
        }],
    )

    # The reply can contain several "blocks"; we keep only the text ones.
    answer = "".join(b.text for b in response.content if b.type == "text")
    print("AI says:\n" + answer)

    # 🧠 Concept: tokens. Every call reports how much text went in and came out.
    print(f"\nTokens: {response.usage.input_tokens} in / {response.usage.output_tokens} out")


if __name__ == "__main__":
    main()