"""Génère assets/banner.webp (1280x640), sans texte : barres de distribution et cartes."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from blackjack_proba import dealer_distribution  # noqa: E402

W, H, S = 1280, 640, 2
BG, G, R, Y = "#F6F2E8", "#1F6F50", "#B5452B", "#D9A62E"
img = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(img)
sc = lambda *v: [x * S for x in v]

# cartes inclinées en arrière-plan
for i, (col, ang) in enumerate(((Y, -14), (R, -4), (G, 8))):
    card = Image.new("RGBA", (220 * S, 310 * S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle(sc(0, 0, 219, 309), radius=28 * S, fill=col + "26", outline=col, width=4 * S)
    cd.ellipse(sc(85, 130, 135, 180), fill=col + "55")
    card = card.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.paste(card, (int((790 + i * 105) * S), int((150 + i * 30) * S)), card)

# histogramme réel : croupier avec un 6 visible (S17, six jeux)
dist = dealer_distribution(6, 6)
vals = [dist[k] for k in ("17", "18", "19", "20", "21", "bust")]
cols = [G, G, G, G, Y, R]
base, bw, gap, x0 = 560, 84, 24, 90
for i, (v, c) in enumerate(zip(vals, cols)):
    h = int(v * 1150)
    d.rounded_rectangle(sc(x0 + i * (bw + gap), base - h, x0 + i * (bw + gap) + bw, base),
                        radius=12 * S, fill=c)
d.rectangle(sc(70, base + 8, 760, base + 14), fill="#2B2B2B")
img = img.resize((W, H), Image.LANCZOS)
Path(__file__).resolve().parent.parent.joinpath("assets").mkdir(exist_ok=True)
img.save(Path(__file__).resolve().parent.parent / "assets" / "banner.webp", quality=88)
