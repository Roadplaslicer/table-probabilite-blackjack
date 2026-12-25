import argparse
import sys

from .dealer import OUTCOMES, UPCARDS, overall_distribution, table
from .export import LABEL, _pct, write_csv, write_html


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="python -m blackjack_proba",
        description="Distribution exacte du total final du croupier par carte visible.")
    ap.add_argument("--decks", type=int, default=6, help="nombre de jeux (1 à 8)")
    ap.add_argument("--h17", action="store_true", help="le croupier tire sur 17 souple")
    ap.add_argument("--peek", action="store_true",
                    help="sachant que le croupier n'a pas de blackjack")
    ap.add_argument("--csv", metavar="FICHIER", help="écrit toutes les configurations 1 à 8 jeux")
    ap.add_argument("--html", metavar="FICHIER", help="écrit les quatre tables HTML pour --decks")
    ap.add_argument("--overall", action="store_true", help="distribution toutes cartes confondues")
    a = ap.parse_args(argv)
    if a.csv:
        print("%d lignes écrites dans %s" % (write_csv(a.csv), a.csv))
    if a.html:
        write_html(a.html, a.decks)
        print("HTML écrit dans %s" % a.html)
    if a.overall:
        for h17 in (False, True):
            o = overall_distribution(a.decks, h17)
            print("%s : %s" % ("H17" if h17 else "S17", "  ".join(
                "%s=%s" % (k, _pct(o[k])) for k in OUTCOMES)))
    if not (a.csv or a.html or a.overall):
        t = table(a.decks, a.h17, a.peek)
        cols = [c for c in OUTCOMES if not (a.peek and c == "BJ")]
        print("%d jeu(x), %s, %s (en %%)" % (a.decks, "H17" if a.h17 else "S17",
              "avec vérification" if a.peek else "sans carte cachée"))
        print("%-12s" % "Visible" + "".join("%7s" % c for c in cols))
        for u in UPCARDS:
            print("%-12s" % LABEL.get(u, u) + "".join("%7s" % _pct(t[u][c]) for c in cols))
    return 0


if __name__ == "__main__":
    sys.exit(main())
