# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""O relatório em PDF dos Resultados: mostra o que está escolhido no separador, sempre com fundo claro."""
import html
import os
import time

import numpy as np
from PySide6.QtCore import QBuffer, QIODevice, QMarginsF, QPoint, QUrl
from PySide6.QtGui import QFont, QImage, QPageSize, QPdfWriter, QTextDocument
from PySide6.QtWidgets import QWidget

from .idioma import _t
from .plots import THEMES, Plot
from .widgets import fmt_re

ZOOM = 3                                               # as imagens levam o triplo dos pontos, para se lerem bem em papel
CSS = """body { color: #1b2126; } h1 { font-size: 17pt; } h2 { font-size: 12.5pt; } p { font-size: 9.5pt; } p.small { font-size: 8.5pt; color: #5d6770; }
th { font-size: 7.5pt; color: #5d6770; background-color: #f3f5f6; } td { font-size: 7.5pt; }"""


class Report:
    def __init__(self, page):
        self.page, self.doc, self.n, self.out = page, QTextDocument(), 0, []
        self.doc.setDefaultFont(QFont("Segoe UI", 9))
        self.doc.setDefaultStyleSheet(CSS)

    def picture(self, img, width):
        """O código HTML de uma imagem, com a largura em pontos de ecrã."""
        self.n += 1
        u = f"img{self.n}.png"
        self.doc.addResource(QTextDocument.ImageResource, QUrl(u), img)
        return f'<img src="{u}" width="{width}" height="{round(width * img.height() / img.width())}">'

    def chart(self, series, x, y, title="", size=(400, 260), width=310, **o):
        p = Plot(x, y, title, legend=False, **{k: v for k, v in o.items() if k in ("aspect", "invert_y")})
        p.theme = THEMES["light"]
        p.setMinimumSize(1, 1)
        p.resize(*size)
        p.retheme()
        # a caneta não cresce com a resolução da imagem: sem isto, as linhas saíam finas demais em papel
        p.set_data([dict(q, width=q.get("width", 2) * ZOOM) for q in series], hlines=o.get("hlines", ()))
        img = QImage(size[0] * ZOOM, size[1] * ZOOM, QImage.Format_RGB32)
        img.setDevicePixelRatio(ZOOM)
        for _ in range(2):                             # à segunda, a margem dos números já tem a largura certa
            QWidget.render(p, img, QPoint())
        p.deleteLater()
        return self.picture(img, width)

    def head(self, t):
        self.out.append(f"<h2>{html.escape(t)}</h2>")

    def text(self, t, small=False):
        if t:
            self.out.append(f'<p{" class=small" if small else ""}>{html.escape(t)}</p>')

    def table(self, heads, rows, left=1):
        """rows: textos, ou ("html", código) para uma célula já pronta."""
        cell = lambda s: s[1] if isinstance(s, tuple) else html.escape(s)
        al = lambda j: "left" if j < left else "right"
        self.out.append('<table width="100%" cellspacing="0" cellpadding="3" border="0.5" style="border-collapse: collapse; border-color: #c3cad0;"><thead><tr>'
                        + "".join(f'<th align="{al(j)}"{"" if h else " width=40"}>{html.escape(h)}</th>' for j, h in enumerate(heads)) + "</tr></thead>"
                        + "".join("<tr>" + "".join(f'<td align="{al(j)}">{cell(s)}</td>' for j, s in enumerate(r)) + "</tr>" for r in rows) + "</table>")

    def grid(self, pics):
        self.out.append('<table width="100%" cellspacing="0" cellpadding="2">' + "".join(
            "<tr>" + "".join(f"<td>{x}</td>" for x in pics[i:i + 2]) + "</tr>" for i in range(0, len(pics), 2)) + "</table>")


def _cells(t):
    return [[t.item(i, j).text() for j in range(t.columnCount())] for i in range(t.rowCount())]


def build(page, version):
    """O PDF, em bytes."""
    from . import pages_res as R                       # as duas páginas precisam uma da outra
    r, w, c = Report(page), page.win, page.case()
    cs, sets, f = page.curves(c), page.shown_sets(c), page.force
    name = os.path.splitext(os.path.basename(w.path))[0] if w.path else sets[0]["name"]
    r.out.append(f"<h1>{html.escape(name)}</h1>")
    r.text(_t("Relatório do Foil Studio {0}, {1}. Cálculos 2D.").format(version, time.strftime("%Y-%m-%d %H:%M")), True)
    # montagens e condições
    r.head(_t("Montagens e condições") if len(sets) > 1 else _t("Montagem e condições"))
    # a que está à vista fica por cima e mais fina, para se verem as duas onde coincidem
    ser = [dict(x=x, y=y, slot=s["slot"], width=1.2 if s is sets[0] else 3) for s in sets[::-1] for x, y in s["shape"]]
    if ser:
        r.out.append("<p>" + r.chart(ser, "x", "y", size=(800, 240), width=630, aspect=True, hlines=[(0, "")] if any(s["ground"] for s in sets) else ()) + "</p>")
    mark = lambda slot, dash=0: ("html", r.picture(R.line_mark(slot, dash, THEMES["light"], ZOOM), 30))
    r.table(["", _t("Montagem"), _t("Perfis"), "Re", "Mach", _t("Solo")],
            [[mark(s["slot"]), s["name"], str(len(s["shape"])) if s["shape"] else "–", fmt_re(s["re"]), f"{s['mach']:g}", _t("sim") if s["ground"] else _t("não")] for s in sets], 6)
    r.text(page.note.text(), True)
    # gráficos
    r.head(_t("Gráficos"))
    r.table(["", _t("Curva"), _t("Pontos"), _t("De"), _t("Até")],
            [[mark(q["slot"], q["dash"]), q["name"], str(len(q["cols"]["alpha"])), f"{q['cols']['alpha'].min() + 0.:g}°", f"{q['cols']['alpha'].max() + 0.:g}°"] for q in cs], 2)
    pics = []
    for x, y in [(p[0], p[1]) for p in R.PLOTS] + [("alpha", "sep"), ("alpha", "xcp")]:
        s = page._series(cs, x, y)
        if s:
            pics.append(r.chart(s, R.AXES[x], R.AXES[y]))
    r.grid(pics)
    # resumo: uma linha por curva, que em papel cabe melhor do que uma coluna
    r.head(_t("Resumo"))
    r.table([_t("Curva")] + R.SummaryTable.rows(), [[q["name"]] + R.SummaryTable.cells(R.summary(q["cols"])) for q in cs])
    r.text(page.brief.foot.text(), True)
    # forças
    if f.t.rowCount():
        r.head(_t("Forças a {0}").format(f.pick.currentText()))
        r.text(_t("Corda {0}, envergadura {1}, velocidade {2}, densidade do ar {3}.").format(*(q.text() for q in (f.chord, f.span, f.speed, f.rho))))
        r.table(f.heads, _cells(f.t), 2)
        r.text(f.say.text(), True)
    res = f.surface(c, f.pick.currentData()) if f.marks.rowCount() else None
    if res:
        n = f.names(c)
        r.head(_t("Superfície no XFOIL, a {0}").format(f.pick.currentText()))
        close = lambda v: np.r_[v, v[0]]
        r.out.append("<p>" + r.chart([dict(x=close(s["xy"][:, 0]), y=close(s["cp"]), slot=1, dash=i % 4, width=2) for i, s in enumerate([res])], "x", "Cp",
                                     size=(800, 300), width=630, invert_y=True) + "</p>")
        if len(n) > 1:
            r.table(["", _t("Perfil")], [[mark(0, i % 4), x] for i, x in enumerate(n)], 2)
        r.table([f.marks.horizontalHeaderItem(j).text() for j in range(f.marks.columnCount())], _cells(f.marks))
        r.text(_t("As posições medem-se na corda de cada perfil: 0 é o nariz, 1 é o bordo de fuga."), True)
    # alturas ao chão
    if page.high.series:
        r.head(_t("Alturas ao chão"))
        r.grid([r.chart(s, x, y) for s, x, y in page.high.charts()])
        r.table(page.high.heads, page.high.rows(), 1)
    # pontos
    r.head(_t("Todos os pontos"))
    r.table(page.table.heads, _cells(page.table.t), 2)
    r.doc.setHtml("<body>" + "".join(r.out) + "</body>")
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    pdf = QPdfWriter(buf)
    pdf.setResolution(300)
    pdf.setPageSize(QPageSize(QPageSize.A4))
    pdf.setPageMargins(QMarginsF(0, 0, 0, 0))          # o QTextDocument já deixa 2 cm a toda a volta
    pdf.setTitle(name)
    pdf.setCreator(f"Foil Studio {version}")
    r.doc.print_(pdf)
    del pdf                                            # só aqui é que o ficheiro fica completo
    return bytes(buf.data())
