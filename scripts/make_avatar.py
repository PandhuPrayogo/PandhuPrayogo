"""Generate a designer-grade vibrant mesh-gradient GitHub profile avatar."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(r"c:\Users\ADMIN\Documents\AIEngineering")
SRC_PHOTO = ROOT / "cv_assets" / "profile_photo_0.jpg"
OUT_DIR = ROOT / "PandhuPrayogo" / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
AVATAR_OUT = OUT_DIR / "avatar_github.png"


def make_vibrant_mesh_bg(size: int = 1024) -> np.ndarray:
    """Create an organic emerald/lime/deep-teal grainy mesh gradient inspired by image2.jpg."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / float(size)

    # Base deep emerald-teal
    bg = np.zeros((size, size, 3), dtype=np.float32)
    bg[..., 0] = 10.0   # R
    bg[..., 1] = 88.0   # G
    bg[..., 2] = 66.0   # B

    # Smooth radial color blobs for organic aurora/mesh flow
    blobs = [
        # (cx, cy, sx, sy, color_rgb, strength)
        (0.18, 0.22, 0.48, 0.42, (13, 148, 106), 0.95),   # vivid emerald top-left
        (0.82, 0.20, 0.45, 0.40, (132, 204, 22), 0.88),   # vibrant lime highlight top-right
        (0.55, 0.48, 0.52, 0.45, (34, 197, 94), 0.85),    # bright spring green center
        (0.15, 0.85, 0.46, 0.42, (6, 78, 59), 0.95),      # deep forest anchor bottom-left
        (0.85, 0.82, 0.48, 0.45, (16, 185, 129), 0.82),   # luminous mint-emerald bottom-right
        (0.45, 0.15, 0.35, 0.30, (190, 242, 100), 0.42),  # soft lime glow upper-center
    ]

    for cx, cy, sx, sy, col, strength in blobs:
        dx = (x - cx) / sx
        dy = (y - cy) / sy
        w = np.exp(-0.5 * (dx * dx + dy * dy)) * strength
        w = w[..., None]
        col_arr = np.array(col, dtype=np.float32)[None, None, :]
        bg = bg * (1.0 - w) + col_arr * w

    # Subtle diagonal wave modulation for designer fluid flow
    wave = 0.5 + 0.5 * np.sin((x * 3.2 + y * 2.1) * np.pi)
    bg = bg * (0.94 + 0.10 * wave[..., None])

    # Fine photographic film grain (tactile, designer feel like image2.jpg)
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 5.5, size=(size, size, 1)).astype(np.float32)
    bg = np.clip(bg + grain, 0, 255).astype(np.uint8)
    return bg


def extract_clean_portrait(src_path: Path) -> Image.Image:
    """Remove pure-black studio backdrop while preserving hair and face cleanly."""
    bgr = cv2.imread(str(src_path))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]

    # Background is pure black (0,0,0) from alpha-flattened cutout; keep threshold ultra-tight
    max_ch = np.max(rgb, axis=2)
    is_pure_black = (max_ch <= 10).astype(np.uint8) * 255

    # Only treat pure-black regions connected to the outer border as background
    num_bg, bg_labels = cv2.connectedComponents(is_pure_black, connectivity=4)
    border_ids = set(bg_labels[0, :].tolist()) | set(bg_labels[-1, :].tolist()) | set(bg_labels[:, 0].tolist()) | set(bg_labels[:, -1].tolist())
    border_ids.discard(0)
    bg_mask = np.isin(bg_labels, list(border_ids)).astype(np.uint8) * 255

    fg_mask = 255 - bg_mask

    # Keep only the largest foreground component (the person) and fill any tiny internal holes
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask, connectivity=8)
    if num_labels > 1:
        largest = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
        fg_mask = np.where(labels == largest, 255, 0).astype(np.uint8)

    # Close tiny edge notches on hair/shirt, then cleanly erode 3px to eliminate JPEG fringe specks
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    fg_closed = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, k_close, iterations=1)
    k_erode = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg_eroded = cv2.erode(fg_closed, k_erode, iterations=3)
    fg_smooth = cv2.GaussianBlur(fg_eroded, (7, 7), 1.5)

    rgba = np.dstack([rgb, fg_smooth])
    pil_fg = Image.fromarray(rgba, mode="RGBA")

    # Gentle studio color polish on portrait (crisp contrast & natural warmth)
    rgb_img = pil_fg.convert("RGB")
    rgb_img = ImageEnhance.Contrast(rgb_img).enhance(1.07)
    rgb_img = ImageEnhance.Color(rgb_img).enhance(1.06)
    rgb_img = ImageEnhance.Sharpness(rgb_img).enhance(1.12)

    polished = rgb_img.convert("RGBA")
    polished.putalpha(pil_fg.split()[3])
    return polished


def compose_avatar(size: int = 1024) -> None:
    bg_arr = make_vibrant_mesh_bg(size)
    canvas = Image.fromarray(bg_arr, mode="RGB").convert("RGBA")

    fg = extract_clean_portrait(SRC_PHOTO)

    # Trim empty transparent margins on top/sides while anchoring bottom cleanly
    bbox = fg.getbbox()
    if bbox:
        fg = fg.crop(bbox)

    # Scale so shoulders extend edge-to-edge while keeping full head & hair comfortably inside the GitHub circle
    scale = (size * 1.02) / fg.width
    target_w = int(fg.width * scale)
    target_h = int(fg.height * scale)
    fg_resized = fg.resize((target_w, target_h), Image.Resampling.LANCZOS)

    paste_x = (size - target_w) // 2
    paste_y = int(size * 0.10)

    # Subtle directional elevation shadow behind subject (R-12: separates subject from vibrant backdrop)
    alpha = fg_resized.split()[3]
    shadow_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dark_sil = Image.new("RGBA", fg_resized.size, (4, 42, 32, 105))
    dark_sil.putalpha(alpha.point(lambda a: int(a * 0.36)))
    shadow_layer.paste(dark_sil, (paste_x + 10, paste_y + 16), dark_sil)
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=22))

    canvas = Image.alpha_composite(canvas, shadow_layer)

    # Paste portrait cleanly
    fg_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fg_layer.paste(fg_resized, (paste_x, paste_y), fg_resized)
    canvas = Image.alpha_composite(canvas, fg_layer)

    # Save crisp 1024x1024 PNG (GitHub automatically applies circular mask)
    final_rgb = canvas.convert("RGB")
    final_rgb.save(AVATAR_OUT, format="PNG", optimize=True)
    print(f"Saved avatar: {AVATAR_OUT} ({AVATAR_OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    compose_avatar(1024)
