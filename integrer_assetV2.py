# -*- coding: utf-8 -*-
"""
Intègre les captures de assetV2/ (interface de décembre 2026 : Guide / Patch /
MoD / Liens) dans le site : une copie WebP par capture, sous le nom attendu
par js/mobile-i18n.js, js/windows-i18n.js et js/promo.js.

    python integrer_assetV2.py

- Sources : assetV2/telephone/<écran> <LANG>.jpg et assetV2/windows/<écran> <LANG>.jpg
  (12 langues). assetV2/ est gitignoré : seules les .webp sont versionnées.
- WebP qualité 85, dimensions d'origine (même réglage que compresser_images_web.py).
- Nécessite ffmpeg dans le PATH (Pillow n'est pas installé sur ce poste).
- Non utilisées : « profil langue » (aucun emplacement dans la page) et windows/01.jpg.
- Démo vidéo : « devantvideo » montre l'app ENTIÈRE avec la vidéo devant. On n'en garde que
  la fenêtre du lecteur (RECADRAGE), sinon la démo affichait « un menu dans le menu ».
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).parent
SRC = RACINE / "assetV2"
DST = RACINE / "assets" / "screenshots"
LANGUES = ["AR", "DE", "EN", "ES", "FR", "HI", "IT", "JA", "KO", "PT", "RU", "ZH"]

# source (avec {L} = langue) -> destinations sous assets/screenshots/
TABLE = {
    "telephone/accueil nuit {L}.jpg": ["mobile-i18n/home-{L}.webp", "mobile-i18n/daynight/night-{L}.webp",
                                       "promo/promo-screen-{L}.webp"],
    "telephone/accueil jour {L}.jpg": ["mobile-i18n/daynight/day-{L}.webp"],
    "telephone/mesjeux {L}.jpg": ["mobile-i18n/mygames-{L}.webp"],
    "telephone/playlist categorie {L}.jpg": ["mobile-i18n/playlist-genre-{L}.webp"],
    "telephone/playlist jeu {L}.jpg": ["mobile-i18n/playlist-game-{L}.webp"],
    "telephone/plus {L}.jpg": ["mobile-i18n/abo-{L}.webp"],
    "telephone/profil haut {L}.jpg": ["mobile-i18n/profile-{L}.webp"],
    "telephone/profil contributeurs {L}.jpg": ["mobile-i18n/contributors-{L}.webp"],
    "windows/acceuil {L}.jpg": ["windows-i18n/home-{L}.webp"],
    "windows/mesjeux {L}.jpg": ["windows-i18n/mygames-{L}.webp"],
    "windows/playlist jeu {L}.jpg": ["windows-i18n/playlist-game-{L}.webp"],
    "windows/playlist genre {L}.jpg": ["windows-i18n/playlist-genre-{L}.webp"],
    "windows/configuration {L}.jpg": ["windows-i18n/configuration-{L}.webp"],
    "windows/fondvideo{L}.jpg": ["windows-i18n/overlay-bg-{L}.webp"],
    "windows/devantvideo{L}.jpg": ["windows-i18n/overlay-player-{L}.webp"],
}

# Fenêtre du lecteur dans « devantvideo » (1132×1000) : 940×612 à partir de (22, 22).
RECADRAGE = {"windows/devantvideo{L}.jpg": "crop=iw*0.83:ih*0.612:iw*0.0195:ih*0.022"}
# Captures « devantvideo » à ne pas utiliser, remplacées par celle d'une autre langue (le lecteur
# ne contient aucun texte traduit) : AR et HI n'ont pas le même cadrage, et le client n'aime
# pas la capture FR (à refaire). Retirer une ligne quand la capture est refaite au bon cadrage.
SOURCE_DE_REMPLACEMENT = {("windows/devantvideo{L}.jpg", "AR"): "EN", ("windows/devantvideo{L}.jpg", "HI"): "EN",
                          ("windows/devantvideo{L}.jpg", "FR"): "EN"}


def convertit(tache):
    source, cible, filtre = tache
    cible.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), *(["-vf", filtre] if filtre else []), "-c:v", "libwebp",
                        "-quality", "85", "-compression_level", "6", str(cible)], capture_output=True, text=True)
    assert r.returncode == 0 and cible.stat().st_size > 0, f"échec {source} : {r.stderr}"
    return source.stat().st_size, cible.stat().st_size


def main():
    taches = []
    for modele, cibles in TABLE.items():
        for langue in LANGUES:
            source = SRC / modele.format(L=SOURCE_DE_REMPLACEMENT.get((modele, langue), langue))
            assert source.exists(), f"capture manquante : {source}"
            taches += [(source, DST / c.format(L=langue), RECADRAGE.get(modele)) for c in cibles]
    with ThreadPoolExecutor(8) as pool:
        tailles = list(pool.map(convertit, taches))
    avant, apres = sum(t[0] for t in tailles), sum(t[1] for t in tailles)
    print(f"{len(taches)} WebP écrites ({avant / 1e6:.1f} Mo de sources -> {apres / 1e6:.1f} Mo)")


if __name__ == "__main__":
    sys.exit(main())
