# -*- coding: utf-8 -*-
"""
Le passage par Pixelorama (logiciel libre de pixel art, licence MIT, https://pixelorama.org) pour toutes les
animations du fond de page de la version A+.

Chaque animation est enregistrée comme un projet Pixelorama (.pxo) dans sources-pixelorama/ : un calque par élément
(décor, personnage, effets…), une image par pas d'animation, un tag par état, la cadence du site. On peut l'ouvrir dans
Pixelorama pour la regarder tourner ou la retoucher. Puis c'est Pixelorama lui-même, en ligne de commande, qui fusionne
les calques et exporte les bandes d'images ; on n'assemble ensuite que la planche attendue par le CSS (une rangée par état).

    PIXELORAMA=…\\Pixelorama.exe   (par défaut : .claude/outils/Pixelorama/Pixelorama.exe, version 1.2.4)

Format .pxo (lu dans le code de Pixelorama 1.2.4, src/Classes/Project.gd et src/Autoload/OpenSave.gd) : un zip avec
data.json (projet, calques, images, cellules, tags), mimetype, preview.png, et les pixels bruts RGBA8 de chaque cellule
dans image_data/frames/<image>/layer_<calque> (tous deux comptés à partir de 1).
"""
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

RACINE = Path(__file__).parent
SOURCES = RACINE / "sources-pixelorama"
EXE = Path(os.environ.get("PIXELORAMA", RACINE / ".claude" / "outils" / "Pixelorama" / "Pixelorama.exe"))
COULEURS = ("ff3d7aff", "ffb83dff", "3dd6ffff", "8a2be2ff", "35e81cff", "ff2d95ff", "f0b41cff", "00d8f5ff", "b783f5ff")
VIDE = (0, 0, 0, 0)
_etapes = []


class Couche:
    def __init__(self, l, h, p):
        self.l, self.h, self.p = l, h, p


def etape(nom, toile):
    """Note la toile à la fin d'une étape de peinture : ce que l'étape a peint formera le calque `nom`."""
    _etapes.append((nom, [ligne[:] for ligne in toile.p]))


def couches(toile, dernier):
    """Les calques d'une image peinte : ce que chaque étape notée a changé, puis ce qu'a changé la fin (`dernier`).
    Superposés dans l'ordre, ils redonnent l'image (au palier de transparence près, là où deux voiles se croisent)."""
    etapes, avant, sortie = _etapes + [(dernier, toile.p)], None, []
    _etapes.clear()
    for nom, p in etapes:
        q = p if avant is None else [[c if c != a else VIDE for c, a in zip(l1, l0)] for l1, l0 in zip(p, avant)]
        sortie.append((nom, Couche(toile.l, toile.h, q)))
        avant = p
    return sortie


def octets(toile):
    """Les pixels d'une toile (lignes de tuples RGBA), à plat, comme Godot les range (Image.FORMAT_RGBA8)."""
    return bytes(v for ligne in toile.p for px in ligne for v in px)


def ecrire(nom, l, h, calques, images, etats, fps):
    """Enregistre sources-pixelorama/<nom>.pxo. images[i][c] : la toile du calque c à l'image i (taille l×h) ;
    etats : [(nom de l'état, nombre d'images)] dans l'ordre des images ; fps : la cadence d'une image."""
    SOURCES.mkdir(exist_ok=True)
    taille = f"Vector2i({l}, {h})"
    cel = {"opacity": 1.0, "z_index": 0, "ui_color": "(0, 0, 0, 0)", "offset": "(0, 0)", "image_size": taille, "metadata": {}}
    tags, debut = [], 1
    for i, (etat, n) in enumerate(etats):
        tags.append({"name": etat, "color": COULEURS[i % len(COULEURS)], "from": debut, "to": debut + n - 1})
        debut += n
    assert debut - 1 == len(images), (nom, debut - 1, len(images))
    projet = {
        "pixelorama_version": "v1.2.4-stable", "pxo_version": 8, "size_x": l, "size_y": h, "color_mode": 5,
        "tile_mode_x_basis_x": l, "tile_mode_x_basis_y": 0, "tile_mode_y_basis_x": 0, "tile_mode_y_basis_y": h,
        "layers": [{"name": c, "visible": True, "locked": False, "blend_mode": 0, "clipping_mask": False, "opacity": 1.0,
                    "ui_color": "(0, 0, 0, 0)", "use_cel_image_for_effects": False, "parent": -1, "effects": [],
                    "animated_params": "{}", "type": 0, "new_cels_linked": False, "metadata": {}} for c in calques],
        "next_keyframe_id": 0, "tags": tags, "guides": [], "symmetry_points": [l / 2, h / 2],
        "frames": [{"cels": [dict(cel) for _ in calques], "duration": 1.0, "metadata": {}} for _ in images],
        "current_frame": 0, "current_layer": len(calques) - 1, "brushes": [], "palettes": [], "project_current_palette_name": "",
        "reference_images": [], "tilesets": [], "vanishing_points": [], "fps": fps, "include_blended_images": False,
        "license": "", "user_data": "", "author_display_name": "MyGamingTips", "author_real_name": "", "author_contact": "",
        "author_company": "", "metadata": {},
    }
    chemin = SOURCES / f"{nom}.pxo"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr("data.json", json.dumps(projet))
        z.writestr("mimetype", "application/x-pixelorama")
        for i, cels in enumerate(images):
            assert len(cels) == len(calques), (nom, i)
            for c, toile in enumerate(cels):
                assert (toile.l, toile.h) == (l, h), (nom, i, c)
                z.writestr(f"image_data/frames/{i + 1}/layer_{c + 1}", octets(toile))
    return chemin


def exporter_bande(pxo, debut, fin, sortie):
    """Pixelorama fusionne les calques des images debut..fin (comptées à partir de 1) et les exporte en une bande."""
    if not EXE.exists():
        raise SystemExit(f"Pixelorama introuvable : {EXE} (le télécharger sur https://pixelorama.org, ou PIXELORAMA=…)")
    r = subprocess.run([str(EXE), "--headless", "--quit", "--", str(pxo), "--export", "--spritesheet", "--direction", "0",
                        "--frames", f"{debut}-{fin}", "--output", str(sortie)], capture_output=True, text=True, timeout=600)
    if not Path(sortie).exists():
        raise SystemExit(f"Pixelorama n'a pas exporté {sortie} :\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")


def planche(pxo, etats, sortie):
    """La planche du site : une rangée par état, chacune exportée par Pixelorama ; puis WebP sans perte si demandé."""
    with tempfile.TemporaryDirectory() as tmp:
        bandes, debut = [], 1
        for i, (_, n) in enumerate(etats):
            bande = Path(tmp) / f"etat{i}.png"
            exporter_bande(pxo, debut, debut + n - 1, bande)
            bandes.append(bande)
            debut += n
        entree = sum((["-i", str(b)] for b in bandes), [])
        filtre = ["-filter_complex", f"vstack=inputs={len(bandes)}"] if len(bandes) > 1 else []
        code = (["-c:v", "libwebp", "-lossless", "1", "-compression_level", "6", "-quality", "100"]
                if str(sortie).endswith(".webp") else [])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entree, *filtre, *code, str(sortie)], check=True)
    return sortie


def animation(nom, peindre, etats, fps, sortie, dernier="finitions"):
    """Une animation entière : peindre(e, f) peint l'image f de l'état e en notant ses étapes (etape()) ; on en fait
    le projet sources-pixelorama/<nom>.pxo, puis Pixelorama exporte la planche `sortie` (une rangée par état)."""
    images, noms = [], None
    for e, (_, n) in enumerate(etats):
        for f in range(n):
            cs = couches(peindre(e, f), dernier)
            noms = noms or [c for c, _ in cs]
            assert [c for c, _ in cs] == noms, (nom, e, f, "chaque image doit noter les mêmes étapes")
            images.append([c for _, c in cs])
    l, h = images[0][0].l, images[0][0].h
    pxo = ecrire(nom, l, h, noms, images, etats, fps)
    planche(pxo, etats, sortie)
    print(f"{Path(sortie).name}  {l}x{h}, {len(etats)} etat(s) x {etats[0][1]} images, calques {noms}, "
          f"{Path(sortie).stat().st_size // 1024} Ko ; source {pxo.name} {pxo.stat().st_size // 1024} Ko")
