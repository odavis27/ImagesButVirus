# rectangle_approx.py
import math
import random
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from PIL import Image, ImageDraw

@dataclass
class Rect:
    x: int
    y: int
    w: int
    h: int
    r: int
    g: int
    b: int
    a: float  # 0..1

def clamp(v, a, b):
    return max(a, min(b, v))

def render_rects(rects: List[Rect], size: Tuple[int,int], bg=(255,255,255)):
    """Render rectangles onto an RGBA array and return as uint8 RGB numpy array."""
    w, h = size
    # start with background as float array
    canvas = np.ones((h, w, 4), dtype=np.float32)
    canvas[..., :3] *= np.array(bg, dtype=np.float32) / 255.0
    canvas[..., 3] = 1.0  # alpha channel fully opaque background

    for rct in rects:
        # compute rectangle bounds clipped to canvas
        x0 = clamp(rct.x, 0, w)
        y0 = clamp(rct.y, 0, h)
        x1 = clamp(rct.x + rct.w, 0, w)
        y1 = clamp(rct.y + rct.h, 0, h)
        if x1 <= x0 or y1 <= y0:
            continue
        # normalized color & alpha
        col = np.array([rct.r, rct.g, rct.b], dtype=np.float32) / 255.0
        alpha = float(clamp(rct.a, 0.0, 1.0))
        # blend: new_rgb = src_rgb * src_a + dst_rgb * (1-src_a)
        canvas[y0:y1, x0:x1, :3] = (col * alpha) + (canvas[y0:y1, x0:x1, :3] * (1.0 - alpha))
        # update alpha channel (not strictly necessary for final RGB)
        canvas[y0:y1, x0:x1, 3] = 1.0  # keep opaque final
    # convert to uint8 RGB
    rgb = (canvas[..., :3] * 255.0).clip(0,255).astype(np.uint8)
    return rgb

def mse(a: np.ndarray, b: np.ndarray):
    """Mean squared error between two uint8 RGB arrays."""
    # convert to float32 to avoid overflow
    diff = (a.astype(np.float32) - b.astype(np.float32))
    return float((diff ** 2).mean())

def sample_patch_from_image(img_np, min_w=4, min_h=4, max_w=None, max_h=None):
    h, w, _ = img_np.shape
    if max_w is None: max_w = w // 2
    if max_h is None: max_h = h // 2
    rw = random.randint(min_w, clamp(max_w, min_w, w))
    rh = random.randint(min_h, clamp(max_h, min_h, h))
    x = random.randint(0, w - rw)
    y = random.randint(0, h - rh)
    patch = img_np[y:y+rh, x:x+rw]
    avg_color = tuple(np.mean(patch.reshape(-1,3), axis=0).astype(int))
    return x, y, rw, rh, avg_color

def init_rects_from_image(img_np, n_rects, min_size=4, max_size_frac=0.5):
    h, w, _ = img_np.shape
    rects = []
    for _ in range(n_rects):
        max_w = max( int(w * max_size_frac), min_size )
        max_h = max( int(h * max_size_frac), min_size )
        x, y, rw, rh, avg_color = sample_patch_from_image(img_np, min_w=min_size, min_h=min_size, max_w=max_w, max_h=max_h)
        r,g,b = avg_color
        a = random.uniform(0.35, 1.0)  # start somewhat opaque
        rects.append(Rect(x=x, y=y, w=rw, h=rh, r=r, g=g, b=b, a=a))
    return rects

def mutate_rect(rect: Rect, img_w, img_h, mutation_scales):
    """Return a mutated copy of rect (small random changes)."""
    nr = Rect(**vars(rect))  # make copy
    # mutation_scales: dict with keys for pos, size, color, alpha
    if random.random() < 0.6:
        # position jitter
        dx = int(random.gauss(0, mutation_scales['pos']))
        dy = int(random.gauss(0, mutation_scales['pos']))
        nr.x = clamp(nr.x + dx, -img_w//2, img_w)  # allow partially outside
        nr.y = clamp(nr.y + dy, -img_h//2, img_h)
    if random.random() < 0.5:
        dw = int(random.gauss(0, mutation_scales['size']))
        dh = int(random.gauss(0, mutation_scales['size']))
        nr.w = clamp(nr.w + dw, 1, img_w)
        nr.h = clamp(nr.h + dh, 1, img_h)
    if random.random() < 0.7:
        nr.r = clamp(int(nr.r + int(random.gauss(0, mutation_scales['color']))), 0, 255)
        nr.g = clamp(int(nr.g + int(random.gauss(0, mutation_scales['color']))), 0, 255)
        nr.b = clamp(int(nr.b + int(random.gauss(0, mutation_scales['color']))), 0, 255)
    if random.random() < 0.4:
        nr.a = clamp(nr.a + random.gauss(0, mutation_scales['alpha']), 0.0, 1.0)
    return nr

def optimize_rects(target_img: Image.Image,
                   n_rects=200,
                   iterations=20000,
                   save_every=2000,
                   out_prefix="result",
                   verbose=True):
    # prepare target as resized array (recommend pre-resizing before calling)
    target = target_img.convert("RGB")
    w, h = target.size
    tgt_np = np.array(target)

    # initialize rects by sampling patches
    rects = init_rects_from_image(tgt_np, n_rects=n_rects, min_size=4, max_size_frac=0.35)

    # initial render and score
    canvas_np = render_rects(rects, (w,h))
    best_score = mse(canvas_np, tgt_np)
    if verbose:
        print(f"Initial MSE: {best_score:.2f}")

    mutation_scales = {
        'pos': max(1, int(min(w,h) * 0.02)),     # pixel jitter
        'size': max(1, int(min(w,h) * 0.02)),    # size jitter
        'color': 16,                             # color jitter magnitude (stddev)
        'alpha': 0.15                            # alpha jitter stddev
    }

    for it in range(1, iterations + 1):
        # pick a random rectangle to mutate (could also bias by importance)
        idx = random.randrange(len(rects))
        original = rects[idx]
        candidate = mutate_rect(original, w, h, mutation_scales)

        # evaluate quickly: replace in copy and render
        rects[idx] = candidate
        new_canvas = render_rects(rects, (w,h))
        new_score = mse(new_canvas, tgt_np)

        if new_score < best_score:
            best_score = new_score
            canvas_np = new_canvas
            if verbose and (it % 100 == 0 or it == 1):
                print(f"Iter {it:6d}: improved MSE -> {best_score:.2f}")
        else:
            # revert
            rects[idx] = original

        # occasionally attempt larger mutations by temporarily increasing mutation scales
        if it % (iterations // 4 + 1) == 0:
            # slight annealing-like random bigger attempts
            if random.random() < 0.25:
                big_idx = random.randrange(len(rects))
                big_candidate = mutate_rect(rects[big_idx], w, h, {'pos': mutation_scales['pos']*6, 'size': mutation_scales['size']*6, 'color': mutation_scales['color']*3, 'alpha': mutation_scales['alpha']*2})
                backup = rects[big_idx]
                rects[big_idx] = big_candidate
                test_canvas = render_rects(rects, (w,h))
                test_score = mse(test_canvas, tgt_np)
                if test_score < best_score:
                    best_score = test_score
                    canvas_np = test_canvas
                    if verbose:
                        print(f"Iter {it:6d}: BIG mutation improved -> {best_score:.2f}")
                else:
                    rects[big_idx] = backup

        # save intermediate result
        if save_every and (it % save_every == 0 or it == iterations):
            im = Image.fromarray(canvas_np)
            filename = f"{out_prefix}_iter{it:06d}.png"
            im.save(filename)
            if verbose:
                print(f"Saved {filename} (MSE {best_score:.2f})")

    # return final PIL image and rects
    final_img = Image.fromarray(canvas_np)
    return final_img, rects, best_score

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Approximate an image with rectangles (hill-climb).")
    parser.add_argument("input", help="input image path")
    parser.add_argument("--n", type=int, default=250, help="number of rectangles")
    parser.add_argument("--iters", type=int, default=15000, help="optimization iterations")
    parser.add_argument("--size", type=int, default=256, help="resize max dimension (keeps aspect ratio)")
    parser.add_argument("--out", default="approx", help="output prefix")
    args = parser.parse_args()

    img = Image.open(args.input).convert("RGB")
    # resize for speed while preserving aspect ratio
    max_dim = args.size
    w,h = img.size
    scale = max_dim / max(w,h)
    if scale < 1.0:
        new_size = (int(w*scale), int(h*scale))
        img = img.resize(new_size, Image.LANCZOS)
        print(f"Resized to {new_size} for speed.")
    final_img, rects, score = optimize_rects(img, n_rects=args.n, iterations=args.iters, save_every=max(1,args.iters//10), out_prefix=args.out, verbose=True)
    final_img.save(f"{args.out}_final.png")
    print(f"Done. Final MSE: {score:.2f}. Saved {args.out}_final.png")