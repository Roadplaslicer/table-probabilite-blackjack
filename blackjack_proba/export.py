"""Export CSV et HTML des tables de probabilités du croupier."""
import csv
import html
import itertools

from .dealer import OUTCOMES, UPCARDS, table

LABEL = {1: "As", 10: "10, V, D, R"}
DECKS = (1, 2, 3, 4, 5, 6, 7, 8)
FIELDS = ["decks", "rule", "mode", "upcard"] + list(OUTCOMES)


def _pct(x, digits=1, sep=","):
    return ("%.*f" % (digits, x * 100)).replace(".", sep)


def rows(decks, h17, peek, digits=4):
    rule = "H17" if h17 else "S17"
    mode = "peek" if peek else "no_hole_card"
    for u, dist in table(decks, h17, peek).items():
        r = {"decks": decks, "rule": rule, "mode": mode, "upcard": u}
        for k in OUTCOMES:
            r[k] = "%.*f" % (digits, dist[k] * 100)
        yield r


def write_csv(path, decks_list=DECKS, digits=4):
    """Écrit toutes les configurations (décimales avec point, en pourcent)."""
    n = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for d, h17, peek in itertools.product(decks_list, (False, True), (False, True)):
            for r in rows(d, h17, peek, digits):
                w.writerow(r)
                n += 1
    return n


def html_table(decks=6, h17=False, peek=False, digits=1):
    cols = ["17", "18", "19", "20", "21"] + ([] if peek else ["BJ"]) + ["bust"]
    head = {"bust": "Saute"}
    t = table(decks, h17, peek)
    out = ['<table>', '<caption>%d %s, %s, %s, en %%</caption>' % (
        decks, "jeu" if decks == 1 else "jeux", "H17" if h17 else "S17",
        "sachant que le croupier n'a pas de blackjack" if peek
        else "sans carte cachée")]
    out.append("<thead><tr><th>Carte visible</th>%s</tr></thead>" % "".join(
        "<th>%s</th>" % head.get(c, c) for c in cols))
    out.append("<tbody>")
    for u in UPCARDS:
        cells = "".join("<td>%s</td>" % _pct(t[u][c], digits) for c in cols)
        out.append("<tr><th scope=\"row\">%s</th>%s</tr>" % (
            html.escape(LABEL.get(u, str(u))), cells))
    out.append("</tbody></table>")
    return "\n".join(out)


def write_html(path, decks=6):
    parts = ['<!doctype html>', '<html lang="fr"><head><meta charset="utf-8">',
             '<title>Table probabilité blackjack : total final du croupier</title>',
             '<style>body{font:16px/1.5 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem}'
             'table{border-collapse:collapse;margin:1rem 0;width:100%}'
             'caption{text-align:left;font-weight:600;padding-bottom:.4rem}'
             'th,td{border:1px solid #ccc;padding:.3rem .6rem;text-align:right}'
             'thead th:first-child,tbody th{text-align:left}</style></head><body>',
             '<h1>Table probabilité blackjack</h1>']
    for h17, peek in itertools.product((False, True), (False, True)):
        parts.append(html_table(decks, h17, peek))
    parts.append("</body></html>")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
