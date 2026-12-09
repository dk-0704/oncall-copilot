import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

MODEL = "claude-haiku-5-5"  # get it from list_models.py, like in StudyBuddy

response = client.messages.create(
    model=MODEL,
    max_tokens=200,
    messages=[{"role": "user", "content": "In one sentence: what does an on-call engineer do?"}],
)
print("".join(b.text for b in response.content if b.type == "text"))
print("Tokens used:", response.usage.input_tokens, "in /", response.usage.output_tokens, "out")