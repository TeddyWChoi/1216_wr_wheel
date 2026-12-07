# 전달용 이미지 생성 (예전 '0812 wheel' 드라이브 폴더 규격): python3 _src/floating/build_delivery.py
#  floating.png 336x276 / title.png 793 폭 (간판 793x190 + 위 눈 40px)
import subprocess, os
from PIL import Image, ImageFilter, ImageDraw
CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
D = os.path.abspath('_src/floating'); T = os.path.abspath('_src/tools/deco.html')
def shot(mode, w, h):
    out = f'{D}/layer_{mode}.png'
    subprocess.run([CH, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--default-background-color=00000000',
        '--virtual-time-budget=3000', f'--window-size={w},{h}', f'--screenshot={out}', f'file://{T}#{mode}'], check=True, capture_output=True)
    im = Image.open(out).convert('RGBA'); os.remove(out); return im
sign = Image.open(f'{D}/wf_title.png').convert('RGBA')           # 793x190 (기본 폰트 간판)
deco = shot('fsign', 793, 230)
# 1) title.png 793x230
title = Image.new('RGBA', (793, 230)); title.alpha_composite(sign, (0, 40)); title.alpha_composite(deco)
title.save(f'{D}/title_793.png')
# 2) floating 336x276 (2배로 그린 뒤 축소)
W, H = 672, 552
bg = Image.open(f'{D}/wf_bg.png').convert('RGBA'); bg.alpha_composite(shot('fsnow', 802, 848))
ch = round(802 * H / W); y0 = 30
bg = bg.crop((0, y0, 802, y0 + ch)).resize((W, H), Image.LANCZOS)
tw = 640; t = title.resize((tw, round(230 * tw / 793)), Image.LANCZOS)
X, Y = (W - tw) // 2, H - t.height - 12
sh = Image.new('RGBA', (W, H)); sh.paste((0, 0, 0, 255), (X, Y + 10), t.split()[3].point(lambda v: int(v * .7)))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); bg.alpha_composite(t, (X, Y))
d = ImageDraw.Draw(bg)
d.rectangle((0, 0, W - 1, H - 1), outline=(120, 14, 22, 255), width=6)
d.rectangle((6, 6, W - 7, H - 7), outline=(232, 186, 92, 255), width=2)
bg.resize((336, 276), Image.LANCZOS).save(f'{D}/floating_336.png')
print('ok')
