"""Generate Orca listing artwork from the repository screenshot. Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "docs" / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

def gradient(size, top, bottom):
    image = Image.new("RGB", size)
    draw = ImageDraw.Draw(image)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        color = tuple(round(a * (1 - t) + b * t) for a, b in zip(top, bottom))
        draw.line((0, y, size[0], y), fill=color)
    return image

def rounded_mask(size, radius):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0]-1, size[1]-1), radius, fill=255)
    return mask

# Draw at higher resolution for clean edges at small listing sizes.
s = 1024
icon = gradient((s, s), (43, 49, 83), (20, 24, 44)).convert("RGBA")
icon.putalpha(rounded_mask((s, s), 200))
d = ImageDraw.Draw(icon)
d.rounded_rectangle((190, 234, 714, 645), 54, fill="#6467a9", outline="#a5a9ff", width=20)
d.rounded_rectangle((275, 322, 830, 773), 58, fill="#373c69", outline="#b5b8ff", width=22)
d.rounded_rectangle((318, 365, 786, 728), 30, fill="#252a48")
d.polygon([(476, 440), (476, 651), (660, 545)], fill="#83e4c1")
icon.resize((256, 256), Image.Resampling.LANCZOS).save(MEDIA / "icon.png", optimize=True)

# The cover uses the existing in-product screenshot.
cover = gradient((1600, 1000), (38, 43, 75), (15, 19, 34)).convert("RGBA")
d = ImageDraw.Draw(cover)
def font(size, bold=False):
    paths = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)

small_icon = icon.resize((80, 80), Image.Resampling.LANCZOS)
cover.alpha_composite(small_icon, (92, 50))
d.text((194, 47), "Compose Preview", font=font(46, True), fill="#f2f1ff")
d.text((196, 105), "Browse and render Jetpack Compose previews in Orca", font=font(25), fill="#b9bfdf")
shot = Image.open(ROOT / "docs/screenshot/compose-preview.jpeg").convert("RGB")
shot.thumbnail((1416, 774), Image.Resampling.LANCZOS)
x, y = (1600-shot.width)//2, 180
shadow = Image.new("RGBA", cover.size)
ImageDraw.Draw(shadow).rounded_rectangle((x-5, y+8, x+shot.width+5, y+shot.height+15), 18, fill=(0, 0, 0, 180))
cover = Image.alpha_composite(cover, shadow.filter(ImageFilter.GaussianBlur(16)))
cover.paste(shot, (x, y), rounded_mask(shot.size, 14))
cover.convert("RGB").save(MEDIA / "cover.jpg", quality=88, optimize=True)
