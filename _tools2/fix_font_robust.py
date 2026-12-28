# -*- coding: utf-8 -*-
"""
80 Days 汉化：缺字问题修复 + 诊断开关（自动识别 Unity 版本与动态后备字体 PathID）
用法: python _tools2\fix_font_robust.py
"""
import os, shutil, sys, io, gc
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

ROOT = os.environ.get('EIGHTYDAYS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get('EIGHTYDAYS_GAME') or r'D:\Program Files (x86)\Steam\steamapps\common\80 Days'
D    = os.path.join(GAME, '80 Days_Data')
BK   = os.path.join(ROOT, 'ORIGINAL_BACKUP', 'before_font_robust')
OUT  = os.path.join(ROOT, 'patched')
os.makedirs(BK, exist_ok=True); os.makedirs(OUT, exist_ok=True)

env0 = UnityPy.load(os.path.join(D, 'sharedassets0.assets'))
UNITY_VER = env0.file.unity_version
gen = TypeTreeGenerator(UNITY_VER); gen.load_local_game(GAME)
env0.typetree_generator = gen

dyn0_pid = None
for o in env0.objects:
    if o.type.name != 'MonoBehaviour': continue
    try: t = o.read_typetree()
    except Exception: continue
    if t.get('m_Name') == 'Lato-Medium SDF Dynamic Fallback':
        dyn0_pid = o.path_id
        break
assert dyn0_pid is not None, 'Lato-Medium SDF Dynamic Fallback not found in sharedassets0.assets'
del env0; gc.collect()

fn  = 'resources.assets'
src = os.path.join(D, fn)
if not os.path.exists(os.path.join(BK, fn)):
    shutil.copy(src, os.path.join(BK, fn)); print('backed up ->', os.path.join(BK, fn))

env = UnityPy.load(src); env.typetree_generator = gen
sa0_fid = next((i for i, ext in enumerate(env.file.externals, 1) if ext.path == 'sharedassets0.assets'), 2)
CJK_FALLBACK = {'m_FileID': sa0_fid, 'm_PathID': dyn0_pid}
print(f'Unity={UNITY_VER}, CJK_FALLBACK={CJK_FALLBACK}')

objs = {o.path_id: o for o in env.objects}
changed = 0

for pid, o in objs.items():
    if o.type.name != 'MonoBehaviour': continue
    try: t = o.read_typetree()
    except Exception: continue
    if 'm_warningsDisabled' in t:
        t['m_warningsDisabled'] = 0
        fb = list(t.get('m_fallbackFontAssets') or [])
        if not any(x.get('m_FileID') == sa0_fid and x.get('m_PathID') == dyn0_pid for x in fb):
            fb.append(CJK_FALLBACK)
        t['m_fallbackFontAssets'] = fb
        o.save_typetree(t); changed += 1
        print('TMP Settings pathID=%s fallback -> %s' % (pid, fb))
    elif t.get('m_Name') == 'LiberationSans SDF':
        fb = list(t.get('m_FallbackFontAssetTable') or [])
        if not any(x.get('m_FileID') == sa0_fid and x.get('m_PathID') == dyn0_pid for x in fb):
            fb.append(CJK_FALLBACK)
        t['m_FallbackFontAssetTable'] = fb
        o.save_typetree(t); changed += 1
        print('LiberationSans SDF (pathID %s) fallback -> %s' % (pid, fb))

if not changed:
    print('nothing changed'); raise SystemExit(1)

out = os.path.join(OUT, fn)
open(out, 'wb').write(env.file.save())
del env, objs; gc.collect()
shutil.copy(out, src)
print('installed', src, os.path.getsize(src))
