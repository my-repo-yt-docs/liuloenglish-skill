"""puts three/<x>.part.js into three/party3d.js between its markers and builds the bundle: python3 merge_parts.py zset:ZSET:zgal ..."""
import sys, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('three/party3d.js').read()
for a in sys.argv[1:]:
    f, m, *n = a.split(':'); t = open(f'three/{f}.part.js').read(); A, B = f'//<{m}>', f'//</{m}>\n'
    if A in s: s = s[:s.index(A)] + t + s[s.index(B) + len(B):]
    else: s = s.replace('const MK = { ', t + 'const MK = { ', 1)
    i = s.index('const MK = { '); mk = s[i:s.index('\n', i)]
    for k in (n[0].split(',') if n else []):
        if f' {k},' not in mk: s = s.replace('const MK = { ', f'const MK = {{ {k}, ', 1)
open('three/party3d.js', 'w').write(s); r = subprocess.run('npx esbuild party3d.js --bundle --outfile=party3d.bundle.js --loader:.ttf=binary', shell=True, cwd='three', capture_output=True, text=True); print('\n'.join(r.stderr.split('\n')[:14]) if 'rror' in r.stderr else 'bundle ok')
