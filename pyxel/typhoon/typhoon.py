# 
# Typhoonデモを表示
# 「Bubble Universe」を参考にしました．
# https://x.com/yuruyurau/status/1226846058728177665
#
# Dec 20, 2026 ver.1 (Pyxelで実装)
# Dec 20, 2026 ver.2 (144x144ピクセル，4色で表示)
#
# -*- coding: utf-8 -*-
import pyxel
import math
import random as rnd

W = 144
N = 100
x = y = t = 0.0

# 乱択パレット
pal = [1,rnd.randint(2,6),rnd.randint(7,11),rnd.randint(12,15)]

def update():
    global t
    t += 0.01
    if pyxel.btnp(pyxel.KEY_Q):
        pyxel.quit()

def draw():
    global x, y
    # 画面消去
    pyxel.cls(pal[0])
    
    for i in range(N):
        for j in range(N):
            r = math.tau / N
            u = math.sin(i + y) + math.sin(r * i + x)
            v = math.cos(i + y) + math.cos(r * i + x)
            x = u + t
            y = v
            px = u * N / 4 + W / 2
            py = y * N / 4 + W / 2
            col = pal[(i + j * 3) % 4]
            pyxel.circ(px,py,1,col)

            # 色見本
            pyxel.circ(8,8,4,pal[0])
            pyxel.circ(20,8,4,pal[1])
            pyxel.circ(32,8,4,pal[2])
            pyxel.circ(44,8,4,pal[3])


pyxel.init(W, W, title="Typhoon demo", fps=30)
pyxel.run(update, draw)

# End of typhoon.py
