# 扩大 TMP 动态后备字体的图集（512->4096），并给无后备的静态 TMP 字体挂上中文动态后备（支持 Unity 2018 & Unity 6）
import UnityPy, os, shutil, sys, gc
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

ROOT = os.environ.get('EIGHTYDAYS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get('EIGHTYDAYS_GAME') or r'D:\Program Files (x86)\Steam\steamapps\common\80 Days'
D = os.path.join(GAME, '80 Days_Data')
BK = os.path.join(ROOT, 'ORIGINAL_BACKUP', 'before_tmp_fix')
OUT = os.path.join(ROOT, 'patched')
os.makedirs(BK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
SIZE = 4096

# 自动探测当前游戏的 Unity 版本
_probe = UnityPy.load(os.path.join(D, 'sharedassets0.assets'))
UNITY_VER = _probe.file.unity_version
del _probe
gen = TypeTreeGenerator(UNITY_VER); gen.load_local_game(GAME)
print('Detected Unity version:', UNITY_VER)

plan = {
    'sharedassets0.assets': ('Lato-Medium SDF Dynamic Fallback', []),
    'sharedassets1.assets': ('Lato-Light SDF Dynamic Fallback', ['Nunito-Regular SDF', 'Oswald SDF']),
}

for fn, (dyn_name, static_names) in plan.items():
    src = os.path.join(D, fn)
    if not os.path.exists(os.path.join(BK, fn)):
        shutil.copy(src, os.path.join(BK, fn))
    env = UnityPy.load(src); env.typetree_generator = gen
    objs = {o.path_id: o for o in env.objects}

    dyn_pid = None
    for pid, o in objs.items():
        if o.type.name != 'MonoBehaviour': continue
        try: t = o.read_typetree()
        except Exception: continue
        if t.get('m_Name') == dyn_name:
            dyn_pid = pid
            tex_id = t['m_AtlasTextures'][0]['m_PathID']
            t['m_AtlasWidth'] = SIZE; t['m_AtlasHeight'] = SIZE
            t['m_GlyphTable'] = []; t['m_CharacterTable'] = []; t['m_UsedGlyphRects'] = []
            t['m_FreeGlyphRects'] = [{'m_X': 0, 'm_Y': 0, 'm_Width': SIZE - 1, 'm_Height': SIZE - 1}]
            o.save_typetree(t)

            tt = objs[tex_id].read_typetree()
            print(fn, 'tex before', tt['m_Name'], tt['m_Width'], tt['m_Height'])
            tt['m_Width'] = SIZE; tt['m_Height'] = SIZE
            tt['m_CompleteImageSize'] = SIZE * SIZE
            tt['image data'] = bytes(SIZE * SIZE)
            if 'm_StreamData' in tt: tt['m_StreamData'] = {'offset': 0, 'size': 0, 'path': ''}
            if 'm_MipCount' in tt: tt['m_MipCount'] = 1
            objs[tex_id].save_typetree(tt)
            break
    assert dyn_pid is not None, f'{dyn_name} not found in {fn}'

    for sname in static_names:
        for pid, o in objs.items():
            if o.type.name != 'MonoBehaviour': continue
            try: s = o.read_typetree()
            except Exception: continue
            if s.get('m_Name') == sname:
                fb = list(s.get('m_FallbackFontAssetTable') or [])
                if not any(x.get('m_FileID') == 0 and x.get('m_PathID') == dyn_pid for x in fb):
                    fb.append({'m_FileID': 0, 'm_PathID': dyn_pid})
                s['m_FallbackFontAssetTable'] = fb
                o.save_typetree(s)
                print('fallback added', sname, '->', dyn_pid)
                break

    out = os.path.join(OUT, fn)
    open(out, 'wb').write(env.file.save())
    del env, objs; gc.collect()
    shutil.copy(out, src)
    print('installed', fn, os.path.getsize(src))
