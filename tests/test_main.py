import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import FLOORS, MONSTERS, Floor, Game, demo


def test_five_floors_generate():
    for depth in range(1, FLOORS + 1):
        floor = Floor(7, depth)
        assert floor.walkable(*floor.start)
        assert floor.walkable(*floor.stairs)
        assert len(floor.monsters) == 3 + depth


def test_summit_has_warden_and_shrine():
    floor = Floor(7, FLOORS)
    assert any(m["kind"] == "S" for m in floor.monsters)
    assert floor.grid[floor.stairs[1]][floor.stairs[0]] == "Ω"


def test_deterministic_seed():
    a, b = Floor(7, 2), Floor(7, 2)
    assert a.grid == b.grid and a.start == b.start


def test_render_shows_player_and_intent():
    game = Game()
    text = game.render()
    assert "@" in text and "floor 1/5" in text
    assert "goat" in text or "yeti" in text or "eagle" in text


def test_combat_and_items():
    game = Game()
    m = game.floor.monsters[0]
    game.px, game.py = m["x"] - 1, m["y"]
    hp_before = m["hp"]
    game.move(1, 0)
    assert m["hp"] == hp_before - game.dmg


def test_demo_runs_without_crashing():
    game = demo(turns=200)
    assert game.depth >= 1
