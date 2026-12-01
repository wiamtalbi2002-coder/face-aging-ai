import glob
import os
import re
from PIL import Image, ImageDraw

ROOT = "outputs/eval_all"
S = 200
for person in sorted(os.listdir(ROOT)):
    d = f"{ROOT}/{person}"
    ages = sorted(int(re.search(r"(\d+)", os.path.basename(f)).group(1)) for f in glob.glob(f"{d}/real_age_*.jpg"))
    grid = Image.new("RGB", (S * len(ages) + 110, S * 3 + 30), "white")
    draw = ImageDraw.Draw(grid)
    for r, (label, pat) in enumerate([("SAM", "sam_age_{}.jpg"), ("SelfAge", "selfage_age_{}.png"), ("REAL", "real_age_{}.jpg")]):
        draw.text((10, 30 + r * S + S // 2), label, fill="black")
        for c, a in enumerate(ages):
            if r == 0:
                draw.text((110 + c * S + S // 2 - 10, 8), f"age {a}", fill="black")
            grid.paste(Image.open(f"{d}/{pat.format(a)}").convert("RGB").resize((S, S)), (110 + c * S, 30 + r * S))
    grid.save(f"outputs/grid_{person}.jpg")
    print("saved", f"outputs/grid_{person}.jpg")
