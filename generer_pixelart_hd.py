# -*- coding: utf-8 -*-
"""
Pixel art HAUTE DÉFINITION du fond de page (essai « A+ », ?variante=d) : les mêmes scènes que
generer_pixelart.py, peintes 3 fois plus fin et enrichies, dans assets/pixel-hd/.

    python generer_pixelart_hd.py

Ce script réutilise les couleurs, les personnages et l'écriture PNG de generer_pixelart.py
(inchangé : c'est la version A sauvegardée). Il remplace sa toile par ToileHD, dont chaque
pixel logique vaut E×E pixels réels : courbes, tramage, contours et reflets gagnent en finesse.
Puis il ajoute ce que la basse définition ne pouvait pas montrer : lignes de balayage et lueur
des écrans, plafond de salle d'arcade (poutre, lyres, enseignes, tableau des records), joueurs et
spectateur peints au pixel réel, néon sous les voitures, projecteur de l'hélicoptère, soucoupe et
son rayon, nuages, astéroïdes. Dessins originaux.
Le final de la page (le joueur bloqué qui trouve l'astuce) est peint à part : generer_final.py ; les cinq sprites qui
traversent la page (créatures, fusée, voitures, hélicoptère, avions), repeints au pixel réel : generer_sprites_hd.py.
Toutes les planches passent par Pixelorama (pixelorama.py) : projets .pxo à calques dans sources-pixelorama/, puis
export par Pixelorama lui-même, en WebP sans perte.
"""
import math
from pathlib import Path

import generer_pixelart as g
import generer_sprites_hd as S                         # à importer avant que g.Toile soit remplacée plus bas
from generer_final import dedans, modeler, ovale, rampe_hs, rect_v, selout, volume
import pixelorama as P
from generer_pixelart import (BLANC, BLEU, BRUN, CYAN, JEAN, LUMIERE, MAGENTA, METAL, NUIT, PEAU, ROUX, VERT, VIOLET,
                              alpha, hexa, melange, rampe)

E = 3                                                  # pixels réels par pixel logique
SORTIE = Path(__file__).parent / "assets" / "pixel-hd"


Toile = g.Toile                                        # la toile d'origine, avant qu'on la remplace plus bas


class ToileHD(Toile):
    """Même interface que Toile, en coordonnées logiques, mais tout est tracé au pixel réel."""

    def __init__(self, l, h):
        super().__init__(l * E, h * E)

    def brut(self, X, Y, c):
        Toile.pt(self, X, Y, c)

    def pt(self, x, y, c):                             # un « gros pixel » : E×E
        X, Y = int(round(x * E)), int(round(y * E))
        for j in range(E):
            for i in range(E):
                self.brut(X + i, Y + j, c)

    def fin(self, x, y, c):                            # un pixel réel
        self.brut(x * E, y * E, c)

    def zone(self, x0, y0, x1, y1, teinte):
        """`teinte(x, y, X, Y)` : couleur (ou None) de chaque pixel réel du rectangle logique."""
        for Y in range(int(y0 * E), int(y1 * E) + 1):
            for X in range(int(x0 * E), int(x1 * E) + 1):
                c = teinte((X - (E - 1) / 2) / E, (Y - (E - 1) / 2) / E, X, Y)
                if c:
                    self.brut(X, Y, c)

    def rect(self, x, y, l, h, c):
        for Y in range(int(round(y * E)), int(round((y + h) * E))):
            for X in range(int(round(x * E)), int(round((x + l) * E))):
                self.brut(X, Y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        self.zone(cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1,
                  lambda x, y, X, Y: c if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 else None)

    def sphere(self, cx, cy, rx, ry, r, seuils=(-.55, -.12, .3, .68)):
        def teinte(x, y, X, Y):
            nx, ny = (x - cx) / rx, (y - cy) / ry
            if nx * nx + ny * ny > 1:
                return None
            return r[sum(-(nx * .62 + ny * .74) + (((X + Y) % 2) - .5) * .13 > s for s in seuils)]
        self.zone(cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1, teinte)

    def trait(self, x0, y0, x1, y1, c, ep=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * E) + 1
        for i in range(n + 1):
            X, Y = round((x0 + (x1 - x0) * i / n) * E), round((y0 + (y1 - y0) * i / n) * E)
            for j in range(ep * E):
                for k in range(ep * E):
                    self.brut(X + k, Y + j, c)

    def filet(self, x0, y0, x1, y1, c):                # trait d'un seul pixel réel
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * E) + 1
        for i in range(n + 1):
            self.brut((x0 + (x1 - x0) * i / n) * E, (y0 + (y1 - y0) * i / n) * E, c)

    def poly(self, pts, teinte):
        ys = [p[1] for p in pts]
        for Y in range(int(min(ys) * E), int((max(ys) + 1) * E)):
            y = (Y - (E - 1) / 2) / E
            xs = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])
                        if (y0 <= y < y1) or (y1 <= y < y0))
            for a, b in zip(xs[::2], xs[1::2]):
                for X in range(int(round(a * E)), int(round((b + 1) * E))):
                    self.brut(X, Y, teinte((X - (E - 1) / 2) / E, y))

    def bloc(self, x, y, l, h, r):
        """Panneau modelé au pixel réel (volume() de generer_final) : coins arrondis, arêtes en relief, lumière d'en
        haut à gauche, transitions tramées. Toutes les caisses des salles en profitent (bornes, frontons, pupitres,
        monnayeurs, pince, borne de danse, enceintes, marchepied)."""
        X0, Y0, X1, Y1 = round(x * E), round(y * E), round((x + l) * E) - 1, round((y + h) * E) - 1
        biseau = max(1.5, min(5.0, min(X1 - X0, Y1 - Y0) * .16))
        volume(self, *rect_v(X0, Y0, X1, Y1, min(3, biseau)), r, biseau, 10, pt=self.brut)

    def reflet(self, sol, rangs, f):
        S, R = sol * E, rangs * E
        for k in range(R):
            source, dec = S - 1 - k * 2, round(math.sin((k / E + f) * 1.3) * 1.6)
            if source < 0:
                break
            for X in range(self.l):
                s = self.p[source][X]
                if s[3] > 120:
                    self.brut(X + dec, S + k, alpha(s, round(110 * (1 - k / R))))

    def halo(self, cx, cy, r, c, force):
        """Lueur : l'opacité retombe en douceur du centre vers le bord."""
        def teinte(x, y, X, Y):
            d = math.hypot(x - cx, y - cy) / r
            return alpha(c, round(force * (1 - d) ** 2)) if d < 1 else None
        self.zone(cx - r, cy - r, cx + r, cy + r, teinte)

    def balayage(self, x, y, l, h):                    # lignes de balayage d'un écran cathodique
        for Y in range(round(y * E), round((y + h) * E)):
            if Y % 2:
                for X in range(round(x * E), round((x + l) * E)):
                    self.brut(X, Y, alpha(NUIT, 74))

    def eclat(self, cx, cy, taille, c=LUMIERE):        # étoile à 4 branches : un reflet qui accroche
        self.filet(cx - taille, cy, cx + taille, cy, c); self.filet(cx, cy - taille, cx, cy + taille, c)
        self.fin(cx, cy, LUMIERE)

    def coller(self, source, x, y):
        for Y, ligne in enumerate(source.p):
            for X, c in enumerate(ligne):
                if c[3]:
                    self.brut(X + x * E, Y + y * E, c)


g.Toile = ToileHD      # les scènes entières de generer_pixelart (hélico, vaisseau) se peignent en HD


# ---------------------------------------------------------------- salle d'arcade
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
POLICE = {   # 3×5 (N : 4 de large), une chaîne par ligne
    "0": ("111", "101", "101", "101", "111"), "1": ("010", "110", "010", "010", "111"), "2": ("111", "001", "111", "100", "111"),
    "3": ("111", "001", "011", "001", "111"), "4": ("101", "101", "111", "001", "001"), "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"), "7": ("111", "001", "010", "010", "010"), "8": ("111", "101", "111", "101", "111"),
    "9": ("111", "101", "111", "001", "111"), "C": ("111", "100", "100", "100", "111"), "E": ("111", "100", "110", "100", "111"),
    "H": ("101", "101", "111", "101", "101"), "I": ("111", "010", "010", "010", "111"), "N": ("1001", "1101", "1011", "1001", "1001"),
    "O": ("111", "101", "101", "101", "111"), "R": ("110", "101", "110", "101", "101"), "S": ("111", "100", "111", "001", "111"),
    "T": ("111", "010", "010", "010", "010"), "-": ("000", "000", "111", "000", "000"), " ": ("0",) * 5,
    "A": ("010", "101", "111", "101", "101"), "D": ("110", "101", "101", "101", "110"), "P": ("110", "101", "110", "100", "100"),
    "Z": ("111", "001", "010", "100", "111"),
}


def ton(r, v, X, Y):
    """Teinte d'une rampe pour une clarté v (0 sombre, 1 clair), tramée à la main (matrice de Bayer)."""
    return r[max(0, min(len(r) - 1, int(v * (len(r) - 1) + (BAYER[Y % 4][X % 4] + .5) / 16)))]


def texte(t, cx, y, s, c, plein=False):
    """Texte en diodes (un point de 2×2 pixels réels par pixel logique, 3×3 si `plein` : un tube), centré sur cx."""
    glyphes = [POLICE[ch] for ch in s]
    l, x = sum(len(gl[0]) + 1 for gl in glyphes) - 1, 0
    for gl in glyphes:
        for j, ligne in enumerate(gl):
            for i, b in enumerate(ligne):
                if b == "1":
                    X, Y = round((cx - l / 2 + x + i) * E), round((y + j) * E)
                    for dx in range(E if plein else 2):
                        for dy in range(E if plein else 2):
                            t.brut(X + dx, Y + dy, c)
        x += len(gl[0]) + 1


def membre(t, a, b, r0, r1, r):
    """Bras ou jambe : un fuseau arrondi de a à b, épais de r0 puis r1, éclairé d'en haut à gauche."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    n2, m = dx * dx + dy * dy or 1, max(r0, r1) + 1

    def teinte(x, y, X, Y):
        k = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / n2))
        ex, ey, rr = x - ax - dx * k, y - ay - dy * k, r0 + (r1 - r0) * k
        return ton(r, .56 - .5 * (ex * .62 + ey * .78) / rr, X, Y) if math.hypot(ex, ey) <= rr else None
    t.zone(min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m, teinte)


def poutre(t):
    """La poutre d'éclairage du plafond : deux longerons et leur treillis."""
    for y in (.6, 3.4):
        t.rect(0, y, 160, .67, METAL[3]); t.rect(0, y + .67, 160, .34, METAL[0])
    for k in range(0, 160, 4):
        t.filet(k, 1.6, k + 2, 3.4, METAL[2]); t.filet(k + 2, 3.4, k + 4, 1.6, METAL[2])


def projecteur(t, cx, r):
    """Lyre accrochée à la poutre : un cône de lumière teintée tombe sur le fronton de sa borne."""
    def cone(x, y, X, Y):
        d, demi = y - 8, 1.4 + (y - 8) * .5
        if not 0 < d < 20 or abs(x - cx) > demi:
            return None
        return alpha(melange(LUMIERE, r[3], .4), round(64 * (1 - d / 20) * (1 - abs(x - cx) / demi) ** .5))
    t.zone(cx - 12, 8, cx + 12, 28, cone)
    t.filet(cx - 2.7, 4, cx - 2.7, 6.6, METAL[2]); t.filet(cx + 2.7, 4, cx + 2.7, 6.6, METAL[2])        # étrier
    t.bloc(cx - 2.2, 4.4, 4.4, 3.6, METAL); t.rect(cx - 1.6, 5.2, 3.2, .34, METAL[0])                # lanterne, ses ailettes
    t.halo(cx, 8.4, 5, r[3], 150); t.ellipse(cx, 8, 2, .7, LUMIERE)


def manette(t, cx, cy):
    """Enseigne au néon pendue à la poutre : une manette, son tube, son cœur blanc, son halo."""
    pts = [(cx - 9, cy + 5), (cx - 10, cy - 2), (cx - 6, cy - 5), (cx + 6, cy - 5), (cx + 10, cy - 2), (cx + 9, cy + 5), (cx + 4, cy + 1), (cx - 4, cy + 1), (cx - 9, cy + 5)]
    t.filet(cx - 5, 4, cx - 5, cy - 5, METAL[1]); t.filet(cx + 5, 4, cx + 5, cy - 5, METAL[1])
    t.halo(cx, cy, 15, VERT[3], 96)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t.trait(x0, y0, x1, y1, VERT[3]); t.filet(x0 + .34, y0 + .34, x1 + .34, y1 + .34, LUMIERE)
    t.filet(cx - 7, cy - 2, cx - 4, cy - 2, LUMIERE); t.filet(cx - 5.5, cy - 3.5, cx - 5.5, cy - .5, LUMIERE)
    t.ellipse(cx + 5, cy - 3, .8, .8, LUMIERE); t.ellipse(cx + 7, cy - 1, .8, .8, LUMIERE)


def panneau(t, cx, y, l, h, r):
    """Caisson sombre cerclé d'un tube au néon, pendu à la poutre par deux tiges."""
    t.filet(cx - l / 3, 4, cx - l / 3, y, METAL[1]); t.filet(cx + l / 3, 4, cx + l / 3, y, METAL[1])
    t.halo(cx, y + h / 2, l * .62, r[3], 70)
    t.rect(cx - l / 2, y, l, h, r[3]); t.rect(cx - l / 2 + .34, y + .34, l - .67, h - .67, LUMIERE)
    t.rect(cx - l / 2 + .67, y + .67, l - 1.34, h - 1.34, r[2]); t.rect(cx - l / 2 + 1, y + 1, l - 2, h - 2, NUIT)


def records(t, cx, f):
    """Tableau des records en diodes : le score du joueur grimpe à chaque image."""
    panneau(t, cx, 8, 35, 14.6, CYAN)
    texte(t, cx, 10.2, "HI-SCORE", CYAN[4])
    texte(t, cx, 16.2, f"{99460 + f * 70:07d}", MAGENTA[4])


def pieces(t, cx, f):
    """« INSERT COIN », l'appel de toutes les salles d'arcade : il s'éteint un instant à chaque tour."""
    panneau(t, cx, 9, 47, 8.6, MAGENTA)
    texte(t, cx, 10.8, "INSERT COIN", MAGENTA[4] if f % 8 < 6 else MAGENTA[1])


TENUES = (   # haut, manches, pantalon, cheveux, talon des baskets
    (VERT, VERT, JEAN, BRUN, MAGENTA),
    (MAGENTA, BLANC, rampe("#2A2238"), ROUX, CYAN),
    (CYAN, CYAN, rampe("#5B7FC4"), rampe("#2A2238"), VIOLET),
)


def joueur(t, i, cx, sol, f, manche, bouton, taille):
    """Vu de dos, devant sa borne, peint au pixel réel. 0 : sweat à capuche et casque audio ; 1 : blouson universitaire
    et casquette à l'envers ; 2 : blouson à bande réfléchissante, petit sac à dos, queue de cheval. Le buste se balance,
    la main gauche tient le manche (qui bouge), l'index droit tape sur un bouton. L'écran, devant lui, le cerne de cyan."""
    haut, manches, bas, tifs, talon = TENUES[i]
    b = [0, 0, 1, 1, 0, 0, -1, -1][f % 8] * .67
    y = sol - 38 - taille                                                 # plus grand que dans A : les mains arrivent au pupitre
    ty, by = y + 8.8, y + 21 + taille                                     # épaules, ourlet
    g.ombre_sol(t, cx, sol, 9)

    for s in (-1, 1):                                                     # jambes : plis du genou, couture, poches
        lx = cx + s * 2.5
        membre(t, (lx + b * .3, by - 1), (lx + s * .3, sol - 2.6), 2.6, 2.1, bas)
        kn = (by + sol) / 2
        for k in (-.6, .4):
            t.filet(lx - 1.4, kn + k, lx + 1.2, kn + k + .3, bas[0])
        t.filet(lx + s * 2.1, by + 1, lx + s * 2.3, sol - 3, BLANC[3] if i == 1 else bas[3])
        if i != 1:
            t.filet(lx - 1.3, by + .4, lx + 1.3, by + .4, alpha(ROUX[3], 170)); t.filet(lx - 1.3, by + .4, lx - 1.1, by + 3, alpha(ROUX[3], 150))
            t.filet(lx + 1.3, by + .4, lx + 1.1, by + 3, alpha(ROUX[3], 150))
        t.rect(lx - 2.3 + s * .3, sol - 3.4, 4.6, .5, bas[1])             # ourlet sur la chaussure

    for s in (-1, 1):                                                     # baskets vues du talon
        lx = cx + s * 2.7

        def basket(x, y, X, Y, lx=lx):
            u = abs(x - lx) / 2.7
            if u > 1 or y < sol - 3.2 + u * u * 1.4:
                return None
            if y > sol - .9:
                return BLANC[4] if Y % 3 else BLANC[2]
            if y > sol - 1.3:
                return METAL[1]
            if u < .26 and y < sol - 1.7:
                return talon[3 if y < sol - 2.6 else 2]
            return ton(BLANC, .8 - .5 * u - (.2 if s > 0 else 0), X, Y)
        t.zone(lx - 3, sol - 3.4, lx + 3, sol, basket)

    gx, gy = manche                                                       # avant-bras d'abord : ils partent vers la borne
    dx, dy = bouton
    for (ex, ey), (hx, hy) in (((cx - 9.4, ty + 4.6), (gx, gy)), ((cx + 9.2, ty + 4.4), (dx, dy))):
        membre(t, (ex, ey), (hx, hy + 1.4), 1.9, 1.5, manches)
        membre(t, (hx + (ex - hx) * .16, hy + 1.4 + (ey - hy) * .1), (hx, hy + 1.6), 1.6, 1.6, haut if i != 1 else MAGENTA)   # poignet côtelé
        if i == 1:
            t.filet(hx - 1.4, hy + 2.8, hx + 1.4, hy + 2.8, MAGENTA[3])
    t.sphere(gx, gy, 1.6, 1.5, PEAU)                                    # la main gauche serre le manche
    for k in range(3):
        t.filet(gx - 1 + k * .8, gy - 1.2, gx - 1 + k * .8, gy - .3, PEAU[1])
    t.sphere(dx, dy, 1.5, 1.4, PEAU); t.filet(dx - .3, dy - 2.2, dx - .3, dy - 1, PEAU[2])   # l'index tendu vers le bouton

    def dedans(x, y):
        if not ty <= y <= by:
            return None
        k = (y - ty) / (by - ty)
        c, w = cx + b * (1 - .6 * k), 6.7 - 1.3 * k
        if y < ty + 2.4:
            w -= (ty + 2.4 - y) ** 2 * .42
        return (x - c) / w if abs(x - c) <= w else None

    def buste(x, y, X, Y):
        u = dedans(x, y)
        if u is None:
            return None
        if dedans(x, y - 1 / E) is None:
            return alpha(CYAN[4], 230)                                    # liseré de lumière de l'écran
        k = (y - ty) / (by - ty)
        v = .66 - .3 * k - .2 * u
        for u0, k0, u1, k1 in ((-.86, .2, -.18, .7), (.86, .22, .2, .66), (-.7, .5, -.3, .86)):   # plis qui partent des aisselles
            num = abs((k1 - k0) * u - (u1 - u0) * k + u1 * k0 - k1 * u0) / math.hypot(k1 - k0, u1 - u0)
            if num < .035 and min(k0, k1) <= k <= max(k0, k1):
                v -= .24
            elif num < .07 and min(k0, k1) <= k <= max(k0, k1) and k < k0 + (k1 - k0) * (u - u0) / (u1 - u0 or 1):
                v += .1
        if abs(u) < .025 and i != 2:
            v -= .14                                                      # couture du dos
        if k > .88:                                                       # bord-côte, rayé de blanc sur le blouson universitaire
            return BLANC[3] if i == 1 and .91 < k < .95 else haut[1 if X % 2 else 2]
        return ton(haut, v, X, Y)
    t.zone(cx - 8, ty - 1, cx + 8, by + 1, buste)
    c = cx + b

    for s in (-1, 1):                                                     # haut des bras, le long du buste
        membre(t, (c + s * 5.4, ty + 1.5), (cx + s * 9.3, ty + 4.5), 2.1, 1.9, manches)
        t.filet(cx + s * 8, ty + 4.2, cx + s * 9, ty + 3.4, manches[1])
        if i == 1:
            t.filet(cx + s * 8, ty + 3, cx + s * 9.8, ty + 4.4, MAGENTA[3])                # rayures des manches
    if i == 0:                                                            # capuche tombée, et une manette imprimée
        t.zone(c - 5, ty - 1, c + 5, ty + 5, lambda x, y, X, Y: (haut[1] if ((x - c) / 2.6) ** 2 + ((y - ty - .3) / 1.7) ** 2 <= 1 else ton(haut, .78 - .4 * (y - ty) / 4, X, Y))
               if ((x - c) / 4.5) ** 2 + ((y - ty - .9) / 3.6) ** 2 <= 1 and y >= ty - .4 else None)
        t.rect(c - 1.7, ty + 7.3, 3.4, 1, BLANC[4]); t.rect(c - .5, ty + 6.1, 1, 3.4, BLANC[4]); t.rect(c - .5, ty + 7.3, 1, 1, BLANC[2])
        t.ellipse(c + 3, ty + 7.1, .6, .6, MAGENTA[4]); t.ellipse(c + 3.9, ty + 8.2, .6, .6, CYAN[4])
    elif i == 1:                                                          # col côtelé rayé, grand M de laine
        t.rect(c - 3.4, ty - .4, 6.8, 1.6, MAGENTA[1]); t.rect(c - 3.4, ty + .3, 6.8, .34, BLANC[4])
        for j, ligne in enumerate(("10001", "11011", "10101", "10001", "10001")):
            for k, bit in enumerate(ligne):
                if bit == "1":
                    t.rect(c - 3.1 + k * 1.24, ty + 4 + j * 1.1, 1.24, 1.1, BLANC[4] if j < 2 else BLANC[3])
        t.filet(c - 3.4, ty + 3.7, c + 3.4, ty + 3.7, CYAN[3]); t.filet(c - 3.4, ty + 9.7, c + 3.4, ty + 9.7, CYAN[2])
    else:                                                                 # bande réfléchissante, sac à dos et son porte-clés
        t.zone(c - 7, ty + 4.4, c + 7, ty + 5.4, lambda x, y, X, Y: (METAL[4] if (X + Y) % 3 else LUMIERE) if dedans(x, y) is not None else None)
        for s in (-1, 1):
            t.rect(c + s * 3.4 - .7, ty - .2, 1.4, 3, VIOLET[1])
        t.zone(c - 4.6, ty + 1.6, c + 4.6, ty + 11, lambda x, y, X, Y: ton(VIOLET, .7 - .45 * (y - ty - 1.6) / 9.4 - .15 * (x - c) / 4.4, X, Y)
               if abs(x - c) <= 4.4 - max(0, ty + 3.4 - y) ** 2 * .5 and y <= ty + 10.6 else None)
        t.filet(c - 3.6, ty + 2.6, c + 3.6, ty + 2.6, METAL[4])
        t.bloc(c - 3, ty + 6.4, 6, 3.8, VIOLET); t.filet(c - 2.4, ty + 6.9, c + 2.4, ty + 6.9, METAL[3])
        bx = c + 2.2 - b * .8
        t.filet(c + 2.2, ty + 6.9, bx, ty + 8.4, METAL[4]); t.ellipse(bx, ty + 9.1, .8, .8, VERT[4]); t.fin(bx - .3, ty + 8.9, NUIT)

    hx, hy = c, y + 2.6                                                   # la tête
    t.zone(hx - 1.7, y + 6, hx + 1.7, ty + .4, lambda x, y_, X, Y: PEAU[0] if y_ < y + 6.7 else ton(PEAU, .62 - .5 * abs(x - hx) / 1.7, X, Y))   # nuque
    for s in (-1, 1):
        t.sphere(hx + s * 4.5, hy + 1, 1, 1.5, PEAU); t.filet(hx + s * 4.5, hy + .3, hx + s * 4.5, hy + 1.7, PEAU[0])
    noeud = (hx - b * .3, hy + 1.2) if i == 2 else (hx + .8, hy - 3.6)    # d'où partent les mèches

    def cheveux(x, y, X, Y):
        nx, ny = (x - hx) / 4.8, (y - hy) / 5.1
        if nx * nx + ny * ny > 1 or y > hy + 3.4 + .5 * math.sin(x * 3.1) - (1.2 if abs(nx) > .7 else 0):
            return None
        an, d = math.atan2(y - noeud[1], x - noeud[0]), math.hypot(x - noeud[0], y - noeud[1])
        v = .5 - .3 * (nx * .6 + ny * .74) + .17 * math.sin(an * 17 + d * .4) + (.22 if abs(d - 3) < .45 and nx < .2 else 0)
        return ton(tifs, v, X, Y)
    t.zone(hx - 5.2, hy - 5.4, hx + 5.2, hy + 4.2, cheveux)
    if i == 0:                                                            # épis, puis l'arceau et les coques du casque
        for k, (ex, ey) in enumerate(((-1.2, -5.8), (.4, -6.3), (1.8, -5.6))):
            t.trait(hx + ex * .6, hy - 4.6, hx + ex, hy + ey, tifs[3 - k % 2])
        for k in range(48):
            a = math.pi * (1.06 + k / 47 * .88)
            t.ellipse(hx + math.cos(a) * 5.2, hy - .2 + math.sin(a) * 5.4, .5, .5, METAL[1] if k % 12 else METAL[3])
        for s in (-1, 1):
            t.sphere(hx + s * 5, hy + 1.2, 1.5, 2.3, METAL); t.ellipse(hx + s * 5.6, hy + 1.2, .5, 1.5, CYAN[4])
    elif i == 1:                                                          # casquette vue de dos : dôme à coutures, ouverture en arche, sangle
        t.zone(hx - 5.4, hy - 5.6, hx + 5.4, hy + 1, lambda x, y, X, Y: ton(MAGENTA, .62 - .36 * ((x - hx) / 5.2 * .6 + (y - hy + 1.4) / 4.3 * .74), X, Y)
               if ((x - hx) / 5.2) ** 2 + ((y - hy + 1.2) / 4.3) ** 2 <= 1 and y <= hy + .9 and y < hy - 1.2 + 2.2 * ((x - hx) / 1.8) ** 2 else None)
        for ex in (-3.6, 3.6):
            t.filet(hx, hy - 5.2, hx + ex, hy + .8, MAGENTA[1])
        t.filet(hx, hy - 5.2, hx, hy - 1.4, MAGENTA[1]); t.ellipse(hx, hy - 5.3, .7, .5, MAGENTA[4])
        t.rect(hx - 1.9, hy + .1, 3.8, .8, MAGENTA[1]); t.fin(hx - .8, hy + .3, BLANC[4]); t.fin(hx + .5, hy + .3, BLANC[4])
        for s in (-1, 1):                                                 # la visière dépasse de chaque côté
            t.trait(hx + s * 5.2, hy + .3, hx + s * 5.9, hy + .1, MAGENTA[1])
    else:                                                                 # queue de cheval qui suit le balancement, chouchou
        q = [(noeud[0], noeud[1] + .8), (hx - b * 1.6 + .5, hy + 6.6), (hx - b * 2.6 + .2, hy + 10.6)]
        membre(t, q[0], q[1], 1.7, 1.4, tifs); membre(t, q[1], q[2], 1.4, .5, tifs)
        for k in (-.5, .5):
            t.filet(q[0][0] + k, q[0][1] + 1, q[1][0] + k * .8, q[1][1], tifs[1]); t.filet(q[1][0] + k * .6, q[1][1], q[2][0], q[2][1] - .3, tifs[1])
        t.sphere(noeud[0], noeud[1] + .5, 1.7, 1.1, MAGENTA); t.fin(noeud[0] - .6, noeud[1] + .2, LUMIERE)

    def lisere(x, y, X, Y):                                               # l'écran cerne le haut de la tête
        d = math.hypot((x - hx) / 4.9, (y - hy + (1.2 if i == 1 else 0)) / (4.4 if i == 1 else 5.2))
        return alpha(CYAN[4], 200 if (X + Y) % 3 else 120) if .9 < d <= 1 and y < hy - 1 else None
    t.zone(hx - 5.4, hy - 6, hx + 5.4, hy, lisere)


def spectateur(t, cx, sol, f):
    """De profil, tourné vers les bornes, casque audio sur les oreilles : il suit la partie et boit de temps en temps.
    Peint au pixel réel comme les joueurs ; les écrans, à sa gauche, lui éclairent le visage."""
    leve = (0, 0, 0, 0, .4, 1, 1, .4)[f % 8]                              # 0 : gobelet à la poitrine, 1 : paille à la bouche
    hx, hy, ty, by = cx - 1, sol - 37.4, sol - 32, sol - 17.5             # tête, épaules, ourlet
    g.ombre_sol(t, cx, sol, 9)
    for dx, r in ((1.3, [JEAN[0], JEAN[0], JEAN[1], JEAN[2], JEAN[3]]), (-1.3, JEAN)):   # jambe du fond, puis la plus proche
        a = cx + dx
        membre(t, (a + .4, by - .6), (a, sol - 2.8), 2.5, 2, r)
        t.filet(a - 1.4, sol - 9.8, a + 1, sol - 9.4, r[0]); t.rect(a - 2.2, sol - 3.6, 4.4, .5, r[1])

        def basket(x, y, X, Y, a=a):                                      # pointe vers la gauche
            haut = sol - 3.2 + max(0, a - 1 - x) * .42
            if not a - 4.8 <= x <= a + 2.2 or y < haut:
                return None
            if y > sol - .8:
                return BLANC[4] if X % 3 else BLANC[2]
            if y > sol - 1.2:
                return METAL[1]
            if abs(y - sol + 2.1 - (x - a) * .3) < .3 and a - 3.4 < x < a + 1.4:
                return CYAN[3]
            if y < haut + .5 and a - 3.6 < x < a - 1:
                return METAL[3] if X % 2 else BLANC[2]                    # lacets
            return ton(BLANC, .82 - .4 * (x - a + 4.8) / 7 - (.2 if dx > 0 else 0), X, Y)
        t.zone(a - 5, sol - 3.4, a + 2.4, sol, basket)
    t.zone(hx - .8, sol - 34, hx + 2.4, ty + 1, lambda x, y, X, Y: ton(PEAU, .5 - .3 * (x - hx) / 3, X, Y))   # cou
    t.sphere(cx + 3.4, ty + 1.6, 2.9, 3.2, VIOLET); t.filet(cx + 2.4, ty + .4, cx + 3.6, ty + 3.4, VIOLET[0])  # capuche dans le dos

    def sweat(x, y, X, Y):
        if not ty <= y <= by:
            return None
        k = (y - ty) / (by - ty)
        xf, xb = cx - 4.3 - .7 * math.sin(math.pi * k), cx + 4.4 - .4 * k
        if not xf <= x <= xb or y < ty + ((x - cx) / 4.6) ** 2 * 1.8:
            return None
        if k > .9:
            return VIOLET[1 if X % 2 else 2]                              # bord-côte
        u = (x - xf) / (xb - xf)
        v = .7 - .3 * k - .3 * u + (.14 if x - xf < .5 else 0)            # les écrans éclairent l'avant
        if .52 < k < .9 and u < .55 and (abs(k - .52) < .02 or abs(u - .55) < .03):
            v -= .3                                                       # poche kangourou
        return ton(VIOLET, v, X, Y)
    t.zone(cx - 5.4, ty, cx + 4.6, by, sweat)
    t.filet(cx - 3, ty + .8, cx - 3.4, ty + 5.2, BLANC[3]); t.rect(cx - 3.8, ty + 5.2, .67, 1, BLANC[4])   # cordon et son embout

    mx, my = cx - 6 + leve * .4, sol - 21.6 - leve * 7                    # la main, et le gobelet qu'elle tient
    coude = (cx - .8 - leve * 1.6, ty + 9.6 - leve * 3)
    membre(t, (cx + .4, ty + 2), coude, 2.2, 1.9, VIOLET); membre(t, coude, (mx + .6, my + .4), 1.9, 1.5, VIOLET)
    t.rect(mx - 2.2, my - 4.4, 3.4, 5.2, CYAN[2])
    t.zone(mx - 2.2, my - 4.4, mx + 1.2, my + .8, lambda x, y, X, Y: ton(CYAN, .85 - .6 * (x - mx + 2.2) / 3.4, X, Y))
    t.rect(mx - 2.4, my - 4.8, 3.8, .8, BLANC[4]); t.rect(mx - 2.2, my - 2, 3.4, .7, MAGENTA[3])
    t.filet(mx - .6, my - 4.8, mx - 1.4 + leve * (hx - mx - 2), my - 7.6 + leve * (hy - my + 10.3), MAGENTA[4])   # paille : à la bouche quand il boit
    t.sphere(mx + .6, my - .8, 1.5, 1.7, PEAU); t.filet(mx - .2, my - 1.8, mx - .2, my + .2, PEAU[1])

    def tete(x, y, X, Y):
        nx, ny = (x - hx) / 4.5, (y - hy) / 4.9
        if nx * nx + ny * ny > 1:
            return None
        if (y < hy - 1.4 + .4 * math.sin(x * 2.4) and x > hx - 4.3) or (x > hx + .2 and y < hy + 3.4):   # cheveux : dessus et nuque
            an = math.atan2(y - hy + 4, x - hx - 1)
            return ton(ROUX, .52 - .3 * (nx * .6 + ny * .74) + .17 * math.sin(an * 16 + nx * 3), X, Y)
        return ton(PEAU, .62 - .3 * nx - .2 * ny + (.18 if nx < -.86 else 0), X, Y)
    t.zone(hx - 4.8, hy - 5.2, hx + 4.8, hy + 5.2, tete)
    t.zone(hx - 5.6, hy - .4, hx - 4, hy + 1.6, lambda x, y, X, Y: PEAU[3] if ((x - hx + 4.5) / 1) ** 2 + ((y - hy - .6) / 1) ** 2 <= 1 else None)   # nez
    t.rect(hx - 3, hy - .6, .67, 1, NUIT); t.fin(hx - 2.8, hy - .6, LUMIERE)                              # œil
    t.filet(hx - 3.6, hy - 1.6, hx - 2, hy - 1.8, ROUX[1])                                                # sourcil
    t.filet(hx - 3.8, hy + 2.6, hx - 2.8, hy + 2.8, PEAU[0]); t.fin(hx - 2.6, hy + 2.4, PEAU[0])          # sourire
    for k in range(10):                                                    # arceau du casque
        a = math.radians(-160 + k * 11)
        t.ellipse(hx + .6 + math.cos(a) * 5.2, hy + .4 + math.sin(a) * 5.6, .5, .5, METAL[3] if k % 4 else METAL[1])
    t.sphere(hx + .9, hy + .8, 1.9, 2.4, METAL); t.ellipse(hx + 1.6, hy + .8, .6, 1.6, CYAN[4]); t.halo(hx + 1.6, hy + .8, 3, CYAN[3], 120)


BOULES = {k: rampe_hs(c) for k, c in (("rose", "#FF2D95"), ("cyan", "#19D6F0"), ("vert", "#3FE85A"), ("chrome", "#C4CCE4"))}


NEON_SALLE = hexa("#8FD8FF")                           # la lumière des écrans, qui borde les personnages


def boutons_hd(t, x, y, f, fronton, appuie):
    """Le pupitre d'une borne, repeint au pixel réel par-dessus celui de g.borne : manche à boule laquée, trois
    boutons bombés (celui qui s'allume brille), le bouton que tape la main droite (enfoncé : il s'aplatit et s'allume),
    joncs lumineux sur les arêtes de la caisse."""
    X, Y = x * E, y * E
    penche = [-1, -1, 0, 1, 1, 1, 0, -1][f % 8]
    t.trait(x + 7, y + 31.4, x + 7 + penche, y + 28, BOULES["chrome"][2])
    for i in range(2):
        Toile.pt(t, X + 21 + penche * 3 + i, Y + 87, BOULES["chrome"][5])
    bx, by = X + 21 + penche * 3, Y + 81
    volume(t, ovale(bx, by, 4.6, 4.4), (bx - 6, by - 6, bx + 6, by + 6), BOULES["rose"], 3, 24, pt=t.brut)
    for i, c in enumerate(("cyan", "vert", "rose")):
        cx, cy, allume = X + 42 + i * 12, Y + 96, (f + i) % 3 == 0
        volume(t, ovale(cx, cy, 3.6, 3), (cx - 5, cy - 5, cx + 5, cy + 5), BOULES[c] if allume else BOULES[c][:5], 2, 24, pt=t.brut)
    cx, cy = X + 76, Y + 96 + (1 if appuie else 0)
    volume(t, ovale(cx, cy, 3.6, 2.4 if appuie else 3), (cx - 5, cy - 5, cx + 5, cy + 5), rampe_hs(hexa_de(fronton[2])) if appuie else fronton[:4], 2, 24, pt=t.brut)
    for jx in (X + 6, X + 82):                                            # joncs lumineux
        for jy in range(Y + 27, Y + 171):
            t.brut(jx, jy, fronton[3]); t.brut(jx + 1, jy, alpha(fronton[4], 200))


def hexa_de(c):
    return "#%02X%02X%02X" % c[:3]


def salle(f, ordre):
    t, sol = ToileHD(160, 100), 86
    coques, frontons = (VIOLET, BLEU, rampe("#5B2BB8")), (MAGENTA, CYAN, VERT)
    poutre(t)                                                             # le plafond : poutre, lyres, enseignes pendues
    for place, i in enumerate(ordre):
        projecteur(t, 21 + place * 40, frontons[i])
    manette(t, 41, 15)
    records(t, 81, f)
    pieces(t, 135, f)
    P.etape("plafond et enseignes", t)
    for place, i in enumerate(ordre):
        x, y, fj = 6 + place * 40, sol - 58, f + i * 2
        g.borne(t, x, sol, f + i * 3, coques[i], frontons[i], i)
        appuie = fj % 2 == 0                                              # le bouton que tape la main droite
        boutons_hd(t, x, y, f + i * 3, frontons[i], appuie)
        if appuie:
            t.halo(x + 25.4, y + 32, 3.5, frontons[i][3], 170)
        t.balayage(x + 6, y + 12, 18, 14)
        t.filet(x + 7, y + 13, x + 12, y + 13, alpha(LUMIERE, 120)); t.filet(x + 7, y + 13, x + 7, y + 17, alpha(LUMIERE, 90))   # arête de vitre
        t.halo(x + 15, y + 19, 17, CYAN[3], 52)                           # l'écran éclaire la borne et le joueur
        for k in range(4):                                                # grille du haut-parleur
            t.filet(x + 20, y + 36.4 + k * .67, x + 26, y + 36.4 + k * .67, coques[i][0])
        t.halo(x + 15, y + 4, 12, frontons[i][3], 60)
    t.sphere(131, sol - 14, 6, 2.4, MAGENTA); t.trait(130.4, sol - 12, 130.4, sol - 2, METAL[2]); t.ellipse(131, sol - 1, 5, 1.2, METAL[1])  # tabouret
    P.etape("bornes", t)
    persos = ToileHD(160, 100)                                            # les personnages, sur leur calque, puis modelés
    for place, i in enumerate(ordre):                                     # les joueurs, devant leur borne
        x, fj = 6 + place * 40, f + i * 2
        appuie, penche = fj % 2 == 0, [-1, -1, 0, 1, 1, 1, 0, -1][(f + i * 3) % 8]   # le bouton tapé, le manche de g.borne
        joueur(persos, i, x + 19, sol, fj, (x + 7 + penche * .7, sol - 29.2), (x + 25.4, sol - 27.4 + (0 if appuie else -.67)), (0, 2, -1)[i])
    spectateur(persos, 147, sol, f)
    t.coller(modeler(persos, r=5, lisere=NEON_SALLE, force=.45), 0, 0)
    selout(t)
    P.etape("joueurs et spectateur", t)
    t.reflet(sol, 14, f)
    for k, (x, y) in enumerate(((8, sol - 49), (48, sol - 49), (88, sol - 49))):   # éclats sur les joncs chromés
        if (f + k * 3) % 8 < 2:
            t.eclat(x, y, 1.6)
    return t


# ---------------------------------------------------------------- salle de droite : la pince, la danse
# Une autre scène que la salle de gauche (le client voyait un « mode miroir ») : d'autres machines, d'autres
# personnages, d'autres points de vue (de dos, de face), une boule à facettes au lieu de la poutre.
LILAS, KAKI, NOIR, OR = rampe("#B98CFF"), rampe("#6E7A4E"), rampe("#2A2238"), rampe("#FFC93C")
PINCE = ((12, 27, False), (17, 27, False), (22, 27, False), (25, 38, False), (25, 40, True), (25, 32, True), (19, 28, True), (12, 28, False))   # x, y, fermée


def boule(t, f):
    """Boule à facettes : ses carreaux tournent, et elle sème des éclats de toutes les couleurs sur le mur."""
    cx, cy = 62, 11
    t.filet(cx, 0, cx, cy - 5, METAL[2])
    for k in range(9):                                                    # éclats sur le mur
        a = k * 2.4 + f * .55
        x, y = cx + math.cos(a) * (24 + k * 7), cy + 6 + abs(math.sin(a * 1.3)) * (16 + k * 2.6)
        r = (MAGENTA, CYAN, VERT, VIOLET, BLANC)[k % 5]
        if 0 < x < 158:
            t.halo(x, y, 3.2, r[3], 120); t.eclat(x, y, 1 + (k + f) % 2, r[4])
    for k in range(5):                                                    # rayons
        a = math.pi * (.15 + k * .18) + f * .05
        t.zone(cx - 40, cy, cx + 40, cy + 40, lambda x, y, X, Y, a=a: alpha(LUMIERE, 22)
               if abs((x - cx) * math.sin(a) - (y - cy) * math.cos(a)) < .5 + math.hypot(x - cx, y - cy) * .04 and (x - cx) * math.cos(a) + (y - cy) * math.sin(a) > 5 else None)

    def facettes(x, y, X, Y):
        nx, ny = (x - cx) / 5.2, (y - cy) / 5.2
        if nx * nx + ny * ny > 1:
            return None
        u = (math.asin(max(-1, min(1, nx / math.sqrt(max(.01, 1 - ny * ny))))) / math.pi * 8 + f * .5)
        case = (int(u * 2) + int((ny + 1) * 5)) % 3
        v = .6 - .4 * (nx * .6 + ny * .74)
        return LUMIERE if case == 0 and v > .62 else ton(METAL, v + (.15 if case == 1 else 0), X, Y)
    t.zone(cx - 6, cy - 6, cx + 6, cy + 6, facettes)
    t.eclat(cx - 2, cy - 2, 1.4)


def pince(t, x0, f):
    """Machine à pince : enseigne à ampoules, vitrine de peluches, pince qui descend, attrape, remonte et lâche."""
    sol, px, py, fermee = 86, *PINCE[f]
    px += x0 - 4
    t.bloc(x0 + 2, 56, 32, 30, MAGENTA)                                   # caisse, pupitre, trappe, monnayeur
    t.rect(x0 + 2, 56, 32, 4, BLANC[3]); t.rect(x0 + 2, 59, 32, .67, BLANC[1])
    t.ellipse(x0 + 10, 57.4, 1.6, 1.2, MAGENTA[4]); t.trait(x0 + 10, 58, x0 + 10, 59.4, METAL[3])
    t.ellipse(x0 + 24, 58, 2.4, 1.3, CYAN[4] if f == 3 else CYAN[2])
    t.bloc(x0 + 5, 66, 11, 9, [NUIT, NUIT, MAGENTA[0], MAGENTA[1], MAGENTA[2]]); t.rect(x0 + 6, 67, 9, 2, MAGENTA[1])
    t.rect(x0 + 24, 66, 3, 6, METAL[1]); t.rect(x0 + 25, 67, 1, 4, NUIT); t.rect(x0 + 23.6, 73, 4, .67, VERT[4] if f % 4 < 2 else VERT[1])
    for k in range(3):
        t.ellipse(x0 + 8 + k * 9, 81, 1.4, 1.4, (CYAN, VERT, OR)[k][3])  # pastilles décoratives
    t.zone(x0 + 3, 22, x0 + 33, 56, lambda x, y, X, Y: ton(rampe("#1B2A5E"), .35 + .4 * (y - 22) / 34, X, Y))   # vitrine
    t.rect(x0 + 5, 47, 7, 9, alpha(LUMIERE, 60)); t.rect(x0 + 5, 47, 7, .67, LUMIERE)                          # bac de sortie
    for k, (dx, dy, r) in enumerate(((16, 51, MAGENTA), (22, 52, VERT), (28, 50, CYAN), (19, 47, LILAS), (26, 46.4, OR), (31, 53, VERT))):
        peluche(t, x0 + dx, dy, r, k)
    t.rect(x0 + 3, 24, 30, 1, METAL[3])                                   # rail du portique
    t.rect(px - 2, 23.4, 4, 2, METAL[2]); t.filet(px, 25.4, px, py, METAL[4])
    t.rect(px - 1.4, py, 2.8, 1.6, METAL[3])
    for s in (-1, 1):                                                     # les griffes
        bout = (px + s * (1 if fermee else 2.6), py + 4.4)
        t.trait(px + s * 1, py + 1.4, bout[0], bout[1] - 1.4, METAL[3]); t.trait(bout[0], bout[1] - 1.4, bout[0] - s * .8, bout[1], METAL[4])
    if f in (5, 6):
        peluche(t, px, py + 6.6, MAGENTA, 9)                              # la prise
    if f == 7:
        peluche(t, x0 + 8, 44, MAGENTA, 9)                                # lâchée au-dessus du bac
    for k in range(4):                                                    # reflets de la vitre
        t.filet(x0 + 6 + k * 7, 54, x0 + 12 + k * 7, 24, alpha(LUMIERE, 46))
    t.rect(x0 + 2, 22, 1.4, 34, MAGENTA[3]); t.rect(x0 + 32.6, 22, 1.4, 34, MAGENTA[1])
    t.bloc(x0, 11, 36, 11, MAGENTA)                                       # enseigne « PRIZE » et ses ampoules
    t.rect(x0 + 2, 13, 32, 7, NUIT)
    texte(t, x0 + 18, 14, "PRIZE", OR[4], plein=True)
    for k in range(18):
        bx, by = (x0 + 1 + k * 2.1, 11.6) if k < 17 else (x0 + 1, 21)
        t.ellipse(bx, by, .6, .6, OR[4] if (k + f) % 3 == 0 else OR[1])
    t.halo(x0 + 18, 16, 16, OR[3], 60)


def peluche(t, cx, cy, r, k):
    """Peluche ronde : oreilles (rondes, pointues ou longues), deux yeux, un museau."""
    oreilles = k % 3
    for s in (-1, 1):
        if oreilles == 0:
            t.sphere(cx + s * 2.2, cy - 2.4, 1.2, 1.2, r)
        elif oreilles == 1:
            t.poly([(cx + s * 1.2, cy - 1.6), (cx + s * 2.8, cy - 4.4), (cx + s * 3, cy - 1)], lambda x, y: r[3])
        else:
            t.ellipse(cx + s * 1.2, cy - 3.6, .8, 2, r[3])
    t.sphere(cx, cy, 3, 2.7, r)
    t.fin(cx - 1.1, cy - .4, NUIT); t.fin(cx + 1.1, cy - .4, NUIT); t.ellipse(cx, cy + .9, 1, .6, r[4])


def enfant(t, cx, pied, f, manche, bouton):
    """De dos, juché sur un marchepied : sweat à capuche à oreilles de chat (et sa queue), short, chaussettes rayées.
    Il guide la pince ; quand elle attrape, il trépigne sur la pointe des pieds."""
    y = pied - 27 - (.67 if f in (4, 5) else 0)
    q = math.sin(f * math.pi / 4)
    for s in (-1, 1):
        lx = cx + s * 1.7
        t.zone(lx - 1.2, y + 20, lx + 1.2, pied - 1.6, lambda x, yy, X, Y: (MAGENTA[3] if (Y // 2) % 2 else BLANC[4]) if yy > y + 22.6 else ton(PEAU, .6 - .3 * (x - lx + 1.2) / 2.4, X, Y))
        t.zone(lx - 2, pied - 2.4, lx + 2, pied, lambda x, yy, X, Y, lx=lx: BLANC[4] if yy > pied - .8 else VERT[3 if x < lx else 2])
    t.zone(cx - 4.2, y + 16, cx + 4.2, y + 20.4, lambda x, yy, X, Y: ton(JEAN, .6 - .3 * (yy - y - 16) / 4.4, X, Y))   # short
    t.filet(cx, y + 17, cx, y + 20.4, JEAN[0])
    for k in range(10):                                                   # la queue de chat qui se balance
        a = k / 9
        t.ellipse(cx + 2.4 + a * 2.4 + math.sin(a * 3 + q) * 1.6, y + 15.6 + a * 4, .8, .8, LILAS[2 if k < 8 else 4])
    for (hx, hy) in (manche, bouton):                                     # bras levés vers le pupitre
        s = -1 if hx < cx else 1
        membre(t, (cx + s * 3.6, y + 10.4), (hx, hy + 1.6), 1.5, 1.3, LILAS)
        t.sphere(hx, hy + .6, 1.2, 1.1, PEAU)

    def sweat(x, yy, X, Y):
        k = (yy - y - 9) / 7.4
        w = 4.4 + 1 * k - max(0, .9 - k * 4) ** 2 * 1.6
        if not 0 <= k <= 1 or abs(x - cx) > w:
            return None
        if k > .86:
            return LILAS[1 if X % 2 else 2]
        return ton(LILAS, .64 - .28 * k - .2 * (x - cx) / w + (-.2 if abs(x - cx) < .2 else 0), X, Y)
    t.zone(cx - 6, y + 9, cx + 6, y + 16.6, sweat)
    t.sphere(cx, y + 5, 4.6, 4.8, LILAS)                                   # capuche relevée
    for s in (-1, 1):                                                     # oreilles de chat
        t.poly([(cx + s * 1.4, y + 1.6), (cx + s * 3.6, y - 2.6), (cx + s * 4.4, y + 2.4)], lambda x, yy: LILAS[3])
        t.poly([(cx + s * 2.4, y + 1.6), (cx + s * 3.6, y - 1), (cx + s * 3.8, y + 1.8)], lambda x, yy: MAGENTA[3])
    t.filet(cx, y + 1, cx, y + 9, LILAS[1])                                # couture de la capuche
    t.filet(cx - 4.6, y + 6, cx - 3.6, y + 2, alpha(CYAN[4], 200))         # la vitrine éclaire la capuche


def ami(t, cx, sol, f):
    """De face, à côté de la pince : il applaudit, puis lève les bras quand elle attrape une peluche."""
    joie = f in (4, 5, 6)
    y = sol - 39 - (.67 if f == 5 else 0)
    PEAU_A, CHEV = rampe("#8A5636"), rampe("#1E1420")
    g.ombre_sol(t, cx, sol, 9)
    for s in (-1, 1):                                                     # pantalon cargo, baskets de face
        lx = cx + s * 2.4
        membre(t, (lx, y + 24), (lx + s * .4, sol - 2.4), 2.6, 2.1, KAKI)
        t.rect(lx - 1 + s * .8, y + 28.6, 2.2, 2.4, KAKI[1]); t.rect(lx - 1 + s * .8, y + 28.6, 2.2, .5, KAKI[3])
        t.ellipse(lx + s * .6, sol - 1.2, 2.6, 1.5, BLANC[3]); t.rect(lx + s * .6 - 2.4, sol - .67, 4.8, .67, BLANC[1])

    def buste(x, yy, X, Y):
        k = (yy - y - 11) / 13.4
        w = 5.8 - .6 * k - max(0, .7 - k * 4) ** 2 * 1.2
        if not 0 <= k <= 1 or abs(x - cx) > w:
            return None
        if abs(x - cx) < 2.2 - k * .6:                                    # le tee-shirt entre les pans de la veste
            return ton(MAGENTA, .62 - .2 * k, X, Y)
        return ton(JEAN, .6 - .25 * k + .25 * (cx - x) / w, X, Y)
    t.zone(cx - 7, y + 11, cx + 7, y + 24.4, buste)
    t.rect(cx - .6, y + 15.6, 1.2, 1, BLANC[4]); t.rect(cx - 1.2, y + 15, .9, .8, BLANC[4]); t.rect(cx + .3, y + 15, .9, .8, BLANC[4])   # cœur
    for s in (-1, 1):
        t.filet(cx + s * 2.2, y + 11.6, cx + s * 3.4, y + 15, JEAN[4]); t.rect(cx + s * 4 - .9, y + 17, 1.8, 1.6, JEAN[1])
    for s in (-1, 1):                                                     # bras : levés de joie, ou qui applaudissent
        ep = (cx + s * 5.4, y + 12.4)
        if joie:
            co, ma = (cx + s * 8.6, y + 7.6), (cx + s * 8, y + 1.6 + (.67 if (f + (s > 0)) % 2 else 0))
        else:
            co, ma = (cx + s * 7.4, y + 18.6), (cx + s * (.9 if f % 2 else 2.8), y + 15.4)
        membre(t, ep, co, 1.9, 1.7, JEAN); membre(t, co, ma, 1.7, 1.4, JEAN)
        t.sphere(ma[0], ma[1], 1.4, 1.3, PEAU_A)
    t.rect(cx - 1.3, y + 9.4, 2.6, 2.2, PEAU_A[1])                         # cou, tête, coiffure afro
    t.sphere(cx, y + 2.8, 6, 5, CHEV)
    for k in range(14):
        t.fin(cx - 5 + (k * 7) % 10, y - .8 + (k * 3) % 6, CHEV[3])
    t.sphere(cx, y + 6, 4.4, 4.7, PEAU_A)
    for s in (-1, 1):
        t.sphere(cx + s * 4.4, y + 6.4, .9, 1.3, PEAU_A)
        t.rect(cx + s * 1.8 - .34, y + 5.4, .67, 1, NUIT); t.fin(cx + s * 1.8, y + 5.4, LUMIERE)     # yeux
        t.filet(cx + s * 1.1, y + 4.2 - (.34 if joie else 0), cx + s * 2.6, y + 4 - (.67 if joie else 0), CHEV[1])   # sourcils
        t.ellipse(cx + s * 2.8, y + 7.6, .9, .5, alpha(MAGENTA[3], 120))                              # pommettes
    if joie:
        t.ellipse(cx, y + 8.6, 1.6, 1.2, hexa("#5A1020")); t.rect(cx - 1.2, y + 7.8, 2.4, .5, BLANC[4])
    else:
        t.filet(cx - 1.4, y + 8.4, cx, y + 9, hexa("#5A1020")); t.filet(cx, y + 9, cx + 1.4, y + 8.4, hexa("#5A1020"))


DANSE = (   # pied gauche, pied droit (décalages), main gauche, main droite (par rapport à l'épaule), corps (hauteur), jupe (évasement)
    ((-7, 0), (2, 0), (-4, -9), (2, 8), 0, 0), ((-3, 0), (3, 0), (-3, 5), (3, 5), .67, .4), ((-2, 0), (7, 0), (-2, 8), (4, -9), 0, 0),
    ((-3, 0), (3, 0), (-3, 5), (3, 5), .67, .4), ((-3, -3), (3, -3), (-4, -10), (4, -10), -3, 1.6), ((-7, 0), (7, 0), (-5, 6), (5, 6), 1, .8),
    ((-3, 0), (4, -2.4), (2, -9), (6, 2), 0, .4), ((-3, 0), (3, 0), (-2, 6), (2, 6), .34, 0),
)


def fleche(t, cx, cy, sens, c, r=2.2):
    """Flèche du jeu de danse, pointe vers `sens` (0 gauche, 1 bas, 2 haut, 3 droite)."""
    ux, uy = ((-1, 0), (0, 1), (0, -1), (1, 0))[sens]
    t.poly([(cx + ux * r, cy + uy * r), (cx - uy * r, cy + ux * r), (cx + uy * r, cy - ux * r)], lambda x, y: c)
    t.trait(cx - ux * r * .2, cy - uy * r * .2, cx - ux * r, cy - uy * r, c)


def danse(t, x0, f):
    """Borne de danse : enceintes qui battent, écran où montent les flèches, barre d'appui, plateau aux flèches lumineuses."""
    sol, cx = 86, x0 + 42
    for sx in (x0, x0 + 72):                                              # enceintes
        t.bloc(sx, 30, 12, 50, NOIR)
        for k, wy in enumerate((40, 62)):
            r = (3.6 if k else 2.6) + (.34 if f % 2 == 0 else 0)
            t.ellipse(sx + 6, wy, r + .8, r + .8, METAL[1]); t.sphere(sx + 6, wy, r, r, NOIR); t.ellipse(sx + 6, wy, r * .35, r * .35, METAL[3])
        t.rect(sx + 1, 31, 10, .67, (CYAN if sx == x0 else MAGENTA)[4 if f % 2 else 2])
    t.bloc(x0 + 14, 14, 56, 66, VIOLET)                                   # la borne
    t.rect(x0 + 16, 18, 52, 26, NUIT)
    t.zone(x0 + 17, 19, x0 + 67, 43, lambda x, y, X, Y: ton(rampe("#3A1E7A"), .2 + .5 * (1 - abs(x - cx) / 26) * (y - 19) / 24, X, Y))
    couleurs = (MAGENTA, CYAN, VERT, VIOLET)
    for k in range(4):                                                    # cibles, flèches qui montent
        lx = cx - 13.5 + k * 9
        fleche(t, lx, 22.6, k, couleurs[k][1])
        for n in range(2):
            fy = 44 - ((f * 3 + k * 7 + n * 11) % 22)
            if 24 < fy < 42:
                fleche(t, lx, fy, k, couleurs[k][3])
    t.balayage(x0 + 16, 18, 52, 26)
    t.rect(x0 + 16, 48, 52, 2, METAL[3]); t.rect(x0 + 16, 50, 52, .67, METAL[1])   # barre d'appui
    for sx in (x0 + 17, x0 + 66):
        t.rect(sx, 50, 1.4, 30, METAL[2])
    t.bloc(x0 + 8, 9, 68, 9, MAGENTA); t.rect(x0 + 10, 10.4, 64, 6, NUIT)  # enseigne « DANCE »
    texte(t, cx, 11, "DANCE", CYAN[4], plein=True); t.halo(cx, 13, 22, CYAN[3], 70)
    t.poly([(x0 + 10, sol - 6), (x0 + 74, sol - 6), (x0 + 78, sol), (x0 + 6, sol)], lambda x, y: ton(METAL, .55 - .3 * (y - sol + 6) / 6, round(x * E), round(y * E)))   # plateau
    pieds = DANSE[f][:2]
    allume = {0: any(dx <= -6 for dx, dy in pieds), 3: any(dx >= 6 for dx, dy in pieds),
              1: all(dy == 0 for dx, dy in pieds) and f % 2 == 1, 2: f in (2, 6)}
    for k in range(4):
        px = cx - 13.5 + k * 9
        t.rect(px - 3.4, sol - 4.6, 6.8, 3.6, couleurs[k][3] if allume[k] else NOIR[1])
        fleche(t, px, sol - 2.8, k, LUMIERE if allume[k] else couleurs[k][1], 1.4)
        if allume[k]:
            t.halo(px, sol - 3, 7, couleurs[k][3], 150)


CUIR_BLANC = rampe_hs("#E2E6F8", 7, .05)


def basket_de_dos(t, X, Yb):
    """Une basket épaisse vue de dos, au pixel réel (X : son axe, Yb : le dessous de la semelle) : semelle à bords
    arrondis cerclée de cyan, contrefort bombé qui se resserre vers la cheville, col rembourré, languette de talon."""
    contrefort = [(X - 6, Yb - 3), (X - 6.4, Yb - 6), (X - 4.6, Yb - 9.6), (X - 2, Yb - 10.6), (X + 2, Yb - 10.6), (X + 4.6, Yb - 9.6),
                  (X + 6.4, Yb - 6), (X + 6, Yb - 3)]
    volume(t, lambda x, y: dedans(contrefort, x, y), (X - 8, Yb - 12, X + 8, Yb - 2), CUIR_BLANC, 3, 16, pt=t.brut)
    volume(t, *rect_v(X - 7, Yb - 4, X + 7, Yb - 1, 1.5), CUIR_BLANC, 1.5, 12, pt=t.brut)          # semelle
    for x in range(X - 6, X + 7):                                         # liseré cyan de la semelle
        t.brut(x, Yb - 2, CYAN[3])
    for x in range(X - 3, X + 4):                                         # col rembourré
        t.brut(x, Yb - 10, NOIR[1])
    for y in range(Yb - 12, Yb - 8):                                      # languette de talon
        t.brut(X, y, MAGENTA[3]); t.brut(X + 1, y, MAGENTA[2])


def danseuse(t, cx, pied, f):
    """De dos sur le plateau : chignons jumeaux et leurs rubans, blouson court cyan à la note de musique, jupe plissée
    magenta qui s'évase quand elle saute, leggings, baskets épaisses. Une figure par image."""
    (gx, gy), (dx, dy), mg, md, haut, evase = DANSE[f]
    y = pied - 39 + haut
    hy = y + 21.4                                                          # hanches
    for (ox, oy), s in (((gx, gy), -1), ((dx, dy), 1)):                   # jambes
        k = (cx + s * 1.8, hy)
        genou = (entre(cx + s * 1.8, cx + ox, .5) + s * .6, entre(hy, pied + oy, .5) - (.8 if oy else 0))
        membre(t, k, genou, 2, 1.7, NOIR); membre(t, genou, (cx + ox, pied - 2 + oy), 1.7, 1.3, NOIR)
        basket_de_dos(t, round((cx + ox) * E), round((pied + oy) * E))

    def jupe(x, yy, X, Y):
        k = (yy - hy + 2.4) / 5.4
        w = 4.4 + (2 + evase) * k
        if not 0 <= k <= 1 or abs(x - cx) > w:
            return None
        pli = int((x - cx + 10) * E / 2) % 2
        return MAGENTA[4] if k < .14 else ton(MAGENTA, .66 - .3 * k - (.18 if pli else 0), X, Y)
    t.zone(cx - 10, hy - 2.4, cx + 10, hy + 3.2, jupe)
    for (mx, my), s in ((mg, -1), (md, 1)):                               # bras
        ep = (cx + s * 4.8, y + 11.2)
        ma = (ep[0] + mx, ep[1] + my)
        co = (entre(ep[0], ma[0], .5) + s * 1.6, entre(ep[1], ma[1], .5) + .6)
        membre(t, ep, co, 1.8, 1.6, CYAN); membre(t, co, ma, 1.5, 1.3, CYAN)
        t.sphere(ma[0], ma[1], 1.2, 1.1, PEAU)

    def blouson(x, yy, X, Y):
        k = (yy - y - 10) / 9.4
        w = 5.4 - 1 * k - max(0, .7 - k * 4) ** 2 * 1.4
        if not 0 <= k <= 1 or abs(x - cx) > w:
            return None
        if k > .84:
            return CYAN[1 if X % 2 else 2]
        return ton(CYAN, .66 - .3 * k - .2 * (x - cx) / w, X, Y)
    t.zone(cx - 7, y + 10, cx + 7, y + 19.6, blouson)
    t.rect(cx - .4, y + 12.6, .8, 3.6, MAGENTA[4]); t.ellipse(cx - 1.2, y + 16.2, 1.2, .9, MAGENTA[4]); t.rect(cx + .4, y + 12.6, 1.6, .8, MAGENTA[4])   # note
    t.rect(cx - 1.4, y + 7.6, 2.8, 2.6, PEAU[1])
    t.sphere(cx, y + 4.6, 4.4, 4.7, rampe("#3B1E5E"))                       # tête, carré court
    t.zone(cx - 4.6, y + 4, cx + 4.6, y + 9, lambda x, yy, X, Y: ton(rampe("#3B1E5E"), .3, X, Y) if abs(x - cx) < 4.4 - (yy - y - 4) * .3 else None)
    for s in (-1, 1):                                                     # chignons, chouchous, rubans
        bx, by = cx + s * 3.4, y + .2 + (1 if haut < 0 else -.34 if haut > 0 else 0)
        t.sphere(bx, by, 2.2, 2.1, rampe("#3B1E5E")); t.ellipse(bx, by + 2, 1.6, .6, MAGENTA[3])
        t.trait(bx + s * .6, by + 2.2, bx + s * (1.6 + (f % 2) * .6), by + 5, MAGENTA[2])
    t.filet(cx - 4, y + 2, cx - 2, y - .4, alpha(CYAN[4], 190))           # l'écran cerne sa tête


def salle_droite(f):
    t, sol = ToileHD(160, 100), 86
    boule(t, f)
    P.etape("boule à facettes", t)
    pince(t, 4, f)
    danse(t, 74, f)
    t.bloc(13, sol - 6, 20, 6, VERT); t.rect(13, sol - 6, 20, .67, VERT[4]); t.rect(17, sol - 3.4, 12, .67, VERT[1])   # marchepied
    P.etape("machines", t)
    persos = ToileHD(160, 100)                                            # les personnages, sur leur calque, puis modelés
    enfant(persos, 23, sol - 6, f, (14 + [0, .7, 1.4, 1.4, 1.4, 1.4, .7, 0][f], 56), (28, 56.4 + (.67 if f == 3 else 0)))
    ami(persos, 50, sol, f)
    danseuse(persos, 116, sol - 3, f)
    t.coller(modeler(persos, r=5, lisere=NEON_SALLE, force=.45), 0, 0)
    selout(t)
    P.etape("personnages", t)
    t.reflet(sol, 14, f)
    return t


def entre(a, b, k):
    return a + (b - a) * k


SCENES = {
    "salle-1": (lambda f: salle(f, (0, 1, 2)), 8), "salle-2": (salle_droite, 8),
    # repeints au pixel réel dans generer_sprites_hd.py
    "creatures": (S.creatures, 6), "vaisseau": (S.vaisseau, 6), "course": (S.course, 8),
    "helico": (S.helico, 6), "escadrille": (S.escadrille, 8),
}


TOURS = {"salle-1": 1.1, "salle-2": 1.3, "creatures": .9, "vaisseau": .5, "course": .5, "helico": .36, "escadrille": .6}   # --t du CSS


def main():
    # Chaque planche passe par Pixelorama : un projet .pxo à calques (sources-pixelorama/), que Pixelorama exporte lui-même.
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, (image, n) in SCENES.items():
        P.animation(nom, lambda e, f, image=image: image(f), [("boucle", n)], n / TOURS[nom], SORTIE / f"{nom}.webp", "reflet et finitions")


if __name__ == "__main__":
    main()
