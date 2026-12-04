# 휠판 크리스마스 버전: 크림색 칸 → 초록, 테두리 전구 → 빨강·초록·금·파랑 번갈아
from PIL import Image
import math, sys
SRC, OUT = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert('RGBA'); px = im.load(); W = im.width; c = W / 2 - 0.5
def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
G_IN, G_OUT = (70, 170, 95), (10, 82, 40)
BULB = [(255, 70, 70), (90, 235, 120), None, (110, 180, 255)]
# 전구 중심 찾기 (r≈262, 15° 간격 근처에서 가장 밝은 점)
centers = []
for k in range(24):
    best = None
    for a10 in range(int((15 * k - 7) * 10), int((15 * k + 7) * 10)):
        for rr in range(256, 268, 2):
            a = math.radians(a10 / 10)
            X, Y = int(c + rr * math.sin(a)), int(c - rr * math.cos(a))
            v = sum(px[X, Y][:3])
            if best is None or v > best[0]: best = (v, X, Y)
    centers.append((best[1], best[2], k))
def bulb_at(x, y):
    for X, Y, k in centers:
        if (x - X) ** 2 + (y - Y) ** 2 <= 132: return k
    return None
for y in range(W):
    for x in range(W):
        R, G, B, A = px[x, y]
        if A == 0: continue
        dx, dy = x - c, y - c; r = math.hypot(dx, dy)
        ang = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
        if r < 246:
            seg = int(ang // 36)
            if seg % 2 == 1 and G > 110:
                t = max(0.0, min(1.0, (B / G - 0.55) / 0.15))
                if t > 0:
                    lum = (R + G + B) / 765
                    base = lerp(G_IN, G_OUT, min(1, r / 245) ** 1.2)
                    k = 0.55 + 0.6 * lum
                    g = tuple(min(255, v * k) for v in base)
                    n = lerp((R, G, B), g, t)
                    px[x, y] = (int(n[0]), int(n[1]), int(n[2]), A)
        elif 248 <= r <= 277 and R + G + B > 330:
            k = bulb_at(x, y)
            if k is None: continue
            col = BULB[k % 4]
            if col is None: continue
            lum = (R + G + B) / 765
            core = max(0, (lum - 0.85) / 0.15)  # 하이라이트는 흰색 유지
            tint = tuple(v * min(1.2, 0.35 + lum) for v in col)
            n = lerp(tint, (255, 255, 255), core * 0.7)
            n = lerp((R, G, B), n, 0.85)
            px[x, y] = (int(min(255, n[0])), int(min(255, n[1])), int(min(255, n[2])), A)
im.save(OUT)
