"""Compress the painted sheets into the DDS files the game loads.

    python Wardrobe/Press.py Ferryman     one outfit
    python Wardrobe/Press.py              every painted outfit

Colour, the packed material map and the dye mask become BC7. The normal map
becomes BC3, the layout the game's own normal maps use: the horizontal slope
in the eight-level alpha block and the vertical slope in green.

The encoders are written here in NumPy so the sheets build the same way on any
machine. Texconv's BC7 search needs a graphics card to finish in reasonable
time and none of it is needed for these maps: every block is fitted with the
single-line mode, which has sixteen steps and near eight-bit endpoints.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from Layout import SHEETS

Image.MAX_IMAGE_PIXELS = None
WEIGHTS = np.array([0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64], np.float32)
BC7, BC7_SRGB, BC3 = 98, 99, 77


def blocks(image):
    """Cut an image (h, w, c) into 4 x 4 blocks: (count, 16, c)."""
    h, w, c = image.shape
    return image.reshape(h // 4, 4, w // 4, 4, c).transpose(0, 2, 1, 3, 4).reshape(-1, 16, c)


def single_line(rgba):
    """BC7 mode 6: one line through the colours of each block, sixteen steps along it."""
    x = blocks(rgba).astype(np.float32)
    mean = x.mean(axis=1, keepdims=True)
    d = x - mean
    cov = np.einsum('nik,nil->nkl', d, d)
    axis = (x.max(axis=1) - x.min(axis=1)) + 1e-3
    for _ in range(6):
        axis = np.einsum('nkl,nl->nk', cov, axis)
        axis /= np.linalg.norm(axis, axis=1, keepdims=True) + 1e-12
    along = np.einsum('nik,nk->ni', d, axis)
    ends = np.stack([mean[:, 0] + axis * along.min(axis=1, keepdims=True),
                     mean[:, 0] + axis * along.max(axis=1, keepdims=True)], axis=1)      # (n, 2, 4)
    index = None
    for round_ in range(2):
        # Seven bits per channel plus one low bit shared by the whole endpoint.
        best = None
        for bit in (0, 1):
            q = np.clip(np.rint((ends - bit) / 2), 0, 127) * 2 + bit
            err = ((q - ends) ** 2).sum(axis=2)
            if best is None:
                best, low, miss = q, np.full(err.shape, bit, np.uint64), err
            else:
                take = err < miss
                best = np.where(take[:, :, None], q, best)
                low = np.where(take, np.uint64(bit), low)
        e0, e1 = best[:, 0], best[:, 1]
        span = e1 - e0
        t = np.einsum('nik,nk->ni', x - e0[:, None], span) / np.maximum((span * span).sum(axis=1), 1e-6)[:, None]
        index = np.abs(np.clip(t, 0, 1)[:, :, None] * 64 - WEIGHTS).argmin(axis=2)
        if round_ == 0:
            # Refit the ends to the chosen steps by least squares.
            w = WEIGHTS[index] / 64
            a, b, c = ((1 - w) ** 2).sum(1), ((1 - w) * w).sum(1), (w * w).sum(1)
            p = np.einsum('ni,nik->nk', 1 - w, x)
            q2 = np.einsum('ni,nik->nk', w, x)
            det = a * c - b * b
            ok = det > 1e-4
            fit0 = (p * c[:, None] - q2 * b[:, None]) / np.where(ok, det, 1)[:, None]
            fit1 = (q2 * a[:, None] - p * b[:, None]) / np.where(ok, det, 1)[:, None]
            ends = np.where(ok[:, None, None], np.clip(np.stack([fit0, fit1], axis=1), 0, 255), best)
    # The first texel stores three bits, so its step must be in the lower half.
    swap = index[:, 0] >= 8
    index = np.where(swap[:, None], 15 - index, index).astype(np.uint64)
    first = np.where(swap[:, None], e1, e0).astype(np.uint64)
    second = np.where(swap[:, None], e0, e1).astype(np.uint64)
    low0 = np.where(swap, low[:, 1], low[:, 0])
    low1 = np.where(swap, low[:, 0], low[:, 1])
    lo = np.full(len(x), 1 << 6, np.uint64)
    for channel in range(4):
        lo |= (first[:, channel] >> np.uint64(1)) << np.uint64(7 + 14 * channel)
        lo |= (second[:, channel] >> np.uint64(1)) << np.uint64(14 + 14 * channel)
    lo |= low0 << np.uint64(63)
    hi = low1 | (index[:, 0] << np.uint64(1))
    for texel in range(1, 16):
        hi |= index[:, texel] << np.uint64(4 * texel)
    return np.column_stack([lo, hi]).astype('<u8').tobytes()


def two_planes(rgba):
    """BC3 for a normal map: alpha in eight steps, green in four, red 0 and blue 255."""
    x = blocks(rgba)
    alpha = x[:, :, 3].astype(np.float32)
    a0, a1 = alpha.max(axis=1), alpha.min(axis=1)
    flat = a0 == a1
    a0 = np.where(flat & (a0 < 255), a0 + 1, a0)
    a1 = np.where(flat & (a0 == 255) & (a1 == 255), 254, a1)
    step = np.rint((a0[:, None] - alpha) / np.maximum(a0 - a1, 1)[:, None] * 7).astype(np.uint64)
    code = np.where(step == 0, 0, np.where(step == 7, 1, step + 1)).astype(np.uint64)
    first = a0.astype(np.uint64) | (a1.astype(np.uint64) << np.uint64(8))
    for texel in range(16):
        first |= code[:, texel] << np.uint64(16 + 3 * texel)
    green = x[:, :, 1].astype(np.float32)
    g0 = np.clip(np.ceil(green.max(axis=1) / 255 * 63), 0, 63)
    g1 = np.clip(np.floor(green.min(axis=1) / 255 * 63), 0, 63)
    same = g0 == g1
    g0 = np.where(same & (g0 < 63), g0 + 1, g0)
    g1 = np.where(same & (g0 == 63) & (g1 == 63), 62, g1)
    wide = lambda g: np.floor(g * 4 + np.floor(g / 16))
    step = np.rint((wide(g0)[:, None] - green) / np.maximum(wide(g0) - wide(g1), 1)[:, None] * 3)
    step = np.clip(step, 0, 3).astype(np.uint64)
    code = np.array([0, 2, 3, 1], np.uint64)[step]
    c0 = (g0.astype(np.uint64) << np.uint64(5)) | np.uint64(31)
    c1 = (g1.astype(np.uint64) << np.uint64(5)) | np.uint64(31)
    second = c0 | (c1 << np.uint64(16))
    for texel in range(16):
        second |= code[:, texel] << np.uint64(32 + 2 * texel)
    return np.column_stack([first, second]).astype('<u8').tobytes()


def halve(image, pick=False):
    """The next mip level. The dye mask copies texels; everything else averages."""
    if pick:
        return image[::2, ::2]
    h, w, c = image.shape
    return np.rint(image.reshape(h // 2, 2, w // 2, 2, c).astype(np.float32).mean(axis=(1, 3))).astype(np.uint8)


def press(image, target, kind, pick=False):
    """Write one map with its full mip chain."""
    encode = two_planes if kind == BC3 else single_line
    height, width = image.shape[:2]
    levels, data = 0, []
    while True:
        h, w = image.shape[:2]
        padded = image
        if h < 4 or w < 4:
            padded = np.tile(image, (4 // h + 1, 4 // w + 1, 1))[:4, :4]
        # Work through large levels in bands to bound memory.
        for start in range(0, padded.shape[0], 512):
            data.append(encode(np.ascontiguousarray(padded[start:start + 512])))
        levels += 1
        if h == 1 and w == 1:
            break
        image = halve(image, pick) if min(h, w) > 1 else image[:max(1, h // 2), :max(1, w // 2)]
    header = struct.pack('<4s7I44x', b'DDS ', 124, 0xA1007, height, width, max(1, width // 4) * max(1, height // 4) * 16, 1, levels)
    header += struct.pack('<2I4s5I', 32, 4, b'DX10', 0, 0, 0, 0, 0)
    header += struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    header += struct.pack('<5I', kind, 3, 0, 1, 1)
    assert len(header) == 148
    Path(target).write_bytes(header + b''.join(data))


def compress(title):
    for key in ('BM', 'NM', 'PM', 'MSK'):
        image = np.asarray(Image.open(SHEETS / f'FK_{title}_{key}.png').convert('RGBA'))
        if key == 'PM':
            # Roughness and occlusion read well at half the size of the colour.
            image = halve(image)
        press(image, SHEETS / f'FK_{title}_{key}.dds', BC3 if key == 'NM' else BC7_SRGB if key == 'BM' else BC7, pick=key == 'MSK')
    return title


if __name__ == '__main__':
    wanted = [a for a in sys.argv[1:] if not a.startswith('-')] or sorted(p.stem for p in SHEETS.glob('*.json'))
    for title in wanted:
        print('Pressed', compress(title), flush=True)
