"""Textures procédurales : chêne clair (porte décor / meuble) et pierre beige (plan de travail)."""
import numpy as np, sys
from PIL import Image

out = sys.argv[1]
ky_ = lambda H: np.fft.fftfreq(H)[:, None]
kx_ = lambda W: np.fft.fftfreq(W)[None, :]


def field(H, W, sx, sy, seed):
    n = np.random.default_rng(seed).standard_normal((H, W))
    g = np.exp(-(kx_(W) ** 2 / (2 * sx ** 2) + ky_(H) ** 2 / (2 * sy ** 2)))
    f = np.real(np.fft.ifft2(np.fft.fft2(n) * g))
    return (f - f.mean()) / f.std()


def normal_map(h, s):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    n = np.dstack([-s * dx, s * dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))


# --- chêne clair : veinage vertical, cernes, rayons médullaires discrets
H, W = 2048, 1024
yy, xx = np.mgrid[0:H, 0:W]
warp = field(H, W, 0.002, 0.0009, 3) * 40
fine = field(H, W, 0.09, 0.004, 1)
rings = np.sin((xx + warp) / W * 2 * np.pi * 14 + field(H, W, 0.004, 0.002, 5) * 1.5)
flecks = np.clip(field(H, W, 0.05, 0.25, 7) - 2.2, 0, None)
xs = (xx + warp).astype(np.int64) % W
tone = 0.55 * rings + 0.35 * fine[yy, xs] + 0.6 * flecks
light = np.array([214, 184, 146.0])
dark = np.array([176, 136, 96.0])
t = (np.clip(tone, -2.2, 2.2) + 2.2) / 4.4
col = light[None, None] * (1 - t[..., None] * 0.55) + dark[None, None] * (t[..., None] * 0.55)
col *= (1 + 0.04 * field(H, W, 0.003, 0.003, 9))[..., None]
Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(f"{out}/chene_couleur.jpg", quality=90)
hgt = 0.6 * fine[yy, xs] + 0.3 * rings
normal_map(hgt, 0.5).save(f"{out}/chene_normal.jpg", quality=90)

# --- pierre beige (plan de travail)
H2 = W2 = 1024
a = field(H2, W2, 0.01, 0.01, 11)
b = field(H2, W2, 0.12, 0.12, 12)
c = np.clip(field(H2, W2, 0.25, 0.25, 13) - 2.4, 0, None)
base = np.array([216, 205, 190.0])
col2 = base[None, None] * (1 + 0.035 * a[..., None] + 0.02 * b[..., None]) - 40 * c[..., None]
Image.fromarray(np.clip(col2, 0, 255).astype(np.uint8)).save(f"{out}/pierre_couleur.jpg", quality=90)
print("textures ok")
