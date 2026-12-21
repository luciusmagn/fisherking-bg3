"""Move every fitted model onto its outfit's sheet and convert it for the game.

    python Wardrobe/Reweave.py                  every outfit
    python Wardrobe/Reweave.py Ferryman Watch   some outfits
    python Wardrobe/Reweave.py --meshes         rewrite coordinates, convert later
    python Wardrobe/Reweave.py --convert        convert and link what is already moved

The tailor writes texture coordinates into sixteen shared swatches. Run this
once after it and before packaging. A model that has already been moved is
left alone, so the command can be repeated after an interruption.

Positions, weights and vertex order do not change. Each upper garment still
gets its cloth links rebuilt from the converted file, the same way Refit does.
Run Outward.py first: it turns round the panels the tailor wound facing in.
"""
import os
# One maths thread per process. The tools run several processes side by side.
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import base64
import hashlib
import json
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import Layout
from Layout import OUT, PIECES, Model

DIVINE = Path('tools/Packed/Tools/divine.exe')


def fits(title):
    return sorted(p.stem.split('_', 2)[2] for p in (OUT / 'game').glob(f'FK_{title}_*.glb'))


def move(job):
    """Rewrite one model and its single-level copy. Returns coverage per level."""
    title, piece, code = job
    path = Layout.source(title, piece, code)
    model = Model(path)
    single = Model(OUT / path.name)
    summary = None
    if Layout.fresh(next(model.meshes())):
        meta, cut = Layout.load(title)
        summary = [(level, share) for _, level, _, _, share in Layout.dress(model, meta, cut, piece)]
        model.save()
    # The preview copy holds the full-detail mesh alone, vertex for vertex.
    copy, done = next(single.meshes()), next(model.meshes())
    if Layout.fresh(copy):
        assert np.array_equal(copy.position, done.position), path.name
        copy.uv[:] = done.uv
        copy.tangent[:] = done.tangent
        single.save()
    return job, summary


def divine(source, target):
    command = [str(DIVINE), '-g', 'bg3', '-a', 'convert-model', '-s', str(Path(source).resolve()), '-d', str(Path(target).resolve())]
    for attempt in range(2):
        done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if done.returncode == 0:
            return
    raise RuntimeError(f'Divine could not convert {Path(source).name}: ' + done.stdout.decode(errors='replace')[-400:])


def links(mappings):
    """Cloth links of each level without regard to the order of their rows."""
    out = []
    for level in mappings:
        rows = np.frombuffer(zlib.decompress(base64.b64decode(level['data'])), '<i2').reshape(-1, 3)
        out.append((level['count'], level['particles'], rows[np.lexsort(rows.T[::-1])].tobytes()))
    return out


def convert(job):
    title, piece, code = job
    path = Layout.source(title, piece, code)
    target = (OUT / 'equipment' if piece else OUT) / (path.stem + '.GR2')
    divine(path, target)
    if piece:
        # Read every converted model back once. Upper garments get the same
        # check while their cloth links are rebuilt.
        with tempfile.TemporaryDirectory() as work:
            divine(target, Path(work) / 'check.glb')
    else:
        from Cloth import export
        before = json.loads((OUT / 'game' / (path.stem + '.json')).read_text(encoding='utf-8'))
        export(target)
        after = json.loads((OUT / 'game' / (path.stem + '.json')).read_text(encoding='utf-8'))
        # The simulation surface is untouched, so every vertex keeps its links.
        # Outward renumbers the vertices of a turned panel in the game file,
        # which moves their rows and nothing else.
        assert links(after['mappings']) == links(before['mappings']) and after['triangles'] == before['triangles'], path.name
        assert after['sha256'] == hashlib.sha256(target.read_bytes()).hexdigest()
    return job


if __name__ == '__main__':
    os.environ['DOTNET_ROOT'] = str(Path('tools/dotnet').resolve())
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or list(Layout.titles())
    jobs = [(title, piece, code) for title in names for code in fits(title) for piece in PIECES]
    workers = int(os.environ.get('FISHERKING_JOBS', 6))
    if '--convert' not in sys.argv:
        worst = {}
        moved = 0
        with ProcessPoolExecutor(workers) as pool:
            for job, summary in pool.map(move, jobs, chunksize=4):
                if summary is None:
                    continue
                moved += 1
                for level, share in summary:
                    key = (job[1] or 'Body', level)
                    if share < worst.get(key, (2, None))[0]:
                        worst[key] = (share, '_'.join(job))
        print(f'Moved {moved} of {len(jobs)} models onto their sheets.')
        for (piece, level), (share, name) in sorted(worst.items()):
            print(f'  {piece:5s} level {level}: at least {share * 100:5.1f}% of the surface on its own panel ({name})')
    if '--meshes' not in sys.argv:
        with ThreadPoolExecutor(workers) as pool:
            done = list(pool.map(convert, jobs))
        print(f'Converted {len(done)} models and rebuilt {sum(not piece for _, piece, _ in done)} sets of cloth links.')
