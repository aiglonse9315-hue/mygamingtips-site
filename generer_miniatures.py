"""Genere des miniatures legères de toutes les images de imageapp/ et assets/.

Usage : python generer_miniatures.py
Sortie : miniatures/ (structure miroir, largeur max 800px)
- images avec transparence -> PNG redimensionne
- autres                    -> JPEG qualite 82, sans métadonnées
But : permettre a ZCode de lire des visuels sans exploser la limite
de 50 Mo par requete (erreurs 413).
"""
import sys
from pathlib import Path
from PIL import Image

RACINE = Path(__file__).parent
SOURCE_DIRS = ["imageapp", "assets"]
SORTIE = RACINE / "miniatures"
EXTS = {".jpg", ".jpeg", ".png", ".webp"}
LARGEUR_MAX = 800
QUALITE_JPEG = 82

def miniature(src: Path, dst: Path) -> tuple[int, int]:
    img = Image.open(src)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA" if "A" in img.mode or "P" in img.mode else "RGB")
    if img.width > LARGEUR_MAX:
        h = round(img.height * LARGEUR_MAX / img.width)
        img = img.resize((LARGEUR_MAX, h), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    # PNG avec canal alpha entierement opaque -> JPEG (3 a 4x plus leger)
    transparence_reelle = False
    if img.mode == "RGBA":
        if img.getchannel("A").getextrema()[0] < 255:
            transparence_reelle = True
        else:
            img = img.convert("RGB")
    if transparence_reelle:
        dst = dst.with_suffix(".png")
        img.save(dst, "PNG", optimize=True)
    else:
        dst = dst.with_suffix(".jpg")
        img.save(dst, "JPEG", quality=QUALITE_JPEG, optimize=True, progressive=True)
    return src.stat().st_size, dst.stat().st_size

def main() -> None:
    total_src = total_dst = n = 0
    for d in SOURCE_DIRS:
        for src in sorted((RACINE / d).rglob("*")):
            if src.suffix.lower() not in EXTS:
                continue
            rel = src.relative_to(RACINE)
            s, t = miniature(src, SORTIE / rel)
            total_src += s
            total_dst += t
            n += 1
            print(f"[{n:3d}] {rel}  {s/1e6:.2f} Mo -> {t/1e3:.0f} Ko")
    print(f"\n{n} images | {total_src/1e6:.1f} Mo -> {total_dst/1e6:.1f} Mo "
          f"({total_dst/total_src*100:.0f} %)")

if __name__ == "__main__":
    sys.exit(main())
