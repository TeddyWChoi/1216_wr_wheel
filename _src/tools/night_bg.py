# 배경 야간 톤: 가장자리는 푸른 밤색으로 어둡게, 휠 뒤·타이틀 뒤는 따뜻한 빛을 남겨 가운데가 살게
import numpy as np
from PIL import Image, ImageFilter
def night(img):
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    def ell(cx, cy, rx, ry): return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1)
    lum = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    # 1) 채도 살짝 빼고 푸른 밤 톤으로 어둡게
    dark = (lum + (a - lum) * .72) * np.array([.42, .47, .62], np.float32)
    # 2) 빛 마스크: 휠 뒤(크게) + 타이틀 뒤(작게)
    m = np.maximum(ell(960, 640, 700, 560) ** .8, ell(960, 170, 420, 230) ** .9 * .85)[..., None]
    lit = a * .92 + np.array([.06, .035, 0], np.float32) * m   # 원래 밝기 + 약간 따뜻하게
    out = dark * (1 - m) + lit * m
    # 3) 가장자리 비네트
    v = np.clip(1 - .55 * (1 - ell(960, 540, 1250, 820)) ** 1.6, 0, 1)[..., None]
    out = np.clip(out * v, 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8)).convert('RGBA')

def tree_lights(img, seed=5):
    # 트리(꼭짓점 976,215 / 아래 y 800, 폭 ±190)에 반짝이 전구 + 트리 주변 은은한 빛
    from PIL import ImageDraw
    rng = np.random.default_rng(seed); W, H = img.size
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    dg.ellipse((976 - 330, 160, 976 + 330, 860), fill=(255, 190, 110, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    dots = Image.new('RGBA', img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dots)
    cols = [(255, 80, 70), (255, 210, 90), (110, 255, 140), (120, 190, 255), (255, 240, 210)]
    for _ in range(110):
        t = rng.random() ** .8; y = 215 + t * 585; half = 18 + t * 175
        x = 976 + (rng.random() * 2 - 1) * half * .92; c = cols[rng.integers(len(cols))]; r = 2 + rng.random() * 2.2
        dd.ellipse((x - r * 3.2, y - r * 3.2, x + r * 3.2, y + r * 3.2), fill=c + (70,))
        dd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 240, 255))
    halo = dots.filter(ImageFilter.GaussianBlur(5)); core = dots.filter(ImageFilter.GaussianBlur(.8))
    out = img.copy(); out.alpha_composite(glow); out.alpha_composite(halo); out.alpha_composite(halo); out.alpha_composite(core)
    return out
