from prepare_data import split_games

GAMES = [f"game {i}" for i in range(1000)]


def test_split_uses_every_game_exactly_once():
    split = split_games(GAMES)
    assert sorted(split["train"] + split["val"] + split["test"]) == sorted(GAMES)
    assert [len(split[name]) for name in ("train", "val", "test")] == [980, 10, 10]


def test_split_is_the_same_every_time():
    assert split_games(GAMES) == split_games(GAMES)
