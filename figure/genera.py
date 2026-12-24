"""Rifà le figure del README dai numeri di risultati.md.

    python3 -B figure/genera.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path as Tratto

QUI = Path(__file__).parent
FONDO, INCHIOSTRO, SECONDO, GRIGLIA, BASE = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLU, ARANCIO = "#257de0", "#f47230"
plt.rcParams.update({"font.family": ["Arial", "Helvetica Neue", "sans-serif"], "font.size": 9, "svg.fonttype": "path",
                     "text.color": INCHIOSTRO, "axes.edgecolor": BASE, "axes.labelcolor": SECONDO, "xtick.color": SECONDO,
                     "ytick.color": SECONDO, "axes.linewidth": 0.8, "figure.dpi": 100, "savefig.dpi": 100})


def numero(v, cifre=1):
    return f"{v:.{cifre}f}".replace(".", ",")


def tela(titolo, sotto, alto=4.2, sinistra=0.09, destra=0.97, sopra=0.80, basso=0.13):
    fig = plt.figure(figsize=(8, alto), facecolor=FONDO)
    ax = fig.add_axes([sinistra, basso, destra - sinistra, sopra - basso], facecolor=FONDO)
    fig.text(0.03, 0.94, titolo, fontsize=12, fontweight="bold", va="center")
    fig.text(0.03, 0.875, sotto, fontsize=9, color=SECONDO, va="center")
    for lato in ("top", "right", "left"):
        ax.spines[lato].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.set_axisbelow(True)
    return fig, ax


def barra(ax, x0, y0, x1, y1, colore, verso):
    sx, sy = abs(ax.transData.transform((1, 1)) - ax.transData.transform((0, 0)))
    a, c, b, d, rx, ry = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), 4 / sx, 4 / sy
    if verso == "su":
        punti = [(a, b), (a, d - ry), (a, d), (a + rx, d), (c - rx, d), (c, d), (c, d - ry), (c, b), (a, b)]
    else:
        punti = [(a, b), (c - rx, b), (c, b), (c, b + ry), (c, d - ry), (c, d), (c - rx, d), (a, d), (a, b)]
    M, L, C = Tratto.MOVETO, Tratto.LINETO, Tratto.CURVE3
    ax.add_patch(PathPatch(Tratto(punti, [M, L, C, C, L, C, C, L, L]), facecolor=colore, edgecolor="none"))


def spessore(ax, punti=22, verso="su"):
    (a, b), (c, d) = ax.transData.transform((0, 0)), ax.transData.transform((1, 1))
    return punti / abs(c - a) if verso == "su" else punti / abs(d - b)


def salva(fig, nome):
    fig.savefig(QUI / f"{nome}.svg", facecolor=FONDO)
    plt.close(fig)


def foglio(alto, titolo, sotto):
    fig = plt.figure(figsize=(8, alto / 100), facecolor=FONDO); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 800); ax.set_ylim(alto, 0); ax.axis("off")
    ax.text(24, 30, titolo, fontsize=12, fontweight="bold", va="center")
    ax.text(24, 52, sotto, fontsize=9, color=SECONDO, va="center")
    return fig, ax


def scatola(ax, x, y, w, h, titolo, righe, pieno="#f9f9f9"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", facecolor=pieno, edgecolor=BASE, linewidth=1))
    ax.text(x + 14, y + 22, titolo, fontsize=10.5, fontweight="bold", va="center")
    for k, (forte, resto) in enumerate(righe):
        scritta = ax.text(x + 14, y + 46 + 19 * k, forte, fontsize=9.5, fontweight="bold", va="center")
        ax.annotate("  " + resto, xy=(1, 0.5), xycoords=scritta, va="center", fontsize=9, color=SECONDO)


def freccia(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=BASE, linewidth=1.5, shrinkA=0, shrinkB=0, mutation_scale=11))


def schema_occhio():
    fig, ax = foglio(490, "L'occhio: rifare la matrice pulita partendo da quella sporcata", "Autoencoder convoluzionale a vincitore unico, in numpy · quello che fa un corpo con ogni matrice che riceve")
    scatola(ax, 24, 80, 232, 92, "Matrice vista", [("40 × 30", "numeri"), ("grigi", "di un pezzo di fotogramma")], pieno="#eef5fe")
    scatola(ax, 284, 80, 232, 92, "Disturbo", [("rumore a caso", "sommato"), ("255 livelli", "alla nascita, poi scende")], pieno="#fef3ec")
    scatola(ax, 544, 80, 232, 92, "Due strati di convoluzione", [("5 × 5", "da 1 a 16, poi a 32 mappe"), ("ReLU", "dopo ogni strato")])
    scatola(ax, 544, 212, 232, 92, "Un vincitore per zona", [("zone 10 × 10", "in ogni mappa"), ("uno acceso", "gli altri a zero")])
    scatola(ax, 284, 212, 232, 92, "Pezzi sommati", [("25 × 25", "il pezzo di ogni mappa"), ("pezzo × forza", "dove ha vinto")])
    scatola(ax, 24, 212, 232, 92, "Matrice rifatta", [("codice", "forza e posto dei vincitori"), ("nient'altro", "entra nel disegno")], pieno="#eef5fe")
    scatola(ax, 24, 344, 752, 102, "Studio senza sosta, in un filo a parte", [("errore", "= matrice rifatta − matrice pulita, spinto indietro nella rete (retropropagazione, Adam)"), ("lotto di 8", "una matrice appena vista + 7 ricordi presi a caso fra 256"),
                                                                             ("disturbo nuovo", "= mediana dell'errore assoluto / 0,6745: scende da solo mentre l'occhio impara")])
    for tratto in ((256, 126, 284, 126), (516, 126, 544, 126), (660, 172, 660, 212), (544, 258, 516, 258), (284, 258, 256, 258), (140, 304, 140, 344)):
        freccia(ax, *tratto)
    ax.text(24, 468, "Nessun peso salvato e nessuna rete già addestrata: a ogni avvio si riparte da numeri a caso.", fontsize=9, color=SECONDO, va="center")
    salva(fig, "schema-occhio")


def concentrazione():
    fig, ax = foglio(470, "La concentrazione: matrici fitte dove l'immagine ha più entropia", "Albero a quattro rami sul fotogramma 320 × 240 · esempio con 3 corpi: 22 matrici (2 grosse, 4 medie, 16 fini)")
    X, Y, tinte = 24, 84, {4: "#eeeeee", 2: "#cfe3fa", 1: "#8fbdf0"}
    foglie = [(0, 0, 4), (0, 120, 4), (160, 0, 2), (240, 0, 2), (160, 180, 2), (240, 180, 2)] + [(x + 40 * i, y + 30 * j, 1) for x, y in ((160, 60), (240, 60), (160, 120), (240, 120)) for i in (0, 1) for j in (0, 1)]
    for x, y, s in foglie:
        ax.add_patch(Rectangle((X + x, Y + y), 40 * s, 30 * s, facecolor=tinte[s], edgecolor=FONDO, linewidth=2))
    for x, y, nome in ((80, 60, "grossa"), (80, 180, "grossa"), (200, 30, "media"), (280, 30, "media"), (200, 210, "media"), (280, 210, "media")):
        ax.text(X + x, Y + y, nome, ha="center", va="center", fontsize=9, color=SECONDO)
    for k, (s, nome, resto) in enumerate(((4, "grossa", "160 × 120 pixel, ridotta di 4"), (2, "media", "80 × 60 pixel, ridotta di 2"), (1, "fine", "40 × 30 pixel, com'è"))):
        ax.add_patch(Rectangle((X + 2, Y + 256 + 22 * k), 14, 12, facecolor=tinte[s], edgecolor="none"))
        scritta = ax.text(X + 26, Y + 262 + 22 * k, nome, fontsize=9.5, fontweight="bold", va="center")
        ax.annotate("  " + resto, xy=(1, 0.5), xycoords=scritta, va="center", fontsize=9, color=SECONDO)
    ax.text(X, Y + 336, "Ogni matrice arriva al corpo come 40 × 30 numeri:\nstesso lavoro per matrice, più dettaglio dove serve.", fontsize=9, color=SECONDO, va="center", linespacing=1.4)
    scatola(ax, 372, 84, 404, 74, "1. Si parte dal fotogramma intero", [("una matrice sola", "320 × 240 pixel, ridotta di 8")])
    scatola(ax, 372, 178, 404, 112, "2. Si spezza in 4 la matrice più ricca", [("entropia", "dell'istogramma dei grigi, sulla matrice com'è vista"), ("a ogni fotogramma", "l'albero si rifà da capo"), ("fino a 8 per corpo", "con 3 corpi: 7 tagli, 22 matrici")], pieno="#eef5fe")
    scatola(ax, 372, 310, 404, 93, "3. Ai corpi, a giro", [("ordinate per entropia", "una a testa, a giro"), ("la testa", "ingrandisce e incolla le matrici rifatte")])
    freccia(ax, 574, 158, 574, 178); freccia(ax, 574, 290, 574, 310)
    ax.text(24, 448, "La forma dell'albero è quella contata nella verifica finale. I posti delle matrici nel disegno sono d'esempio.", fontsize=9, color=SECONDO, va="center")
    salva(fig, "concentrazione")


def tentativi():
    fig, ax = foglio(500, "Cinque tentativi in tre giorni", "Dal 21 al 23 dicembre 2026 · in blu la strada tenuta")
    righe = [("01_forme", "21 dicembre", "Catalogo di forme 8 × 8 con regole scritte a mano\n(un dizionario di pezzetti)", "Chiuso: ricorda, non vede", "errore 5,6 su 255 (prima 14,2);\nin movimento resta una macchia"),
             ("02_neuroni", "22 dicembre", "Neuroni che guardano tutta l'immagine,\npochi accesi, nati dalla differenza non spiegata", "Sospeso: riconosce il posto, non la forma", "stessa forma altrove 6–12%,\naltra forma nello stesso posto 40–58%"),
             ("03_reticolo", "22 dicembre", "Un neurone per pixel, rete ricorrente fra vicini,\ncalcolo sulla grafica integrata", "Stabile, ma legato al posto", "errore 0,34–0,48 su 255;\nstessa forma altrove 0–6%"),
             ("04_occhi", "22 dicembre", "Tipi di neurone condivisi: i legami valgono\nin tutta l'immagine, i tipi nascono", "Prima identità sopra il «dove»", "stessa forma 76–80%, altra forma 57–60%;\ncol rumore 83% contro 77%"),
             ("05_classico", "22–23 dicembre", "Rete classica: autoencoder convoluzionale\na vincitore unico, che toglie il disturbo", "Tenuto: è l'occhio di questo repository", "stessa forma altrove 88–94%, altra forma 68%\n(sul corpo, dopo 7 minuti di vita)")]
    for x, nome in ((64, "Tentativo"), (186, "Cosa provava"), (486, "Com'è finito")):
        ax.text(x, 84, nome, fontsize=9, color=SECONDO, va="center")
    ax.plot([24, 776], [98, 98], color=GRIGLIA, linewidth=0.8)
    ax.plot([40, 40], [128, 448], color=BASE, linewidth=1.5, solid_capstyle="round")
    for k, (nome, giorno, cosa, esito, numeri) in enumerate(righe):
        y = 128 + 80 * k
        ax.plot(40, y, "o", color=BLU if k == 4 else BASE, markersize=9, markeredgecolor=FONDO, markeredgewidth=2)
        ax.text(64, y, nome, fontsize=10.5, fontweight="bold", va="center")
        ax.text(64, y + 18, giorno, fontsize=9, color=SECONDO, va="center")
        ax.text(186, y - 8, cosa, fontsize=9, va="top", linespacing=1.45)
        ax.text(486, y, esito, fontsize=9.5, fontweight="bold", va="center")
        ax.text(486, y + 9, numeri, fontsize=9, color=SECONDO, va="top", linespacing=1.45)
    salva(fig, "tentativi")


def identita_dove():
    nomi, stessa, altra = ["02_neuroni", "03_reticolo", "04_occhi", "05_classico"], [(6, 12), (4, 29), (76, 80), (88, 94)], [(40, 58), (48, 52), (57, 60), (68, 89)]
    fig, ax = tela("Dal «dove» al «cosa»: quando la stessa forma somiglia a se stessa in un altro posto", "Somiglianza del codice, %, con le forme di prova · da 02 a 04 neuroni in comune fra due codici, in 05 coseno", sopra=0.74)
    ax.set_xlim(-0.6, 3.6); ax.set_ylim(0, 100); ax.set_xticks(range(4), nomi, color=INCHIOSTRO); ax.set_yticks(range(0, 101, 20)); ax.grid(axis="y", color=GRIGLIA, linewidth=0.8)
    r = 3.5 / abs(ax.transData.transform((0, 1))[1] - ax.transData.transform((0, 0))[1])
    for i in range(4):
        for dx, (a, b), colore in ((-0.16, stessa[i], BLU), (0.16, altra[i], ARANCIO)):
            ax.plot([i + dx] * 2, [a + r, b - r], color=colore, linewidth=7, solid_capstyle="round")
            ax.text(i + dx, b + 3, f"{a}–{b}", ha="center", va="bottom")
    ax.text(3.16, 58.5, "ancora in discesa", ha="center", va="top", color=SECONDO)
    voci = [plt.Line2D([0], [0], color=BLU, linewidth=6, solid_capstyle="round"), plt.Line2D([0], [0], color=ARANCIO, linewidth=6, solid_capstyle="round")]
    fig.legend(voci, ["Stessa forma in un altro posto", "Altra forma nello stesso posto"], loc="upper left", bbox_to_anchor=(0.025, 0.845), ncol=2, frameon=False, fontsize=9, handlelength=1.4, columnspacing=1.6)
    salva(fig, "identita-dove")


def disturbo_scende():
    minuti, errore, disturbo = [1, 3, 5, 7, 9, 11, 15], [4.66, 2.94, 2.78, 2.03, 1.47, 1.31, 1.31], [8.5, 4.4, 3.9, 3.5, 2.6, 2.2, 2.0]
    fig, ax = tela("Il disturbo scende insieme all'errore, senza un calendario", "Due corpi sulla videocamera, medie a finestre di 2 minuti · livelli di grigio su 255", sopra=0.74)
    ax.set_xlim(0, 17.6); ax.set_ylim(0, 9.5); ax.set_xticks(range(0, 17, 2)); ax.set_yticks(range(0, 10, 2)); ax.set_xlabel("Minuti di vita"); ax.grid(axis="y", color=GRIGLIA, linewidth=0.8)
    for serie, colore in ((disturbo, ARANCIO), (errore, BLU)):
        ax.plot(minuti, serie, color=colore, linewidth=2, solid_joinstyle="round", solid_capstyle="round")
        ax.plot(minuti, serie, "o", color=colore, markersize=6, markeredgecolor=FONDO, markeredgewidth=1.5)
    ax.text(1.3, 8.5, "8,5", va="center"); ax.text(1.3, 4.66, "4,66", va="center"); ax.text(15.35, 2.2, "disturbo 2,0", va="center"); ax.text(15.35, 1.1, "errore 1,31", va="center")
    ax.plot([7, 12], [1.82, 1.82], color=INCHIOSTRO, linewidth=1.5, dashes=(4, 3)); ax.text(9.5, 0.75, "un corpo solo, fra 7 e 12 minuti: 1,82", ha="center", va="center", color=SECONDO)
    voci = [plt.Line2D([0], [0], color=BLU, linewidth=2), plt.Line2D([0], [0], color=ARANCIO, linewidth=2)]
    fig.legend(voci, ["Errore sull'immagine rifatta", "Disturbo che l'occhio si mette da solo"], loc="upper left", bbox_to_anchor=(0.025, 0.845), ncol=2, frameon=False, fontsize=9, handlelength=1.4, columnspacing=1.6)
    salva(fig, "disturbo-scende")


def corpi_in_piu():
    nomi, valori, posti = ["corpo a sinistra", "corpo al centro", "corpo a destra", "primo corpo", "secondo corpo", "terzo corpo"], [4.90, 6.38, 4.77, 4.93, 4.58, 4.52], [1, 2, 3, 5.4, 6.4, 7.4]
    fig, ax = tela("Tre corpi: a fette uguali la fetta di mezzo resta indietro, con la concentrazione no", "Errore medio su 255 a 10 minuti di vita, corpo per corpo · due corse con scene diverse: il confronto è indicativo", alto=4.4, sinistra=0.19, sopra=0.74, basso=0.12)
    ax.set_xlim(0, 7.4); ax.set_ylim(8.1, -0.3); ax.set_yticks(posti, nomi, color=INCHIOSTRO); ax.set_xticks(range(0, 8)); ax.grid(axis="x", color=GRIGLIA, linewidth=0.8); ax.spines["bottom"].set_visible(False); ax.axvline(0, color=BASE, linewidth=0.8)
    w = spessore(ax, 16, "lato")
    for y, v, colore in zip(posti, valori, [BLU] * 3 + [ARANCIO] * 3):
        barra(ax, 0, y - w / 2, v, y + w / 2, colore, "lato")
        ax.text(v + 0.1, y, numero(v, 2), va="center")
    ax.text(0.08, 0.05, "A fette verticali uguali · immagine intera 5,22", va="center", fontweight="bold"); ax.text(0.08, 4.45, "Con la concentrazione · immagine intera 4,58", va="center", fontweight="bold")
    ax.plot([5.86, 5.86], [0.5, 3.5], color=INCHIOSTRO, linewidth=1.5, dashes=(4, 3)); ax.text(5.94, 2.95, "un corpo solo,\nstessa corsa: 5,86", va="center", color=SECONDO, linespacing=1.3)
    voci = [plt.Rectangle((0, 0), 1, 1, color=BLU), plt.Rectangle((0, 0), 1, 1, color=ARANCIO)]
    fig.legend(voci, ["Fette uguali", "Concentrazione"], loc="upper left", bbox_to_anchor=(0.025, 0.845), ncol=2, frameon=False, fontsize=9, handlelength=1.4, columnspacing=1.6)
    salva(fig, "corpi-in-piu")


for figura in (schema_occhio, concentrazione, tentativi, identita_dove, disturbo_scende, corpi_in_piu):
    figura()
