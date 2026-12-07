# _src/base_* 원본 + layers/* 장식 → ../images/ 최종 이미지
# 순서: deco.html 을 크롬 헤드리스로 layers/ 에 렌더 → 이 스크립트 실행 (README 참고)
from PIL import Image
import math, subprocess, os
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H); OUT = os.path.join(S, '..', 'images')
L = lambda n: Image.open(os.path.join(S, 'layers', n)).convert('RGBA')
B = lambda n: Image.open(os.path.join(S, n)).convert('RGBA')

# 타이틀 595x171
t = Image.new('RGBA', (595, 171)); base = B('base_title_font.png')  # 사용자 지정 기본 폰트 타이틀(2026-12-07). 이전: base_title_panel.png + titletext.png
t.alpha_composite(base, (0, 28)); t.alpha_composite(L('title.png'))
t.save(os.path.join(OUT, 'title.png'))

# 버튼 5종
for i in range(1, 6):
    b = B('base_wheel_btn%d.png' % i); b.alpha_composite(L('btn.png')); b.save(os.path.join(OUT, 'wheel_btn%d.png' % i))

# 휠판: 색 변경 + 초록 칸 안에만 눈결정
tmp = os.path.join(S, 'layers', '_wheel.png')
subprocess.check_call(['python3', os.path.join(H, 'wheel_xmas.py'), os.path.join(S, 'base_wheel_board.png'), tmp])
w = Image.open(tmp).convert('RGBA'); fl = L('flakes.png'); fp = fl.load(); c = 276.5
for y in range(554):
    for x in range(554):
        if fp[x, y][3] == 0: continue
        dx, dy = x - c, y - c; r = math.hypot(dx, dy)
        ang = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
        seg = int(ang // 36); inner = 3 < ang % 36 < 33
        if not (seg % 2 == 1 and inner and 30 < r < 236): fp[x, y] = (0, 0, 0, 0)
w.alpha_composite(fl); w.save(os.path.join(OUT, 'wheel_board.png'))

# 배경: 눈 내리는 레이어
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from night_bg import night, tree_lights
bg = tree_lights(night(B('base_bg.jpg'))); bg.alpha_composite(L('snow.png')); bg.convert('RGB').save(os.path.join(OUT, 'bg.jpg'), quality=88)
print('done')
