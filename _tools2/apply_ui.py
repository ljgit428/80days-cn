# 场景/预制体里写死的界面文字（菜单按钮、设置项、提示框、制作人员标题等）
# 用法: python apply_ui.py   —— 自动探测 Unity 版本，以 patched/pre_ui 里的首次备份为源，可重复执行
import UnityPy, os, sys, io, json, shutil, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

ROOT = os.environ.get('EIGHTYDAYS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_ROOT = os.environ.get('EIGHTYDAYS_GAME') or r'D:\Program Files (x86)\Steam\steamapps\common\80 Days'
GAME = os.path.join(GAME_ROOT, '80 Days_Data')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hashkey import H
_p = os.path.join(ROOT, 'translation', 'ui_scene.json')
HASHED = not os.path.exists(_p)
M = json.load(open(os.path.join(ROOT, 'translation', 'hashed', 'ui_scene.json') if HASHED else _p, encoding='utf-8'))
K = H if HASHED else (lambda s: s)
pre = os.path.join(ROOT, 'patched', 'pre_ui'); os.makedirs(pre, exist_ok=True)

_probe = UnityPy.load(os.path.join(GAME, 'level0'))
UNITY_VER = _probe.file.unity_version
del _probe
gen = TypeTreeGenerator(UNITY_VER); gen.load_local_game(GAME_ROOT)
print('Detected Unity version:', UNITY_VER)

FILES = ['level0', 'level1', 'level7', 'sharedassets1.assets']
total = 0
for name in FILES:
    src = os.path.join(pre, name)
    if not os.path.exists(src):
        for extra in glob.glob(os.path.join(GAME, name + '*')):
            shutil.copy(extra, os.path.join(pre, os.path.basename(extra)))
    shutil.copy(src, os.path.join(GAME, name))
    env = UnityPy.load(os.path.join(GAME, name)); env.typetree_generator = gen
    n = 0
    for o in env.objects:
        if o.type.name != 'MonoBehaviour': continue
        try: t = o.read_typetree()
        except Exception: continue
        ch = False
        for k in ('m_text', 'content'):
            v = t.get(k)
            if isinstance(v, str) and K(v) in M:
                t[k] = v if M[K(v)] == '@=' else M[K(v)]; ch = True
        if ch:
            o.save_typetree(t); n += 1
    if n:
        outdir = os.path.join(ROOT, 'patched', 'ui'); os.makedirs(outdir, exist_ok=True)
        env.save(out_path=outdir)
        shutil.copy(os.path.join(outdir, name), os.path.join(GAME, name))
    print(name, 'replaced', n); total += n
print('ui total', total)
