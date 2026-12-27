"""Turns chess moves into numbers and back, one number per character."""

# Every character that can appear in a cleaned game. A character's position in
# this string is its token number, so changing the order breaks saved models.
CHARS = (
    "\n"  # marks the boundary between games
    " .+#=-x"  # spacing, move numbers, check, mate, promotion, castling, capture
    "0123456789"  # ranks and move numbers
    "abcdefgh"  # files
    "NBRQKO"  # pieces, and O for castling
)
VOCAB_SIZE = len(CHARS)

CHAR_TO_TOKEN = {char: token for token, char in enumerate(CHARS)}


def encode(text):
    """'1.e4' -> [9, 2, 22, 12]"""
    return [CHAR_TO_TOKEN[char] for char in text]


def decode(tokens):
    """[9, 2, 22, 12] -> '1.e4'"""
    return "".join(CHARS[token] for token in tokens)
