#!/usr/bin/env python3
"""v63 (auditoría B1): si app3d.js, 2d/app.js o sw.js (o cualquier archivo con huella) difieren de lo publicado en origin/main,
la versión de la app tiene que ser MAYOR. Impide reescribir huellas con «bump-version.py --sync» sobre una versión ya publicada,
lo que dejaría a los visitantes con el JS viejo de la caché del service worker.
Sin origin/main FALLA. Uso: version-vs-main-check.py [--ref REF] [--rev REV]   (por defecto: árbol de trabajo contra origin/main)"""
import argparse, json, os, re, subprocess, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
MUST = ('app3d.js', '2d/app.js', 'sw.js')


def git(*a):
    r = subprocess.run(['git', '-C', ROOT, *a], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def reader(rev):
    if rev:
        return lambda f: git('show', f'{rev}:{f}')

    def rd(f):
        p = os.path.join(ROOT, f)
        return open(p, 'rb').read() if os.path.isfile(p) else None
    return rd


def version(rd, label):
    raw, sw = rd('tests/app-version.json'), rd('sw.js')
    if raw is None or sw is None:
        sys.exit(f'version-vs-main-check: FALLA — {label} sin tests/app-version.json o sw.js')
    d = json.loads(raw)
    m = re.search(rb"VERSION = 'kauffmann-v(\d+)-pages'", sw)
    if not m or int(m.group(1)) != d['version']:
        sys.exit(f'version-vs-main-check: FALLA — {label}: sw.js y app-version.json no dicen la misma versión')
    return d['version'], set(d.get('hashes', {}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('--rev')
    a = ap.parse_args()
    if git('rev-parse', '--verify', '-q', a.ref + '^{commit}') is None:
        sys.exit(f'version-vs-main-check: FALLA — no existe {a.ref} (git fetch origin main)')
    old, new = reader(a.ref), reader(a.rev)
    v0, h0 = version(old, a.ref)
    v1, h1 = version(new, a.rev or 'árbol de trabajo')
    changed = [f for f in sorted(set(MUST) | h0 | h1) if old(f) != new(f)]
    if v1 < v0:
        sys.exit(f'version-vs-main-check: FALLA — la versión baja de v{v0} ({a.ref}) a v{v1}')
    if changed and v1 == v0:
        sys.exit(f'version-vs-main-check: FALLA — {", ".join(changed[:6])} difiere(n) de {a.ref} y la versión sigue en v{v1}: '
                 'ejecuta python3 tests/bump-version.py (sin --sync)')
    print(f'version-vs-main-check: OK — {a.ref} v{v0} → v{v1}; archivos de la app cambiados: {", ".join(changed) or "ninguno"}')


if __name__ == '__main__':
    main()
