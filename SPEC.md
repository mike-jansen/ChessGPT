# Chess GPT: project spec

Status: in progress. Milestone 1 (data) is done; milestone 2 (pretraining) is next.

## Goal

Train a small GPT-style model from scratch to play chess, then fine-tune it and measure what changed.

The main purpose is to learn how pretraining and fine-tuning work by doing both end to end. Playing strength is how we measure progress, not the point of the project. Stockfish will always be better.

## Approach

The model is never told the rules of chess. It sees move sequences from real games and learns to predict what comes next. To play, we give it the game so far and take its predicted next move.

1. **Pretrain** a ~1M parameter transformer on a broad set of human games.
2. **Evaluate** it to get a baseline.
3. **Fine-tune** it on a narrower dataset at a lower learning rate.
4. **Evaluate again** the same way and compare.

## Scope

**In scope for v1**
- ~1M parameters, trained locally on the Mac (M4, 16 GB)
- Public Lichess games as training data
- One pretraining run and one fine-tuning run that we can compare fairly
- A simple way to play against the model in the terminal

**Out of scope for v1**
- Cloud training or larger models
- Look-ahead search on top of the model
- Fine-tuning an existing general-purpose LLM
- A web or graphical interface
- Move explanations in plain English

## Measuring success

Every model gets the same evaluation, on games it did not train on:

| Metric | What it tells us |
|---|---|
| Legal move rate | Whether it is tracking the board. Measured on its first attempt, with no filtering. |
| Win rate vs. a random mover | Whether it has learned anything beyond legality |
| Win rate vs. Stockfish at its lowest level | Rough playing strength |
| Move match rate | How often it picks the move the human played |

When playing full games, illegal moves are caught and resampled so the game can continue. We count how often this happens.

v1 is done when:
- The whole pipeline runs from raw data to a playable model
- The pretrained model clearly beats a random mover
- We can say, with numbers, what fine-tuning improved and what it made worse

A 1M model will play badly, and that is expected. Its job is to prove the pipeline works before we scale up.

## Milestones

1. **Data (done):** download, filter and tokenize games, with a held-out test set
2. **Pretraining:** confirm the model can memorize a tiny sample (a bug check), then do the full run
3. **Evaluation:** build the evaluation and record the baseline
4. **Fine-tuning:** train on the narrower dataset and compare. This also needs a second test set of strong-player games (2000+) from a different month, so we can measure what improved as well as what got worse.
5. **Play:** play against it in the terminal

## Decided

| Decision | Choice |
|---|---|
| Move format | One token per character, 32 tokens in total. Games look like `1.e4 e5 2.Nf3`. |
| Framework | PyTorch |
| Pretraining data | The first 500 MB of Lichess's November 2026 file: about 755,000 games after filtering, or 296 million tokens |
| Filters | Both players rated 1200+, no bullet, no bots, at least 10 full moves, no abandoned games, no duplicates |
| Split | 98% training, 1% validation, 1% test, by whole games |

## Still open

| Decision | Options | Leading option |
|---|---|---|
| Fine-tuning target | Strong players, Stockfish's best moves, one player's style, my own games | Strong players: simplest to source and easy to measure |

## Later, if v1 works

- Scale to 5-10M parameters locally, then ~50M on a rented GPU
- Try other fine-tuning targets from the same pretrained model
- Pair it with an LLM that explains the moves
