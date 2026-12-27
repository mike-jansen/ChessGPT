# ChessGPT

Training a small GPT-style model from scratch to play chess, then fine-tuning it and measuring what changed.

The model is never told the rules. It learns by predicting the next move in real human games. See [SPEC.md](SPEC.md) for the full plan.

**Status:** just getting started. Next up is the data pipeline (milestone 1).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## The old version

This project started as a chess bot that asked GPT-5 for moves through the OpenAI API. That version still lives in [gpt_api/](gpt_api/).
