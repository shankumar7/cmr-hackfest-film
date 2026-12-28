"""Colour, glow, grain and red titles: the look of the film."""
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
RED = np.float32([38, 28, 214])
def grade(p, seed=0):
    """Black and white with a breath of blue in the dark; signs, banner and seats keep their colour."""
    p = p.astype(np.float32) / 255; h, w = p.shape[:2]; l = p @ np.float32([.114, .587, .299]); c = np.clip((l - .018) * 1.10, 0, 1); c = c + .50 * (c * c * (3 - 2 * c) - c)
    dark = np.clip(1 - c / .42, 0, 1) ** 1.2; out = np.stack([c * (1.03 + .08 * dark) + .008 * dark, c + .004 * dark, c * (.985 - .07 * dark)], -1); chroma = p - l[..., None]; q = np.abs(chroma).max(-1); out += chroma * (1.22 * np.clip((q - .025) / .05, 0, 1))[..., None]
    s = cv2.resize(out, (w // 4, h // 4), interpolation=cv2.INTER_AREA); s = s * np.clip((s.max(-1, keepdims=True) - .68) / .3, 0, 1); g = cv2.GaussianBlur(s, (0, 0), w / 480) * .16 + cv2.GaussianBlur(s, (0, 0), w / 74) * .20; out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(cv2.resize(g, (w, h)), 0, 1))
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32); out *= (1 - .45 * np.clip(x * x * .60 + y * y * .5 - .10, 0, 1) ** 1.2)[..., None]
    n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32), (0, 0), .75 * w / 1920); return np.clip(out + n[..., None] * (.008 + .026 * np.sqrt(np.clip(c, 0, 1)))[..., None], 0, 1) * 255
def title(p, small, large, x, y, size, centre=False):
    h, w = p.shape[:2]; k = w / 1920; F = lambda s: ImageFont.truetype('art/stencil.ttf', int(s * k)); big, little = F(size), F(size * .36); wide = lambda t, f, g: sum(f.getlength(c) + g for c in t) - g; g1, g2 = size * .045 * k, size * .05 * k; W1, W2 = wide(large, big, g1), wide(small, little, g2); X = w * x - (W1 / 2 if centre else 0); Y = h * y
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    def put(t, f, g, x, y):
        for c in t: d.text((x, y), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + g
    put(large, big, g1, X, Y); put(small, little, g2, X + ((W1 - W2) / 2 if centre else 0), Y - size * 1.0 * k); u = size * .73 * k; d.line([X - u * .3, Y + u * .30, X + W1 + u * .6, Y + u * .30], 255, max(2, int(3 * k))); d.line([X + W1 + u * .34, Y - u * .7, X + W1 + u * .34, Y + u * .7], 235, max(1, int(2 * k)))
    m = np.asarray(im, np.float32)[..., None] / 255; s = cv2.GaussianBlur(m[..., 0], (0, 0), 7 * k)[..., None]; return p * (1 - .3 * s) * (1 - m) + RED * m
if __name__ == '__main__':
    p = cv2.resize(cv2.imread(sys.argv[1]), (1920, 1080), interpolation=cv2.INTER_LANCZOS4); p = grade(p); a = sys.argv[3:]
    if a: p = title(p, a[0], a[1], float(a[2]), float(a[3]), float(a[4]), len(a) > 5)
    cv2.imwrite(sys.argv[2], np.clip(p, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
