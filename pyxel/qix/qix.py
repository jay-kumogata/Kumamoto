# 
# Qixゲーム
#
# Dec 25, 2026 ver.1 (Geminiで自動生成)
# Dec 29, 2026 ver.2 (オリジナルに色を近づけた)
# Dec 31, 2026 ver.3 (UIを変更)
#
# -*- coding: utf-8 -*-
import pyxel
import random
from collections import deque

W, H = 160, 120
# 状態定数: 0=未占領(黒), 1=占領済(青), 2=軌跡(赤)
EMPTY = 0
CLAIMED = 1
TRAIL = 2

# サウンドスロット番号定数
SND_DRAW = 0
SND_CLAIM = 1
SND_MISS = 2
SND_CLEAR = 3


def init_sounds():
    """PyxelのMML機能で効果音とBGMを定義"""
    # 効果音0: 線を引いている音（短く高い電子音）
    pyxel.sounds[SND_DRAW].set("c3g3", "p", "4", "n", 4)
    # 効果音1: 陣地確定（上昇アルペジオ）
    pyxel.sounds[SND_CLAIM].set("c3e3g3c4", "t", "6", "n", 7)
    # 効果音2: ミス・被弾（ノイズの下降音）
    pyxel.sounds[SND_MISS].set("g2d2g1c1", "n", "7531", "s", 14)
    # 効果音3: ステージクリアファンファーレ
    pyxel.sounds[SND_CLEAR].set("c3e3g3c4r g3c4", "t", "7", "n", 10)

    # BGM用トラック（緊張感のあるミニマルなループ）
    pyxel.sounds[4].set(
        "c2c2g1g1 a1a1e1e1 f1f1c2c2 g1g1b1b1",
        "t",
        "4",
        "n",
        16,
    )
    pyxel.sounds[5].set(
        "e3g3c4g3 e3a3c4a3 f3a3c4a3 d3g3b3g3",
        "p",
        "3",
        "n",
        16,
    )
    pyxel.musics[0].set([4], [5], [], [])


class Spark:
    """占領済みエリアの外周（境界線）に沿って巡回する敵"""
    def __init__(self, x, y, direction=1):
        self.x = x
        self.y = y
        self.prev_x = x
        self.prev_y = y
        self.dir = direction

    def is_edge(self, grid, x, y):
        """(x, y) が占領済みであり、かつ8近傍に未占領(EMPTY)があるか判定"""
        if not (0 <= x < W and 0 <= y < H):
            return False
        if grid[y][x] != CLAIMED:
            return False
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and grid[ny][nx] == EMPTY:
                    return True
        return False

    def update(self, grid):
        candidates = []
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nx, ny = self.x + dx, self.y + dy
            if self.is_edge(grid, nx, ny):
                candidates.append((nx, ny))

        if not candidates:
            for y in range(H):
                for x in range(W):
                    if self.is_edge(grid, x, y):
                        self.x, self.y = x, y
                        self.prev_x, self.prev_y = x, y
                        return
            return

        non_back = [p for p in candidates if p != (self.prev_x, self.prev_y)]
        if non_back:
            vx, vy = self.x - self.prev_x, self.y - self.prev_y
            straight = (self.x + vx, self.y + vy)
            if straight in non_back:
                nxt = straight
            else:
                nxt = non_back[0] if self.dir > 0 else non_back[-1]
        else:
            nxt = candidates[0]

        self.prev_x, self.prev_y = self.x, self.y
        self.x, self.y = nxt

class LineQix:
    """2つの端点が独立して動き、残像を引く線状の敵"""
    def __init__(self, speed=1.5):
        self.x1 = W // 2 - 10
        self.y1 = H // 2 - 5
        self.x2 = W // 2 + 10
        self.y2 = H // 2 + 5
        self.vx1 = random.choice([-1, 1]) * speed
        self.vy1 = random.choice([-1, 1]) * (speed * 0.8)
        self.vx2 = random.choice([-1, 1]) * (speed * 0.9)
        self.vy2 = random.choice([-1, 1]) * speed
        self.history = deque(maxlen=8)

    def update(self, grid):
        if pyxel.frame_count % 15 == 0:
            self.vx1 += random.uniform(-0.3, 0.3)
            self.vy1 += random.uniform(-0.3, 0.3)
            self.vx2 += random.uniform(-0.3, 0.3)
            self.vy2 += random.uniform(-0.3, 0.3)
            for attr in ("vx1", "vy1", "vx2", "vy2"):
                val = getattr(self, attr)
                setattr(self, attr, max(-2.2, min(2.2, val)))

        self.x1, self.y1, self.vx1, self.vy1 = self._move_point(grid, self.x1, self.y1, self.vx1, self.vy1)
        self.x2, self.y2, self.vx2, self.vy2 = self._move_point(grid, self.x2, self.y2, self.vx2, self.vy2)

        dx, dy = self.x2 - self.x1, self.y2 - self.y1
        dist = (dx * dx + dy * dy) ** 0.5
        if dist > 35:
            self.vx2 -= dx * 0.02
            self.vy2 -= dy * 0.02
            self.vx1 += dx * 0.02
            self.vy1 += dy * 0.02

        self.history.append((int(self.x1), int(self.y1), int(self.x2), int(self.y2)))

    def _move_point(self, grid, x, y, vx, vy):
        nx, ny = x + vx, y + vy
        if not (1 <= int(nx) < W - 1) or grid[int(y)][int(nx)] == CLAIMED:
            vx *= -1
        else:
            x = nx
        if not (1 <= int(ny) < H - 1) or grid[int(ny)][int(x)] == CLAIMED:
            vy *= -1
        else:
            y = ny
        return x, y, vx, vy

    def hits_trail(self, grid):
        steps = max(abs(int(self.x2) - int(self.x1)), abs(int(self.y2) - int(self.y1)), 1)
        for i in range(steps + 1):
            t = i / steps
            px = int(self.x1 + (self.x2 - self.x1) * t)
            py = int(self.y1 + (self.y2 - self.y1) * t)
            if 0 <= px < W and 0 <= py < H and grid[py][px] == TRAIL:
                return True
        return False

    def draw(self):
        colors = [2, 8, 9, 10, 7]
        for idx, (x1, y1, x2, y2) in enumerate(self.history):
            col = colors[min(idx // 2, len(colors) - 1)]
            pyxel.line(x1, y1, x2, y2, col)

class QixGame:
    def __init__(self):
        pyxel.init(W, H, title="Pyxel QIX with Sound")
        init_sounds()
        self.new_game()
        pyxel.run(self.update, self.draw)

    def new_game(self):
        self.score = 0
        self.lives = 3
        self.stage = 1
        self.game_over = False
        self.init_stage()

    def init_stage(self):
        self.grid = [[EMPTY for _ in range(W)] for _ in range(H)]
        self.top_margin = 10
        for y in range(self.top_margin + 1):
            for x in range(W):
                self.grid[y][x] = CLAIMED
        for x in range(W):
            self.grid[H - 1][x] = CLAIMED
        for y in range(self.top_margin, H):
            self.grid[y][0] = CLAIMED
            self.grid[y][W - 1] = CLAIMED

        self.start_x, self.start_y = W // 2, self.top_margin
        self.px, self.py = self.start_x, self.start_y
        self.drawing = False
        self.stage_clear = False
        self.percent = 0.0
        self.invincible_timer = 60

        self.qix = LineQix(speed=1.2 + self.stage * 0.2)
        self.sparks = [
            Spark(10, H - 1, direction=1),
            Spark(W - 11, H - 1, direction=-1),
        ]
        if self.stage >= 2:
            self.sparks.append(Spark(W // 2, H - 1, direction=1))

        # BGMループ再生開始
        pyxel.playm(0, loop=True)

    def lose_life(self):
        pyxel.play(3, SND_MISS)  # ミス効果音
        self.lives -= 1
        for y in range(H):
            for x in range(W):
                if self.grid[y][x] == TRAIL:
                    self.grid[y][x] = EMPTY
        self.drawing = False

        if self.lives <= 0:
            self.game_over = True
            pyxel.stop(0)  # ゲームオーバー時はBGM停止
            pyxel.stop(1)
        else:
            self.px, self.py = self.start_x, self.start_y
            self.invincible_timer = 90

    def update(self):
        if self.game_over:
            if pyxel.btnp(pyxel.KEY_R):
                self.new_game()
            return

        if self.stage_clear:
            if pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_RETURN):
                self.stage += 1
                self.init_stage()
            return

        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        # 1. QIXの更新と軌跡への衝突判定
        self.qix.update(self.grid)
        if self.drawing and self.qix.hits_trail(self.grid):
            self.lose_life()
            return

        # 2. スパークの更新とプレイヤーへの衝突判定
        for sp in self.sparks:
            sp.update(self.grid)
            if self.invincible_timer == 0 and abs(sp.x - self.px) <= 1 and abs(sp.y - self.py) <= 1:
                self.lose_life()
                return

        # 3. プレイヤーの移動
        dx, dy = 0, 0
        if pyxel.btn(pyxel.KEY_LEFT):
            dx = -1
        elif pyxel.btn(pyxel.KEY_RIGHT):
            dx = 1
        elif pyxel.btn(pyxel.KEY_UP):
            dy = -1
        elif pyxel.btn(pyxel.KEY_DOWN):
            dy = 1

        if dx != 0 or dy != 0:
            tx, ty = self.px + dx, self.py + dy
            if 0 <= tx < W and self.top_margin <= ty < H:
                cell = self.grid[ty][tx]
                if cell == CLAIMED:
                    if self.drawing or self._is_walkable_border(tx, ty):
                        self.px, self.py = tx, ty
                        if self.drawing:
                            self.fill_area()
                            self.drawing = False
                elif cell == EMPTY:
                    if not self.drawing:
                        self.start_x, self.start_y = self.px, self.py
                    self.px, self.py = tx, ty
                    self.grid[ty][tx] = TRAIL
                    self.drawing = True
                    # 線を引いている間、数フレームごとに効果音を鳴らす
                    if pyxel.frame_count % 4 == 0:
                        pyxel.play(3, SND_DRAW)
                elif cell == TRAIL:
                    self.lose_life()

    def _is_walkable_border(self, x, y):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and self.top_margin <= ny < H:
                    if self.grid[ny][nx] == EMPTY:
                        return True
        return False

    def fill_area(self):
        newly_claimed = 0
        for y in range(self.top_margin, H):
            for x in range(W):
                if self.grid[y][x] == TRAIL:
                    self.grid[y][x] = CLAIMED
                    newly_claimed += 1

        visited = [[False for _ in range(W)] for _ in range(H)]
        queue = deque()
        for qx, qy in ((int(self.qix.x1), int(self.qix.y1)), (int(self.qix.x2), int(self.qix.y2))):
            if 0 <= qx < W and self.top_margin <= qy < H and self.grid[qy][qx] == EMPTY:
                visited[qy][qx] = True
                queue.append((qx, qy))

        while queue:
            cx, cy = queue.popleft()
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = cx + ddx, cy + ddy
                if 0 <= nx < W and self.top_margin <= ny < H:
                    if not visited[ny][nx] and self.grid[ny][nx] == EMPTY:
                        visited[ny][nx] = True
                        queue.append((nx, ny))

        total_playable = W * (H - self.top_margin)
        claimed_count = 0
        for y in range(self.top_margin, H):
            for x in range(W):
                if self.grid[y][x] == EMPTY and not visited[y][x]:
                    self.grid[y][x] = CLAIMED
                    newly_claimed += 1
                if self.grid[y][x] == CLAIMED:
                    claimed_count += 1

        self.score += newly_claimed * 10
        self.percent = (claimed_count / total_playable) * 100

        if self.percent >= 75.0:
            bonus = int((self.percent - 75.0) * 100)
            self.score += bonus
            self.stage_clear = True
            pyxel.stop(0)
            pyxel.stop(1)
            pyxel.play(2, SND_CLEAR)  # ステージクリア効果音
        else:
            pyxel.play(2, SND_CLAIM)  # 陣地確定効果音

    def draw(self):
        pyxel.cls(1)

        # 盤面の描画
        for y in range(self.top_margin, H):
            for x in range(W):
                c = self.grid[y][x]
                if c == CLAIMED:
                    pyxel.pset(x, y, 3)
                elif c == TRAIL:
                    pyxel.pset(x, y, 10)

        # QIXの描画
        self.qix.draw()

        # スパークの描画
        spark_col = 10 if pyxel.frame_count % 4 < 2 else 7
        for sp in self.sparks:
            pyxel.pset(sp.x, sp.y, spark_col)
            pyxel.pset(sp.x - 1, sp.y, 9)
            pyxel.pset(sp.x + 1, sp.y, 9)
            pyxel.pset(sp.x, sp.y - 1, 9)
            pyxel.pset(sp.x, sp.y + 1, 9)

        # プレイヤーの描画
        if self.invincible_timer == 0 or pyxel.frame_count % 4 < 2:
            pyxel.rect(self.px - 1, self.py - 1, 3, 3, 9)
            pyxel.pset(self.px, self.py, 10)

        # 上部UIバー
        pyxel.rect(0, 0, W, self.top_margin, 1)
        pyxel.text(6, 2, f"Score:{self.score:06d}", 7)
        #pyxel.text(58, 2, f"ST:{self.stage}", 10)
        pyxel.text(72, 2, f"{self.percent:.0f}%/75%", 10)
        pyxel.text(128, 2, f"Life:{self.lives}", 7)

        # 状態メッセージ
        if self.game_over:
            pyxel.rect(35, 50, 90, 20, 1)
            pyxel.rectb(35, 50, 90, 20, 10)
            pyxel.text(41, 57, "Game Over [R]:Retry", 10)
        elif self.stage_clear:
            pyxel.rect(28, 50, 104, 20, 1)
            pyxel.rectb(28, 50, 104, 20, 10)
            pyxel.text(38, 57, f"Stage Clear [Space]", 10)

QixGame()
            
# End of qix.py
