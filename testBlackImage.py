from PIL import Image, ImageDraw
from getGifFrames import *
import numpy as np


def find_max_black_rectangle_biased(np_img, used, width_bias=1.5):
    """
    Find the largest rectangle not yet covered in np_img,
    biased to prefer wider rectangles.
    """
    h, w = np_img.shape
    best_score = -1
    best_rect = None

    for y0 in range(h):
        for x0 in range(w):
            if np_img[y0, x0] != 0 or used[y0, x0]:
                continue

            # Determine maximum width
            max_w = 0
            for x1 in range(x0, w):
                if np_img[y0, x1] != 0 or used[y0, x1]:
                    break
                max_w += 1

            # Determine maximum height for this width
            max_h = 0
            for y1 in range(y0, h):
                if np.any(np_img[y1, x0:x0+max_w] != 0) or np.any(used[y1, x0:x0+max_w]):
                    break
                max_h += 1

            area = max_w * max_h
            # biased score: favors width
            score = area + width_bias * max_w - max_h

            if score > best_score:
                best_score = score
                best_rect = (x0, y0, max_w, max_h)

    return best_rect

def n_variable_rectangles_wide(image_path, N=50, width_bias=1.5):
    """
    Approximate a black-and-white image with N rectangles of varying sizes,
    biased to be wider for low N.
    """
    # Load and binarize image
    #img = Image.open(image_path).convert("L").resize((256, 256))
    img = image_path.convert("L").resize((256, 256))
    w, h = img.size
    np_img = np.array(img)
    np_img = np.where(np_img < 128, 0, 255)  # 0 = black, 255 = white

    used = np.zeros_like(np_img, dtype=np.uint8)
    rectangles = []

    for i in range(N):
        rect = find_max_black_rectangle_biased(np_img, used, width_bias=width_bias)
        if rect is None:
            print(f"All black pixels covered after {i} rectangles")
            break
        x, y, rw, rh = rect
        rectangles.append(rect)
        used[y:y+rh, x:x+rw] = 1
        print(f"Rectangle {i+1}/{N}: ({x}, {y}, {rw}, {rh}) covers {rw*rh} pixels")
    # Render final image
    canvas = Image.new("L", (w, h), 255)
    draw = ImageDraw.Draw(canvas)
    for x, y, rw, rh in rectangles:
        draw.rectangle([x, y, x+rw-1, y+rh-1], fill=0)

    return canvas, rectangles

# -------------------
frames = getFrames("running-stickman.gif")
# Example usage
# Adjust N for number of rectangles and width_bias to control style
#output_img, rects = n_variable_rectangles_wide("test.jpg", N=20, width_bias=2.0)
frame_rects = []
for frame in frames:
    output_img, rects = n_variable_rectangles_wide(frame, N=30, width_bias=2.0)
    print(rects)
    #output_img.show()
    frame_rects.append(rects)
    #output_img.save("shape_wide_rectangles.png")
with open("gifRects.csv", 'w') as f:
    for frame in frame_rects:
        for rect in frame:
            f.write(str(rect)+"\n")
        f.write("---\n")