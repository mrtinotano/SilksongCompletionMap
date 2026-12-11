"""Social preview image (web/img/og.png, 1200x630): the extracted map, a row of item icons and the title."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

W = os.path.join(os.path.dirname(__file__), "..", "web", "img")
m = Image.open(os.path.join(W, "map.webp")).convert("RGBA")
m.thumbnail((1500, 1500))
bg = Image.new("RGBA", (1200, 630), (20, 16, 18, 255))
bg.alpha_composite(ImageEnhance.Brightness(m).enhance(0.55), ((1200 - m.width) // 2, (630 - m.height) // 2))
d = ImageDraw.Draw(bg)
d.rectangle((0, 380, 1200, 630), fill=(10, 8, 9, 215))
font = lambda n, s: ImageFont.truetype(os.path.join(os.environ["WINDIR"], "Fonts", n), s)
d.text((60, 400), "Silksong 100% Map", font=font("georgiab.ttf", 78), fill=(243, 234, 216))
d.text((1140, 570), "+ Sea of Sorrow DLC", font=font("georgiab.ttf", 44), fill=(201, 164, 107), anchor="rs")  # right of the icon row
d.text((62, 495), "Interactive map · every collectible · in-game icons · 11 languages · in-game mod",
       font=font("segoeui.ttf", 30), fill=(200, 188, 180))
for k, n in enumerate(["Heart Piece", "Silk Spool", "pin_flea", "Silk Spear", "Hunter_v3", "Weaver Totem Witch", "Silk Heart", "Abyss Map"]):
    ic = Image.open(os.path.join(W, "icons", n + ".png")).convert("RGBA"); ic.thumbnail((56, 56))
    bg.alpha_composite(ic, (62 + k * 70, 558 - ic.height // 2 + 10))
bg.convert("RGB").save(os.path.join(W, "og.png"), optimize=True)
