import pytest

from chessgpt.tokenizer import CHARS, VOCAB_SIZE, decode, encode

# Between them these use captures, castling both ways, check, mate and promotion.
GAMES = [
    "1.e4 c5 2.Nf3 e6 3.d4 cxd4 4.Nxd4 Nc6 5.Be3 a6 6.Nc3 Be7 7.f3 d6 8.Qd2 h5 9.O-O-O Qc7",
    "1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.O-O Nf6",
    "60.Kd3 f2 61.Kd2 f1=Q 62.Kc2 Rd8 63.Kc3 Qc1+ 64.Kb3 Rb8+ 65.Ka2 Qb2#",
]


@pytest.mark.parametrize("game", GAMES)
def test_round_trip(game):
    assert decode(encode(game)) == game


def test_known_example():
    assert encode("1.e4") == [9, 2, 22, 12]


def test_every_character_has_its_own_token():
    assert len(set(CHARS)) == VOCAB_SIZE
    assert encode(CHARS) == list(range(VOCAB_SIZE))


def test_unknown_character_is_an_error():
    with pytest.raises(KeyError):
        encode("1.e4 {note}")
