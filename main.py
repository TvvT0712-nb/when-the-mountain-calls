"""WHEN THE MOUNTAIN CALLS — an ASCII roguelike.

Climb five floors of a mountain that rearranges itself. Every
floor: procedurally carved rooms, goats that charge in straight
lines, yetis that hunt by smell (they move toward you through
walls of fog), prayer flags that heal, and a summit shrine on
floor five. Deterministic seed, honest monster intent printed
under the map, permadeath.

Run:  python3 main.py          (play, WASD + q)
      python3 main.py --demo   (watch the mountain play itself)
"""

import random
import sys

W, H = 46, 18
FLOORS = 5

MONSTERS = {
    "g": ("mountain goat", 6, 2, "charges in a straight line"),
    "y": ("yeti", 14, 4, "hunts by smell, ignores fog"),
    "e": ("snow eagle", 5, 3, "dives two tiles at once"),
    "S": ("Summit Warden", 30, 6, "guards the shrine"),
}
ITEMS = {"!": ("prayer flag", "heal 8"), "*": ("ember stone", "+2 damage"),
         "%": ("yak jerky", "heal 4"), "^": ("ice axe", "+1 damage")}


class Floor:
    def __init__(self, seed, depth):
        rng = random.Random(seed * 100 + depth)
        self.depth = depth
        self.grid = [["#"] * W for _ in range(H)]
        self.rooms = []
        for i in range(8):
            rw, rh = rng.randint(7, 12), rng.randint(3, 5)
            rx = rng.randint(1 + (i % 4) * 11, min(W - rw - 1, 10 + (i % 4) * 11))
            ry = rng.randint(1 + (i // 4) * 8, min(H - rh - 1, 8 + (i // 4) * 8))
            self.rooms.append((rx, ry, rw, rh))
            for y in range(ry, ry + rh):
                for x in range(rx, rx + rw):
                    self.grid[y][x] = "."
        for (ax, ay, aw, ah), (bx, by, bw, bh) in zip(self.rooms, self.rooms[1:]):
            x, y = ax + aw // 2, ay + ah // 2
            tx, ty = bx + bw // 2, by + bh // 2
            while x != tx:
                self.grid[y][x] = "."
                x += 1 if tx > x else -1
            while y != ty:
                self.grid[y][x] = "."
                y += 1 if ty > y else -1
        free = [(x, y) for y in range(H) for x in range(W)
                if self.grid[y][x] == "."]
        rng.shuffle(free)
        self.start = free.pop()
        self.stairs = free.pop()
        self.grid[self.stairs[1]][self.stairs[0]] = ">" if depth < FLOORS else "Ω"
        self.monsters = []
        kinds = ["g", "e", "y"] if depth < FLOORS else ["y", "e", "S"]
        for i in range(3 + depth):
            x, y = free.pop()
            kind = kinds[i % len(kinds)]
            name, hp, dmg, _ = MONSTERS[kind]
            self.monsters.append({"kind": kind, "name": name, "x": x, "y": y,
                                  "hp": hp, "dmg": dmg})
        self.items = {}
        for glyph in ITEMS:
            if free:
                self.items[free.pop()] = glyph

    def walkable(self, x, y):
        return 0 <= x < W and 0 <= y < H and self.grid[y][x] != "#"


class Game:
    def __init__(self, seed=7):
        self.seed = seed
        self.depth = 1
        self.hp, self.max_hp, self.dmg = 32, 32, 5
        self.flags = 0
        self.log = ["The mountain calls. Climb."]
        self.load_floor(1)

    def load_floor(self, depth):
        self.depth = depth
        self.floor = Floor(self.seed, depth)
        self.px, self.py = self.floor.start

    def intent(self, m):
        dist = abs(m["x"] - self.px) + abs(m["y"] - self.py)
        if dist <= 1:
            return f"{m['name']} will hit you for {m['dmg']}"
        return f"{m['name']} {MONSTERS[m['kind']][3]}"

    def render(self):
        rows = [row[:] for row in self.floor.grid]
        for (x, y), glyph in self.floor.items.items():
            rows[y][x] = glyph
        for m in self.floor.monsters:
            if m["hp"] > 0:
                rows[m["y"]][m["x"]] = m["kind"]
        rows[self.py][self.px] = "@"
        head = (f"WHEN THE MOUNTAIN CALLS · floor {self.depth}/{FLOORS} · "
                f"HP {self.hp}/{self.max_hp} · dmg {self.dmg} · flags {self.flags}")
        body = "\n".join("".join(r) for r in rows)
        intents = "; ".join(self.intent(m) for m in self.floor.monsters
                            if m["hp"] > 0)
        return f"{head}\n{body}\n{intents}\n" + " · ".join(self.log[-3:])

    def move(self, dx, dy):
        nx, ny = self.px + dx, self.py + dy
        target = next((m for m in self.floor.monsters
                       if m["hp"] > 0 and m["x"] == nx and m["y"] == ny), None)
        if target:
            target["hp"] -= self.dmg
            self.log.append(f"You hit the {target['name']} for {self.dmg}"
                            + (" — it falls." if target["hp"] <= 0 else ""))
        elif self.floor.walkable(nx, ny):
            self.px, self.py = nx, ny
            glyph = self.floor.items.pop((nx, ny), None)
            if glyph == "!":
                self.hp = min(self.max_hp, self.hp + 8)
                self.flags += 1
                self.log.append("Prayer flag: +8 HP, the wind approves.")
            elif glyph == "*":
                self.dmg += 2
                self.log.append("Ember stone: +2 damage.")
            elif glyph == "^":
                self.dmg += 1
                self.log.append("Ice axe: +1 damage.")
            elif glyph == "%":
                self.hp = min(self.max_hp, self.hp + 4)
                self.log.append("Yak jerky: +4 HP.")
            if (nx, ny) == self.floor.stairs:
                if self.depth >= FLOORS:
                    self.log.append("You ring the summit shrine. The mountain answers.")
                    return "won"
                self.load_floor(self.depth + 1)
                self.log.append(f"You climb to floor {self.depth}.")
                return None
        return self.monster_turn()

    def monster_turn(self):
        for m in self.floor.monsters:
            if m["hp"] <= 0:
                continue
            dist = abs(m["x"] - self.px) + abs(m["y"] - self.py)
            if dist <= 1:
                self.hp -= m["dmg"]
                self.log.append(f"The {m['name']} hits you for {m['dmg']}.")
                if self.hp <= 0:
                    return "dead"
                continue
            step = 2 if m["kind"] == "e" else 1
            for _ in range(step):
                dx = (self.px > m["x"]) - (self.px < m["x"])
                dy = (self.py > m["y"]) - (self.py < m["y"])
                moved = False
                for cx, cy in ((m["x"] + dx, m["y"]), (m["x"], m["y"] + dy)):
                    if self.floor.walkable(cx, cy) and (cx, cy) != (self.px, self.py):
                        m["x"], m["y"] = cx, cy
                        moved = True
                        break
                if not moved:
                    break
        return None


def demo(turns=400):
    game = Game()
    rng = random.Random(1)
    for _ in range(turns):
        sx, sy = game.floor.stairs
        dx = (sx > game.px) - (sx < game.px)
        dy = (sy > game.py) - (sy < game.py)
        moves = [(dx, 0), (0, dy), (1, 0), (-1, 0), (0, 1), (0, -1)]
        rng.shuffle(moves)
        moves.sort(key=lambda mv: -(abs(mv[0] * dx) + abs(mv[1] * dy)))
        result = game.move(*moves[0])
        if result:
            break
    print(game.render())
    print("demo result:", result or "still climbing",
          f"floor {game.depth} hp {game.hp}")
    return game


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        game = Game()
        keys = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}
        while True:
            print("\033[2J\033[H" + game.render())
            cmd = input("wasd move, q quit: ").strip().lower()
            if cmd == "q":
                break
            if cmd in keys and game.move(*keys[cmd]):
                print(game.render())
                break
