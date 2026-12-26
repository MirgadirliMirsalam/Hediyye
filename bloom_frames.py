# Qönçədən açılan zambaq kadrları: python bloom_frames.py <başlanğıc> <addım> <kadr sayı>
import os, sys, math
os.environ["SDL_VIDEODRIVER"] = "dummy"
import numpy as np, pygame
import moonlit_zambaq as m

OPEN = 1.0
base_shape, base_stamens, base_build = m.petal_shape, m.add_stamens, m.build_flower
smooth = lambda t: (lambda x: x * x * (3 - 2 * x))(min(1.0, max(0.0, t)))

def bud_shape(u, v, cup, wave, breadth=m.TEPAL_WIDTHS[0]):
    p = base_shape(u, v, cup, wave, breadth)
    shut = 1.0 - OPEN
    height = p[..., 2] + shut * 0.95 * u ** 3.2          # açılmamış ləçək geri qatlanmır
    a = shut * 1.30                                       # ləçək yuxarı yığılır
    along = p[..., 0] * math.cos(a) - height * math.sin(a) * 0.55
    up = p[..., 0] * math.sin(a) * 0.55 + height * math.cos(a)
    return np.stack([along, p[..., 1] * (0.60 + 0.40 * OPEN), up], -1).astype(np.float32)

def bud_stamens(parts, rng, matrix, radius, sun):
    base_stamens(parts, rng, matrix, radius * (0.15 + 0.85 * OPEN ** 2), sun)

m.petal_shape, m.add_stamens = bud_shape, bud_stamens

def flowers(scene, progress):
    global OPEN
    detail = scene.k * m.SPRITE_DETAIL
    out = []
    for i, spec in enumerate(m.FLOWERS):
        delay = 0.42 * min(1.0, math.dist(spec[:2], m.BOUQUET_CENTER) / 140)
        OPEN = smooth((progress - delay) / 0.58)
        small = spec[:2] + (spec[2] * (0.62 + 0.38 * OPEN),) + spec[3:]
        out.append(base_build(small, np.random.default_rng((m.SEED, 10 + i)), detail))
    OPEN = 1.0   # düşən ləçəklər dəyişmir
    return out

if __name__ == "__main__":
    first, step, total = map(int, sys.argv[1:])
    pygame.init(); pygame.display.set_mode((1, 1))
    painter = m.Painter(1080, 1920)
    os.makedirs("frames", exist_ok=True)
    for n in range(first, total, step):
        progress = n / (total - 1)
        painter.scene.flowers = flowers(painter.scene, progress)
        image = painter.draw()
        pygame.image.save(image.subsurface((0, 400, 1080, 1340)), f"frames/{n:03d}.png")
