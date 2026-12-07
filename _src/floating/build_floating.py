# 플로팅 배너 802x848 생성: python3 _src/floating/build_floating.py (1216_wr_wheel 폴더에서)
# 와이어프레임(FigJam 826:790 배경, 826:794 간판) 원본 + deco.html#fsnow / #fsign 레이어 합성
import subprocess, os
from PIL import Image, ImageFilter
CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
D = os.path.abspath('_src/floating'); T = os.path.abspath('_src/tools/deco.html')
def shot(mode, w, h):
    out = f'{D}/layer_{mode}.png'
    subprocess.run([CH, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--default-background-color=00000000',
        '--virtual-time-budget=3000', f'--window-size={w},{h}', f'--screenshot={out}', f'file://{T}#{mode}'], check=True, capture_output=True)
    return Image.open(out).convert('RGBA')
bg = Image.open(f'{D}/wf_bg.png').convert('RGBA')
bg.alpha_composite(shot('fsnow', 802, 848))
sign = Image.open(f'{D}/wf_title.png').convert('RGBA')
X, Y = (802 - 793) // 2, 600
# 간판 그림자
sh = Image.new('RGBA', bg.size, (0, 0, 0, 0)); a = sign.split()[3].point(lambda v: int(v * .7))
sh.paste((0, 0, 0, 255), (X, Y + 10), a); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
bg.alpha_composite(sign, (X, Y))
bg.alpha_composite(shot('fsign', 793, 230), (X, Y - 40))
os.makedirs('images/floating', exist_ok=True)
bg.save('images/floating/floating_banner.png')
bg.convert('RGB').save('images/floating/floating_banner.jpg', quality=90)
print(bg.size)
