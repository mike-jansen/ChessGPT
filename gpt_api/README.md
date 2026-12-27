# GPT-5 chess bot (the original ChessGPT)

Play as White against GPT-5 in a small Pygame window. The board is sent to GPT-5 as FEN, and it can call a tool to look up the legal moves.

From the project root, with the virtual environment active:

```bash
pip install -r gpt_api/requirements.txt
export OPENAI_API_KEY=...
python gpt_api/gui.py
```

Each GPT-5 move uses one or more paid API calls.
