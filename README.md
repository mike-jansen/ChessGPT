# ChessGPT

Training a small GPT-style model from scratch to play chess, then fine-tuning it and measuring what changed.

The model is never told the rules. It learns by predicting the next move in real human games. See [SPEC.md](SPEC.md) for the full plan.

**Status:** the data pipeline is done (milestone 1). Next up is pretraining (milestone 2).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Prepare the data

Downloads the first 500 MB of a Lichess month, then filters, cleans, tokenizes and splits the games into `data/`:

```bash
python prepare_data.py
```

## The old version

This project started as a chess bot that asked GPT-5 for moves through the OpenAI API. That version still lives in [gpt_api/](gpt_api/).
