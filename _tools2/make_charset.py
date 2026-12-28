# -*- coding: utf-8 -*-
"""生成 cn_charset.txt：译文用到的全部字符，供运行时预热图集使用。"""
import os, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = os.environ.get('EIGHTYDAYS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get('EIGHTYDAYS_GAME') or r'D:\Program Files (x86)\Steam\steamapps\common\80 Days'
chars = set()
def eat(x):
    if isinstance(x, str): chars.update(x)
    elif isinstance(x, dict):
        for v in x.values(): eat(v)
    elif isinstance(x, list):
        for v in x: eat(v)
for n in ['tm_zh.json', 'tm_line.json', 'code_strings.json', 'ui_scene.json', 'bb_override.json', 'ink_patches.json']:
    p = os.path.join(ROOT, 'translation', n)
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8'))
        eat(list(d.values()) if n == 'tm_zh.json' else d)
sel = sorted(c for c in chars if ord(c) > 0x2E7F and ord(c) != 0xFEFF)     # 需要走中文后备的字符（排除 UTF-8 BOM）
out = ''.join(sel)
open(os.path.join(GAME, 'cn_charset.txt'), 'w', encoding='utf-8').write(out)
print('chars needing CJK fallback:', len(sel))
print('written ->', os.path.join(GAME, 'cn_charset.txt'))
