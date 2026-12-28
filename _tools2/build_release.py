# 生成可公开发布的补丁：只含 xdelta 差异补丁 + 自制的 CNText.dll / cn_charset.txt，不含任何原版游戏文件
# 用法: python build_release.py [版本号] [--from-patched]
import os, hashlib, shutil, subprocess, zipfile, sys

VER = 'v1.0.1-steam'
FROM_PATCHED = False
for arg in sys.argv[1:]:
    if arg == '--from-patched':
        FROM_PATCHED = True
    else:
        VER = arg

ROOT = os.environ.get('EIGHTYDAYS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.environ.get('EIGHTYDAYS_GAME') or r'D:\Program Files (x86)\Steam\steamapps\common\80 Days'
ORIG = os.path.join(ROOT, 'ORIGINAL_BACKUP')
PATCHED = os.path.join(ROOT, 'patched')

def find_xdelta():
    cands = [
        os.environ.get('XDELTA3_EXE', ''),
        os.path.join(ROOT, '_xd', 'xdelta3-3.1.0-x86_64.exe'),
        os.path.join(ROOT, '_xd', 'xdelta3.exe'),
        shutil.which('xdelta3') or '',
    ]
    for c in cands:
        if c and os.path.exists(c):
            return c
    raise SystemExit('未找到 xdelta3.exe，请设置 XDELTA3_EXE 环境变量、加入 PATH 或放到 _xd/xdelta3.exe')

XD = find_xdelta()
SRC = os.path.join(ROOT, '_tools2', 'release')
OUT = os.path.join(ROOT, 'release_build', '80Days_CN_Steam_Patch')
F = os.path.join(OUT, 'files')
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(F)

rows = []

# 1. cn_charset.txt
cs_src = os.path.join(PATCHED, 'cn_charset.txt') if FROM_PATCHED else os.path.join(GAME, 'cn_charset.txt')
if not os.path.exists(cs_src):
    raise SystemExit('缺少 ' + cs_src)
shutil.copy2(cs_src, os.path.join(F, 'cn_charset.txt'))
rows.append(('cn_charset.txt', '-', md5(cs_src), 'cn_charset.txt'))
print('own cn_charset.txt', os.path.getsize(cs_src))

# 2. CNText.dll
cntext_src = os.path.join(ROOT, 'cnpatch', 'CNText', 'bin', 'Release', 'net472', 'CNText.dll') if FROM_PATCHED else os.path.join(GAME, '80 Days_Data', 'Managed', 'CNText.dll')
if not os.path.exists(cntext_src):
    raise SystemExit('缺少 ' + cntext_src)
shutil.copy2(cntext_src, os.path.join(F, 'CNText.dll'))
rows.append((r'80 Days_Data\Managed\CNText.dll', '-', md5(cntext_src), 'CNText.dll'))
print(r'own 80 Days_Data\Managed\CNText.dll', os.path.getsize(cntext_src))

# 3. Diff files
TARGETS = [
    (r'80 Days_Data\level0', os.path.join(PATCHED, 'level0')),
    (r'80 Days_Data\level1', os.path.join(PATCHED, 'level1')),
    (r'80 Days_Data\level7', os.path.join(PATCHED, 'level7')),
    (r'80 Days_Data\resources.assets', os.path.join(PATCHED, 'resources.assets')),
    (r'80 Days_Data\sharedassets0.assets', os.path.join(PATCHED, 'sharedassets0.assets')),
    (r'80 Days_Data\sharedassets1.assets', os.path.join(PATCHED, 'sharedassets1.assets')),
    (r'80 Days_Data\Managed\Assembly-CSharp.dll', os.path.join(PATCHED, 'Assembly-CSharp.dll')),
]

for rel, patched_path in TARGETS:
    o = os.path.join(ORIG, rel)
    p = patched_path if FROM_PATCHED else os.path.join(GAME, rel)
    if not os.path.exists(o):
        raise SystemExit('缺少原版备份: ' + o)
    if not os.path.exists(p):
        raise SystemExit('缺少汉化后文件: ' + p)
    if os.path.getsize(o) == os.path.getsize(p) and md5(o) == md5(p):
        continue
    name = rel.replace('80 Days_Data\\', '').replace('\\', '_') + '.xdelta'
    subprocess.run([XD, '-e', '-9', '-f', '-B', str(1 << 28), '-s', o, p, os.path.join(F, name)], check=True)
    rows.append((rel, md5(o), md5(p), name))
    print(rel, os.path.getsize(p), '->', os.path.getsize(os.path.join(F, name)))

with open(os.path.join(F, 'manifest.txt'), 'w', encoding='utf-8', newline='\n') as w:
    w.write('# 相对路径\t原版MD5\t汉化后MD5\t补丁文件\n')
    w.writelines('\t'.join(r) + '\n' for r in rows)

shutil.copy2(XD, os.path.join(F, 'xdelta3.exe'))
for n in os.listdir(SRC):
    s = os.path.join(SRC, n)
    d = os.path.join(OUT, n)
    if n.endswith(('.ps1', '.txt')):
        open(d, 'w', encoding='utf-8-sig', newline='\r\n').write(open(s, encoding='utf-8-sig').read())
    else:
        shutil.copy2(s, d)

z = os.path.join(ROOT, 'release_build', f'80Days_CN_Steam_Patch_{VER}.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            p = os.path.join(dp, f)
            zf.write(p, os.path.relpath(p, os.path.dirname(OUT)))
print('zip', z, os.path.getsize(z))
