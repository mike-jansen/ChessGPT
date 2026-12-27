"""Milestone 1: turn raw Lichess games into training data.

Downloads the start of a Lichess file (once), decides which games to keep,
cleans up their moves, and saves them as tokens in data/train.bin,
data/val.bin and data/test.bin.

    python prepare_data.py
"""

import io
import os
import random
import re
import shutil
import urllib.request
from collections import Counter

import numpy as np
import zstandard

from chessgpt.tokenizer import encode

URL = "https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst"
DOWNLOAD_BYTES = 500_000_000  # the whole file is 31 GB; we only need the start
RAW_FILE = "data/raw/2026-11_first_500MB.pgn.zst"

MIN_RATING = 1200  # both players must be at least this
MIN_SECONDS = 180  # expected thinking time per player; anything faster is bullet
MIN_MOVES = 10  # full moves (White and Black each moving is one)
BAD_ENDINGS = {"Abandoned", "Unterminated", "Rules infraction"}

HELD_OUT = 0.01  # share of games for validation, and the same again for test
SEED = 0  # fixed, so the same games give the same split every time


def download():
    """Fetch the first part of the Lichess file, unless we already have it."""
    if os.path.exists(RAW_FILE):
        return
    print(f"Downloading {DOWNLOAD_BYTES / 1e6:.0f} MB from {URL}")
    os.makedirs(os.path.dirname(RAW_FILE), exist_ok=True)
    partial = RAW_FILE + ".part"  # renamed once complete, so we never use half a file
    request = urllib.request.Request(URL, headers={"Range": f"bytes=0-{DOWNLOAD_BYTES - 1}"})
    with urllib.request.urlopen(request, timeout=60) as response, open(partial, "wb") as f:
        if response.status != 206:  # 206 means the server agreed to send only a part
            raise RuntimeError("server ignored the size limit, stopping")
        shutil.copyfileobj(response, f, 1024 * 1024)
    if os.path.getsize(partial) != DOWNLOAD_BYTES:
        raise RuntimeError("download was cut short, run this again")
    os.rename(partial, RAW_FILE)


def read_games(path):
    """Yield (headers, moves) for each game, unpacking the file as we go."""
    headers = {}
    with open(path, "rb") as f:
        unpacked = zstandard.ZstdDecompressor().stream_reader(f)
        for line in io.TextIOWrapper(unpacked, encoding="utf-8", errors="replace"):
            if line.startswith("["):
                key, value = line[1:].split(" ", 1)
                headers[key] = value.strip()[1:-2]  # '"1523"]' -> '1523'
            elif line.strip() and line.endswith("\n"):  # no newline: game was cut off
                yield headers, line.strip()
                headers = {}


def seconds_per_player(time_control):
    """'300+3' -> 420: the starting clock plus the increment over 40 moves."""
    if time_control == "-":  # no clock (correspondence)
        return float("inf")
    start, increment = time_control.split("+")
    return int(start) + 40 * int(increment)


def reason_to_drop(headers, moves):
    """Return why a game should be dropped, or None to keep it."""
    if min(int(headers["WhiteElo"]), int(headers["BlackElo"])) < MIN_RATING:
        return "rating too low"
    if seconds_per_player(headers["TimeControl"]) < MIN_SECONDS:
        return "bullet"
    if "BOT" in (headers.get("WhiteTitle"), headers.get("BlackTitle")):
        return "bot"
    if headers["Termination"] in BAD_ENDINGS:
        return "abandoned"
    move_numbers = re.findall(r"(\d+)\. ", moves)
    if not move_numbers or int(move_numbers[-1]) < MIN_MOVES:
        return "too short"
    return None


def clean_moves(moves):
    """'1. e4 { [%clk 0:10:00] } 1... g6?! { ... } 2. g3 0-1' -> '1.e4 g6 2.g3'"""
    moves = re.sub(r"\{[^}]*\}", "", moves)  # notes in braces: clocks, evaluations
    moves = re.sub(r"\d+\.\.\.", "", moves)  # Black's move numbers: '1...'
    moves = re.sub(r"[?!]", "", moves)  # move ratings: 'e4?!' -> 'e4'
    moves = re.sub(r"(\d+)\. ", r"\1.", moves)  # '1. e4' -> '1.e4'
    words = moves.split()
    return " ".join(words[:-1])  # the last word is the result, e.g. '0-1'


def split_games(games):
    """Shuffle whole games and divide them into train, val and test."""
    games = list(games)
    random.Random(SEED).shuffle(games)
    n = int(len(games) * HELD_OUT)
    return {"train": games[2 * n :], "val": games[n : 2 * n], "test": games[:n]}


def save_games(games, path):
    """Write games as one long run of tokens, with a newline around each game."""
    n_tokens = 0
    with open(path, "wb") as f:
        for text in ["\n"] + [game + "\n" for game in games]:
            tokens = np.array(encode(text), dtype=np.uint8)
            tokens.tofile(f)
            n_tokens += len(tokens)
    return n_tokens


def main():
    download()

    counts = Counter()
    games = {}  # cleaned games; a dict drops duplicates but keeps the order
    for headers, moves in read_games(RAW_FILE):
        reason = reason_to_drop(headers, moves)
        if reason is None:
            game = clean_moves(moves)
            if game in games:
                reason = "duplicate"
            else:
                games[game] = True
        counts[reason or "kept"] += 1

    total = sum(counts.values())
    print(f"{total:,} games read")
    for reason, n in counts.most_common():
        print(f"  {reason:<15} {n:>7,}  {n / total:6.1%}")

    print("\nSaved:")
    for name, split in split_games(games).items():
        n_tokens = save_games(split, f"data/{name}.bin")
        print(f"  data/{name}.bin  {len(split):>7,} games  {n_tokens:>11,} tokens")


if __name__ == "__main__":
    main()
