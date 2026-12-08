"""Textures procédurales : grain de bois embossé (peau postformée) peint marron foncé.
Sorties : bois_couleur.jpg (base color) et bois_normal.jpg (normal map OpenGL / glTF), tuilables."""
import numpy as np, sys
from PIL import Image

out = sys.argv[1]
W, H = 1024, 2048
rng = np.random.default_rng(7)
ky = np.fft.fftfreq(H)[:, None]
kx = np.fft.fftfreq(W)[None, :]

def field(sx, sy, seed):
    n = np.random.default_rng(seed).standard_normal((H, W))
    g = np.exp(-(kx ** 2 / (2 * sx ** 2) + ky ** 2 / (2 * sy ** 2)))
    f = np.real(np.fft.ifft2(np.fft.fft2(n) * g))
    return (f - f.mean()) / f.std()

grain = field(0.06, 0.0035, 1)          # fibres fines, étirées verticalement
pores = field(0.30, 0.03, 2)            # pores courts
warp = field(0.0025, 0.0012, 3) * 22.0  # ondulation lente des veines
# "cathédrales" : bandes de cerne larges légèrement ondulées
yy, xx = np.mgrid[0:H, 0:W]
xs = (xx + warp).astype(np.int64) % W
g = grain[yy, xs]
rings = np.sin((xx + warp * 2.2) / W * 2 * np.pi * 9) * 0.6
h = 0.55 * g + 0.25 * pores[yy, xs] + 0.20 * rings
h = (h - h.mean()) / h.std()

# normal map
s = 0.9
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
n = np.dstack([-s * dx, s * dy, np.ones_like(h)])  # +Y = haut de l'image (OpenGL)
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(f"{out}/bois_normal.jpg", quality=92)

# couleur : marron foncé (peinture satinée) avec très légère variation dans les creux du grain
base = np.array([74, 53, 40], float)  # #4A3528
c = base[None, None, :] * (1 + 0.035 * np.clip(h, -3, 3)[..., None])
Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(f"{out}/bois_couleur.jpg", quality=90)
print("textures ok")
