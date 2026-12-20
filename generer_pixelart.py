# -*- coding: utf-8 -*-
"""
Dessine les sprites pixel art du fond de page (version « Enseignes néon ») :
une planche PNG par scène (N images côte à côte), dans assets/pixel/.

    python generer_pixelart.py

Les scènes sont PEINTES par le code, pas saisies pixel par pixel : chaque forme reçoit une
rampe de 5 teintes (ombres tirées vers le violet nuit, lumières vers le blanc froid), une
lumière venue du haut à gauche, un contour sombre, une ombre portée et, pour ce qui touche
le sol, un reflet qui ondule. Dessins originaux : aucun personnage ni décor repris d'un jeu.
Sans dépendance (PNG écrit avec zlib). Les dimensions imprimées à la fin sont celles que
css/variante-a.css attend (--l, --ht, --n).
"""
import math
import struct
import zlib
from pathlib import Path

SORTIE = Path(__file__).parent / "assets" / "pixel"
VIDE = (0, 0, 0, 0)


def hexa(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def melange(c1, c2, t):
    return tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)


def alpha(c, a):
    return c[:3] + (a,)


OMBRE, LUMIERE = hexa("#12092E"), hexa("#F2FCFF")
NUIT = hexa("#090B19")


def rampe(base):
    """5 teintes, de la plus sombre à la plus claire."""
    b = hexa(base)
    return [melange(b, OMBRE, .78), melange(b, OMBRE, .45), b, melange(b, LUMIERE, .40), melange(b, LUMIERE, .78)]


VIOLET, CYAN, MAGENTA, VERT = rampe("#8A2BE2"), rampe("#00D8F5"), rampe("#FF2D95"), rampe("#35E81C")
BLEU, METAL, JEAN = rampe("#2F5BEA"), rampe("#7C8BB8"), rampe("#3D5A9C")
PEAU, PEAU2, BRUN, ROUX = rampe("#E0A072"), rampe("#9A6240"), rampe("#5B3A26"), rampe("#C8642A")
BLANC, ECRAN = rampe("#DCE6FF"), rampe("#0C3F6E")


class Toile:
    def __init__(self, l, h):
        self.l, self.h = l, h
        self.p = [[VIDE] * l for _ in range(h)]

    def pt(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if not (0 <= x < self.l and 0 <= y < self.h) or not c[3]:
            return
        if c[3] == 255:
            self.p[y][x] = c
            return
        d = self.p[y][x]
        a, da = c[3] / 255, d[3] / 255
        oa = a + da * (1 - a)
        self.p[y][x] = tuple(round((c[i] * a + d[i] * da * (1 - a)) / oa) for i in range(3)) + (round(oa * 255),)

    def rect(self, x, y, l, h, c):
        for j in range(int(h)):
            for i in range(int(l)):
                self.pt(x + i, y + j, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.pt(x, y, c)

    def trait(self, x0, y0, x1, y1, c, ep=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for j in range(ep):
                for k in range(ep):
                    self.pt(x + k, y + j, c)

    def poly(self, pts, teinte):
        """Remplit un polygone ; `teinte(x, y)` donne la couleur de chaque pixel."""
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b)) + 1):
                    self.pt(x, y, teinte(x, y))

    def bloc(self, x, y, l, h, r):
        """Panneau éclairé : arête claire en haut et à gauche, sombre en bas et à droite."""
        self.rect(x, y, l, h, r[2])
        self.rect(x, y, l, 1, r[3]); self.rect(x, y, 1, h, r[3])
        self.rect(x, y + h - 1, l, 1, r[1]); self.rect(x + l - 1, y, 1, h, r[1])
        self.pt(x, y, r[4]); self.pt(x + l - 1, y + h - 1, r[0])

    def sphere(self, cx, cy, rx, ry, r, seuils=(-.55, -.12, .3, .68)):
        """Volume rond : la teinte suit l'angle avec la lumière, avec un tramage aux frontières."""
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx, ny = (x - cx) / rx, (y - cy) / ry
                if nx * nx + ny * ny <= 1:
                    v = -(nx * .62 + ny * .74) + (((x + y) % 2) - .5) * .16
                    self.pt(x, y, r[sum(v > s for s in seuils)])

    def contour(self, c=NUIT):
        """Liseré sombre autour de tout ce qui est opaque : le sprite se lit sur n'importe quel fond."""
        bord = [(x, y) for y in range(self.h) for x in range(self.l) if self.p[y][x][3] < 40 and any(
            0 <= x + dx < self.l and 0 <= y + dy < self.h and self.p[y + dy][x + dx][3] > 200
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in bord:
            self.p[y][x] = c

    def reflet(self, sol, rangs, f):
        """Reflet sur le sol brillant : les rangs au-dessus de `sol` retournés, estompés, qui ondulent."""
        for k in range(rangs):
            dec = round(math.sin((k + f) * 1.3) * .8)
            for x in range(self.l):
                s = self.p[sol - 1 - k * 2][x] if sol - 1 - k * 2 >= 0 else VIDE
                if s[3] > 120:
                    self.pt(x + dec, sol + k, alpha(s, round(95 * (1 - k / rangs))))


def ombre_sol(t, cx, sol, rx):
    t.ellipse(cx, sol, rx, 2, alpha(NUIT, 150))


# ---------------------------------------------------------------- salle d'arcade
def ecran_de_jeu(t, x, y, f, jeu):
    """Un écran 18×14 où quelque chose se passe vraiment (3 jeux inventés)."""
    for j in range(14):
        t.rect(x, y + j, 18, 1, melange(ECRAN[0], ECRAN[2], j / 13 * .8))
    if jeu == 0:      # balle et raquettes
        bx, by = x + 2 + [0, 3, 6, 9, 12, 13, 10, 7][f % 8], y + 2 + [1, 3, 5, 7, 9, 7, 5, 3][f % 8]
        for j in range(0, 14, 3):
            t.pt(x + 9, y + j, alpha(BLANC[2], 110))
        t.rect(x + 1, y + 2 + [1, 2, 4, 6, 7, 6, 4, 2][f % 8], 1, 4, CYAN[3])
        t.rect(x + 16, y + 2 + [5, 6, 6, 5, 3, 2, 2, 3][f % 8], 1, 4, MAGENTA[3])
        t.rect(bx, by, 2, 2, BLANC[4]); t.pt(bx - 1, by, alpha(BLANC[4], 90))
    elif jeu == 1:    # tir spatial
        for i in range(5):
            t.pt(x + (i * 7 + f * 2) % 18, y + (i * 5 + f) % 14, alpha(BLANC[4], 150))
        for i in range(4):
            t.rect(x + 2 + i * 4 + (f // 2) % 2, y + 2, 2, 2, (VERT, MAGENTA, CYAN, VERT)[i][3])
        vx = x + 3 + [0, 2, 4, 6, 8, 6, 4, 2][f % 8]
        t.rect(vx, y + 11, 4, 2, BLANC[3]); t.pt(vx + 1.5, y + 10, BLANC[4])
        t.pt(vx + 1.5, y + 9 - (f * 2) % 7, MAGENTA[4])
    else:             # course vue du cockpit
        for j in range(6, 14):
            larg = (j - 5) * 1.1
            t.rect(x + 9 - larg, y + j, larg * 2, 1, melange(ECRAN[1], METAL[1], .5))
            if (j + f) % 3 == 0:
                t.pt(x + 9, y + j, BLANC[4])
        t.rect(x, y + 5, 18, 1, MAGENTA[1]); t.ellipse(x + 13, y + 3, 2, 2, MAGENTA[3])
        t.rect(x + 7 + [0, 1, 0, -1][f % 4], y + 10, 4, 3, CYAN[3])
    for k in range(5):   # reflet de la vitre : deux éclats en biais qui ne bougent pas
        t.pt(x + 2 + k, y + 5 - k, alpha(LUMIERE, 70)); t.pt(x + 12 + k, y + 12 - k, alpha(LUMIERE, 38))


def borne(t, x, sol, f, coque, fronton, jeu):
    y = sol - 58
    t.bloc(x + 2, y + 8, 26, 50, coque)                                   # coque
    for j in range(36, 54):                                               # décor de flanc en biais
        for i in range(3, 27):
            if (i + j) % 7 < 2:
                t.pt(x + i, y + j, alpha(fronton[2], 120))
    t.rect(x + 2, y + 9, 1, 48, coque[4]); t.rect(x + 27, y + 9, 1, 48, coque[0])   # jonc lumineux
    t.bloc(x + 1, y, 28, 8, fronton)                                      # fronton rétro-éclairé
    t.rect(x + 3, y + 2, 24, 4, melange(fronton[3], LUMIERE, .35))
    for i in range(3):
        t.rect(x + 6 + i * 7, y + 3, 4, 2, fronton[0])
    for i in range(8):                                                    # chenillard du fronton
        t.pt(x + 3 + i * 3, y + 7, BLANC[4] if (i + f) % 4 == 0 else fronton[1])
    t.rect(x + 4, y + 10, 22, 18, NUIT); t.rect(x + 5, y + 11, 20, 16, hexa("#141A33"))
    ecran_de_jeu(t, x + 6, y + 12, f, jeu)
    t.bloc(x + 1, y + 29, 28, 6, METAL)                                   # pupitre
    penche = [-1, -1, 0, 1, 1, 1, 0, -1][f % 8]
    t.trait(x + 7, y + 31, x + 7 + penche, y + 28, METAL[4]); t.ellipse(x + 7 + penche, y + 27, 1.4, 1.4, MAGENTA[3])
    for i, r in enumerate((CYAN, VERT, MAGENTA)):
        t.rect(x + 13 + i * 4, y + 31, 2, 2, r[4] if (f + i) % 3 == 0 else r[2])
    t.bloc(x + 9, y + 39, 12, 12, [coque[0], coque[0], coque[1], coque[2], coque[3]])   # porte monnayeur
    t.rect(x + 12, y + 43, 2, 3, MAGENTA[4] if f % 4 < 2 else MAGENTA[1])
    t.rect(x + 16, y + 43, 2, 3, MAGENTA[1] if f % 4 < 2 else MAGENTA[4])
    t.rect(x + 2, y + 55, 26, 3, coque[0])
    t.ellipse(x + 15, sol + 2, 15, 3, alpha(CYAN[3], 34))                 # lueur de l'écran sur le sol


def joueur(t, cx, sol, f, haut, cheveux, coiffure, taille=0):
    """Vu de dos, devant sa borne : il se balance, sa main suit le manche, l'écran lui éclaire la tête."""
    b = [0, 0, 1, 1, 0, 0, -1, -1][f % 8]
    y = sol - 34 - taille
    ombre_sol(t, cx, sol, 8)
    for i, r in ((-4, JEAN), (1, [JEAN[0], JEAN[0], JEAN[1], JEAN[2], JEAN[3]])):      # jambes, chaussures
        t.bloc(cx + i, y + 20 + taille, 4, 13, r); t.rect(cx + i - 1, sol - 2, 5, 2, BLANC[2 if i < 0 else 1])
    t.bloc(cx - 6 + b, y + 9, 12, 12 + taille, haut)                      # buste
    t.rect(cx - 1 + b, y + 10, 1, 10 + taille, haut[1]); t.rect(cx - 6 + b, y + 19 + taille, 12, 2, haut[1])
    t.trait(cx - 6 + b, y + 10, cx - 9, y + 16, haut[2], 2)               # bras gauche vers le manche
    main = [-1, -1, 0, 1, 1, 1, 0, -1][f % 8]
    t.trait(cx - 9, y + 16, cx - 12 + main, y + 13, PEAU[2], 2)
    t.trait(cx + 5 + b, y + 10, cx + 7, y + 16, haut[1], 2); t.trait(cx + 7, y + 16, cx + 4, y + 13, PEAU[1], 2)
    t.rect(cx - 2 + b, y + 7, 4, 3, PEAU[1])                              # nuque
    t.sphere(cx + b, y + 3, 4.6, 4.8, cheveux)                            # tête, vue de dos
    t.pt(cx - 5 + b, y + 4, PEAU[2]); t.pt(cx + 5 + b, y + 4, PEAU[1])
    if coiffure == 1:                                                     # casquette à l'envers
        t.rect(cx - 5 + b, y - 2, 10, 4, MAGENTA[2]); t.rect(cx - 5 + b, y - 2, 10, 1, MAGENTA[4])
        t.rect(cx - 3 + b, y + 2, 6, 1, MAGENTA[0])
    elif coiffure == 2:                                                   # queue de cheval qui suit le balancement
        t.trait(cx + b, y + 5, cx - b, y + 12, cheveux[2], 2); t.pt(cx + b, y + 5, MAGENTA[3])
    for k, (dx, dy) in enumerate(((-4, 0), (-3, -2), (-1, -4), (1, -5), (3, -4))):   # liseré de lumière de l'écran
        t.pt(cx + dx + b, y + 3 + dy, alpha(CYAN[4], 200 if (f + k) % 3 else 120))
    t.rect(cx - 6 + b, y + 9, 12, 1, alpha(CYAN[4], 150 if f % 2 else 90))


def salle(f, ordre):
    t = Toile(124, 74)
    coques, frontons = (VIOLET, BLEU, rampe("#5B2BB8")), (MAGENTA, CYAN, VERT)
    hauts, tifs = (VERT, MAGENTA, CYAN), (BRUN, ROUX, rampe("#2A2238"))
    for place, i in enumerate(ordre):
        x = 4 + place * 40
        borne(t, x, 62, f + i * 3, coques[i], frontons[i], i)
        joueur(t, x + 19, 62, f + i * 2, hauts[i], tifs[i], i, taille=(0, 2, -1)[i])
    t.contour()
    t.reflet(62, 10, f)
    return t


# ---------------------------------------------------------------- véhicules
def voiture(t, x, sol, f, robe):
    haut = [(1, 11), (4, 8), (7, 11), (16, 10), (23, 4), (35, 4), (43, 10), (54, 12), (58, 15)]

    def toit(i):
        for (x0, y0), (x1, y1) in zip(haut, haut[1:]):
            if x0 <= i <= x1:
                return y0 + (y1 - y0) * (i - x0) / (x1 - x0)
        return 15

    y = sol - 23 + (f % 2)                                                # la suspension travaille
    ombre_sol(t, x + 30, sol, 28)
    for i in range(1, 59):
        h0 = toit(i)
        for j in range(int(round(h0)), 19):
            p = (j - h0) / max(1, 18 - h0)
            t.pt(x + i, y + j, robe[4 if j - h0 < 1 else 3 if p < .28 else 2 if p < .62 else 1 if j < 18 else 0])
    for i in range(24, 42):                                               # vitres et leur reflet qui défile
        for j in range(int(toit(i)) + 2, 10):
            t.pt(x + i, y + j, NUIT if i in (32, 33) else CYAN[1] if (i + j + f) % 9 > 2 else CYAN[4])
    for i in range(8, 52):                                                # filet de lumière sur l'épaule
        t.pt(x + i, y + 12, alpha(LUMIERE, 170 if (i - f * 3) % 16 < 5 else 60))
    t.rect(x + 3, y + 14, 3, 2, MAGENTA[4]); t.rect(x + 55, y + 13, 3, 2, BLANC[4])     # feux
    for i in range(1, 9):                                                 # pinceau du phare
        t.rect(x + 58 + i, y + 13 - i // 4, 1, 2 + i // 2, alpha(LUMIERE, 70 - i * 7))
    for cx in (13, 45):                                                   # roues : pneu, jante, rayons qui tournent
        t.ellipse(x + cx, y + 18, 5.4, 5.4, NUIT); t.ellipse(x + cx, y + 18, 3.4, 3.4, METAL[2])
        a = f * math.pi / 4
        for k in range(2):
            dx, dy = math.cos(a + k * math.pi / 2) * 3, math.sin(a + k * math.pi / 2) * 3
            t.trait(x + cx - dx, y + 18 - dy, x + cx + dx, y + 18 + dy, METAL[4])
        t.pt(x + cx, y + 18, NUIT); t.pt(x + cx - 2, y + 15, alpha(LUMIERE, 150))
    for k in range(4):                                                    # échappement et traits de vitesse
        t.ellipse(x - 2 - k * 4 - f % 4, y + 16 - k, 1.5 + k * .4, 1.2 + k * .3, alpha(METAL[3], 110 - k * 26))
    for k in range(3):
        t.rect(x - 14 - (f * 5 + k * 9) % 20, y + 6 + k * 4, 7, 1, alpha(LUMIERE, 80))


def course(f):
    t = Toile(146, 38)
    voiture(t, 24, 30, f + 1, VERT)
    voiture(t, 84, 30, f, MAGENTA)
    t.contour()
    t.reflet(30, 8, f)
    return t


def helico(f):
    t = Toile(74, 40)
    dy = [0, 0, 1, 1, 1, 0][f % 6]
    t.poly([(32, 16 + dy), (7, 13 + dy), (7, 16 + dy), (32, 23 + dy)], lambda x, y: VERT[3 if y < 15 + dy else 1])   # poutre de queue
    t.poly([(7, 14 + dy), (2, 5 + dy), (6, 5 + dy), (12, 14 + dy)], lambda x, y: VERT[2 if x > 5 else 3])            # dérive
    t.sphere(45, 21 + dy, 15, 9.5, VERT)                                  # cellule
    t.rect(34, 24 + dy, 22, 1, VERT[0]); t.rect(36, 18 + dy, 9, 1, alpha(MAGENTA[3], 230))
    for yy in range(14 + dy, 27 + dy):                                    # bulle du cockpit et son reflet qui glisse
        for xx in range(47, 61):
            if ((xx - 53) / 7) ** 2 + ((yy - 20 - dy) / 6) ** 2 <= 1:
                t.pt(xx, yy, CYAN[4] if (xx - yy + f * 2) % 11 < 2 else CYAN[1] if yy > 21 + dy else CYAN[2])
    t.rect(52, 15 + dy, 1, 11, VERT[1])
    t.rect(44, 9 + dy, 2, 4, METAL[2])                                    # mât
    demi = [34, 24, 9, 24, 34, 15][f % 6]                                 # pales : une pale nette, le reste en flou
    t.rect(45 - 34, 8 + dy, 68, 1, alpha(METAL[3], 60)); t.rect(45 - 26, 7 + dy, 52, 1, alpha(METAL[3], 34))
    t.rect(45 - demi, 8 + dy, demi * 2, 2, METAL[3 if demi > 20 else 4]); t.rect(45 - demi, 8 + dy, demi * 2, 1, METAL[4])
    if f % 2:                                                             # rotor de queue
        t.rect(4, 2 + dy, 1, 9, METAL[4])
    else:
        t.rect(0, 6 + dy, 9, 1, METAL[4])
    t.ellipse(4, 6 + dy, 4.5, 4.5, alpha(METAL[3], 46))
    for cx in (39, 53):                                                   # patins
        t.trait(cx, 29 + dy, cx - 1, 33 + dy, METAL[2])
    t.rect(34, 34 + dy, 24, 1, METAL[3]); t.pt(59, 33 + dy, METAL[3])
    t.pt(46, 31 + dy, MAGENTA[4] if f % 3 == 0 else MAGENTA[1])           # feu anticollision
    if f % 3 == 0:
        t.ellipse(46, 31 + dy, 2.5, 2.5, alpha(MAGENTA[3], 70))
    t.pt(3, 13 + dy, BLANC[4] if f % 6 < 2 else METAL[1])
    t.contour()
    return t


def avion(t, x, y, f, robe, aile):
    for k in range(5):                                                    # traînée
        t.rect(x - 4 - k * 5 - (f * 2) % 5, y + 9 + (k % 2), 3, 1, alpha(LUMIERE, 120 - k * 22))
    t.poly([(x + 24, y + 5), (x + 36, y + 5), (x + 33, y), (x + 25, y)], lambda px, py: aile[1])                 # aile du fond
    t.poly([(x + 2, y + 7), (x, y - 3), (x + 5, y - 3), (x + 11, y + 6)], lambda px, py: robe[3 if px < x + 4 else 2])   # dérive
    corps = [(x, y + 8), (x + 6, y + 5), (x + 40, y + 4), (x + 50, y + 7), (x + 52, y + 9), (x + 50, y + 11), (x + 40, y + 13), (x + 6, y + 11)]
    t.poly(corps, lambda px, py: robe[4 if py <= y + 5 else 3 if py <= y + 7 else 2 if py <= y + 10 else 1 if py <= y + 12 else 0])
    for bande in (16, 20):                                                # bandes d'escadrille
        t.rect(x + bande, y + 5, 2, 8, MAGENTA[3])
    t.ellipse(x + 11, y + 9, 2, 2, BLANC[3]); t.pt(x + 11, y + 9, MAGENTA[2])
    for px in range(x + 30, x + 42):                                      # verrière et son éclat
        for py in range(y + 1, y + 6):
            if ((px - x - 36) / 6) ** 2 + ((py - y - 5) / 4) ** 2 <= 1:
                t.pt(px, py, CYAN[4] if (px + py + f) % 7 == 0 else CYAN[1])
    t.poly([(x + 22, y + 9), (x + 39, y + 9), (x + 31, y + 19), (x + 15, y + 19)],                               # aile proche
           lambda px, py: aile[4 if py == y + 9 else 3 if (px - py) % 9 < 6 else 2])
    t.rect(x + 15, y + 19, 17, 1, aile[0]); t.pt(x + 16, y + 18, MAGENTA[4] if f % 4 < 2 else MAGENTA[1])
    t.rect(x + 52, y + 8, 3, 3, METAL[3]); t.pt(x + 54, y + 9, METAL[4])  # casserole d'hélice
    pale = [9, 6, 2, 6][f % 4]
    t.ellipse(x + 55, y + 9, 1.6, 9, alpha(METAL[4], 42))                 # disque flou de l'hélice
    t.rect(x + 55, y + 9 - pale, 1, pale * 2 + 1, METAL[4])


def escadrille(f):
    t = Toile(128, 66)
    avion(t, 20, 8 + [0, 1, 1, 0][f % 4], f + 1, CYAN, VIOLET)
    avion(t, 22, 44 + [1, 0, 0, 1][f % 4], f + 2, rampe("#6FE3FF"), MAGENTA)
    avion(t, 66, 25 + [0, 0, 1, 1][f % 4], f, BLANC, CYAN)
    t.contour()
    return t


def vaisseau(f):
    t = Toile(62, 32)
    long = [12, 16, 11, 17, 13, 15][f % 6]                                # flamme : cœur blanc, cyan, magenta
    for i in range(long):
        for r, c in ((5.0, alpha(MAGENTA[2], 150)), (3.4, alpha(CYAN[3], 210)), (1.6, LUMIERE)):
            demi = r * (1 - i / long) + ((i + f) % 2) * .5
            t.rect(18 - i, 16 - demi, 1, demi * 2 + 1, c)
    t.poly([(22, 10), (15, 2), (24, 2), (33, 9)], lambda x, y: MAGENTA[3 if y < 5 else 2])        # ailerons
    t.poly([(22, 22), (15, 30), (24, 30), (33, 23)], lambda x, y: MAGENTA[1 if y > 26 else 2])
    coque = [(18, 16), (25, 9), (44, 8), (56, 14), (60, 16), (56, 18), (44, 24), (25, 23)]
    t.poly(coque, lambda x, y: BLANC[4 if y <= 10 else 3 if y <= 13 else 2 if y <= 18 else 1 if y <= 21 else 0])
    t.rect(16, 12, 4, 9, METAL[1]); t.rect(16, 12, 4, 1, METAL[3])        # tuyère
    for x in range(36, 50):                                               # cockpit et reflet
        for y in range(10, 17):
            if ((x - 43) / 7) ** 2 + ((y - 13) / 3.4) ** 2 <= 1:
                t.pt(x, y, CYAN[4] if (x - y + f) % 8 < 2 else CYAN[1] if y > 13 else CYAN[2])
    t.rect(27, 16, 22, 1, METAL[1]); t.rect(30, 19, 2, 2, VIOLET[3]); t.rect(34, 19, 2, 2, VIOLET[3])
    t.pt(58, 16, MAGENTA[4] if f % 3 == 0 else MAGENTA[2])
    t.contour()
    for k in range(4):                                                    # étincelles derrière
        t.pt(4 - k + (f * 3 + k * 5) % 9, 12 + (k * 3 + f) % 9, alpha(LUMIERE, 170 - k * 30))
    return t


def creature(t, cx, cy, f, peau):
    bat = math.sin(f * math.pi / 3)
    t.ellipse(cx, cy + 15, 7, 1.6, alpha(peau[3], 46))                    # halo sous le ventre
    for k, dx in enumerate((-6, -2, 2, 6)):                               # tentacules qui ondulent
        for j in range(7):
            ox = math.sin((j + f + k * 2) * .9) * 1.6
            t.rect(cx + dx + ox, cy + 5 + j, 2, 1, peau[1 if j > 3 else 2])
    for s in (-1, 1):                                                     # antennes et leur bout lumineux
        t.trait(cx + s * 4, cy - 6, cx + s * 7, cy - 11 - bat, peau[3])
        t.ellipse(cx + s * 7, cy - 12 - bat, 1.5, 1.5, MAGENTA[4 if f % 3 == 0 else 3])
        t.ellipse(cx + s * 7, cy - 12 - bat, 3, 3, alpha(MAGENTA[3], 60 if f % 3 == 0 else 26))
    t.sphere(cx, cy, 10, 7.5, peau)
    t.rect(cx - 8, cy + 5, 17, 2, peau[0])
    for s in (-1, 1):                                                     # yeux : la pupille balaie, puis cligne
        if f % 6 == 4:
            t.rect(cx + s * 4 - 2, cy - 1, 4, 1, NUIT)
        else:
            t.ellipse(cx + s * 4, cy - 1, 2.4, 2.6, BLANC[4]); t.rect(cx + s * 4 + [-1, 0, 0, 1, 0, 0][f % 6], cy - 1, 2, 2, NUIT)
            t.pt(cx + s * 4 - 1, cy - 2, LUMIERE)
    t.rect(cx - 2, cy + 3, 5, 1, MAGENTA[2])
    for k in range(3):                                                    # taches
        t.pt(cx - 6 + k * 3, cy - 5 + k % 2, peau[4])


def creatures(f):
    t = Toile(80, 60)
    creature(t, 20, 16 + round(math.sin(f) * 1.2), f + 2, rampe("#19D6C0"))
    creature(t, 22, 42 + round(math.cos(f) * 1.2), f + 4, rampe("#9BE81C"))
    creature(t, 58, 28 + round(math.sin(f + 2) * 1.2), f, VERT)
    t.contour()
    return t


def robot(f):
    t = Toile(34, 50)
    sol, a = 40, f * math.pi / 4
    saut = round(abs(math.sin(a)) * 2)
    ombre_sol(t, 16, sol, 9 - saut)
    hy = sol - 13 - saut                                                  # hanches
    for cote, ton in ((-1, [VIOLET[0], VIOLET[0], VIOLET[1], VIOLET[2], VIOLET[3]]), (1, VIOLET)):   # jambes, la plus loin d'abord
        s = math.sin(a) * cote
        gx, gy = 16 + s * 4, hy + 6 - abs(s)
        px, py = gx + s * 3 - 2 * (s < 0), min(sol - 2, gy + 6)
        t.trait(16, hy, gx, gy, ton[2], 3); t.trait(gx, gy, px, py, ton[3], 2)
        t.rect(px - 1, py + 1, 5, 2, METAL[3 if cote > 0 else 1])
    for cote in (-1, 1):                                                  # bras en opposition
        s = -math.sin(a) * cote
        t.trait(16 + cote * 5, hy - 9, 16 + cote * 5 + s * 4, hy - 4, METAL[3 if cote > 0 else 1], 2)
        t.ellipse(16 + cote * 5 + s * 5, hy - 3, 1.6, 1.6, CYAN[3 if cote > 0 else 1])
    t.bloc(10, hy - 11, 12, 11, VIOLET)                                   # torse, plaque et voyant
    t.rect(12, hy - 9, 8, 5, VIOLET[1]); t.rect(13, hy - 8, 2, 2, VERT[4] if f % 2 else VERT[1])
    t.rect(17, hy - 8, 2, 1, METAL[3]); t.rect(17, hy - 6, 2, 1, METAL[3])
    t.rect(14, hy - 13, 4, 2, METAL[1])                                   # cou
    t.bloc(9, hy - 24, 14, 11, CYAN)                                      # tête
    for cx, cy in ((9, hy - 24), (22, hy - 24), (9, hy - 14), (22, hy - 14)):
        t.p[cy][cx] = VIDE
    t.rect(11, hy - 21, 10, 5, NUIT)                                      # visière et œil qui balaie
    oeil = 12 + [0, 2, 4, 6, 6, 4, 2, 0][f % 8]
    t.rect(oeil, hy - 20, 2, 3, MAGENTA[4]); t.rect(oeil - 1, hy - 19, 4, 1, alpha(MAGENTA[3], 130))
    for k in range(3):
        t.pt(12 + k, hy - 22 + k, alpha(LUMIERE, 120))
    t.trait(16, hy - 25, 16 + round(math.sin(a) * 1), hy - 29, METAL[3])  # antenne
    t.ellipse(16 + round(math.sin(a) * 1), hy - 30, 1.5, 1.5, MAGENTA[4] if f % 4 < 2 else MAGENTA[2])
    t.contour()
    if f % 4 == 1:                                                        # poussière au contact du pied
        for k in range(3):
            t.ellipse(6 - k * 2, sol - 1 - k, 1.5, 1, alpha(METAL[4], 110 - k * 30))
    t.reflet(sol, 8, f)
    return t


SCENES = {   # nom : (fonction d'une image, nombre d'images)
    "salle-1": (lambda f: salle(f, (0, 1, 2)), 8), "salle-2": (lambda f: salle(f + 3, (2, 0, 1)), 8),
    "creatures": (creatures, 6), "vaisseau": (vaisseau, 6), "course": (course, 8),
    "helico": (helico, 6), "escadrille": (escadrille, 4), "robot": (robot, 8),
}


def png(chemin, l, h, lignes):
    def bloc(nom, donnees):
        return struct.pack(">I", len(donnees)) + nom + donnees + struct.pack(">I", zlib.crc32(nom + donnees) & 0xFFFFFFFF)
    brut = b"".join(b"\x00" + bytes(v for px in ligne for v in px) for ligne in lignes)
    chemin.write_bytes(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0))
                       + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, (image, n) in SCENES.items():
        images = [image(f) for f in range(n)]
        l, h = images[0].l, images[0].h
        assert all(i.l == l and i.h == h for i in images), nom
        png(SORTIE / f"{nom}.png", l * n, h, [sum((i.p[y] for i in images), []) for y in range(h)])
        print(f"{nom}.png  --l: {l}; --ht: {h}; --n: {n};  {(SORTIE / f'{nom}.png').stat().st_size} octets")


if __name__ == "__main__":
    main()
