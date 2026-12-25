"""Distribution exacte du total final du croupier selon sa carte visible.

Le sabot est décrit par dix compteurs : index 0 = as, 1 = 2, ..., 9 = cartes à
10 points (10, valet, dame, roi). Le calcul énumère toutes les suites de cartes
que le croupier peut tirer et pèse chacune par ce qui reste dans le sabot.
Les arrondis ne sont faits qu'à l'affichage : avec ``exact=True`` on obtient des
fractions, avec ``exact=False`` des flottants.
"""
from fractions import Fraction
from functools import lru_cache

UPCARDS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 1)   # 1 = as, 10 = toute carte à 10 points
OUTCOMES = ("17", "18", "19", "20", "21", "BJ", "bust")


def _shoe(decks, upcard):
    counts = [4 * decks] * 9 + [16 * decks]
    counts[upcard - 1] -= 1
    return tuple(counts)


def _play(counts, hard, soft, h17, num):
    """Résultats du tirage du croupier depuis la main (hard, soft)."""
    @lru_cache(maxsize=None)
    def go(cnt, hard, soft):
        best = hard + 10 if soft and hard + 10 <= 21 else hard
        if best > 21:
            return (("bust", num(1)),)
        is_soft17 = soft and hard + 10 == 17
        if best >= 18 or (best == 17 and not (h17 and is_soft17)):
            return ((str(best), num(1)),)
        total = sum(cnt)
        res = {}
        for j in range(10):
            if not cnt[j]:
                continue
            p = num(cnt[j]) / total
            nxt = cnt[:j] + (cnt[j] - 1,) + cnt[j + 1:]
            for k, v in go(nxt, hard + j + 1, soft or j == 0):
                res[k] = res.get(k, 0) + p * v
        return tuple(res.items())
    return dict(go(counts, hard, soft))


def dealer_distribution(upcard, decks=6, h17=False, peek=False, exact=False):
    """Probabilités des issues 17, 18, 19, 20, 21, BJ, bust pour une carte visible.

    upcard : 1 (as), 2..9 ou 10 (toute carte à 10 points)
    peek   : False = sans carte cachée (le blackjack du croupier reste une
             issue possible, comme en France) ; True = on sait qu'il n'a pas de
             blackjack (tables américaines, vérification de la carte cachée).
    """
    if upcard not in UPCARDS:
        raise ValueError("carte visible invalide : %r" % (upcard,))
    if decks < 1:
        raise ValueError("au moins un jeu")
    num = Fraction if exact else float
    counts = _shoe(decks, upcard)
    total = sum(counts)
    out = {k: num(0) for k in OUTCOMES}
    for j in range(10):
        if not counts[j]:
            continue
        p = num(counts[j]) / total
        if (upcard == 1 and j == 9) or (upcard == 10 and j == 0):
            out["BJ"] += p
            continue
        nxt = counts[:j] + (counts[j] - 1,) + counts[j + 1:]
        for k, v in _play(nxt, upcard + j + 1, upcard == 1 or j == 0,
                          h17, num).items():
            out[k] += p * v
    if peek:
        rest = 1 - out["BJ"]
        out = {k: (0 * rest if k == "BJ" else v / rest) for k, v in out.items()}
    return out


def table(decks=6, h17=False, peek=False, exact=False):
    """Table complète : {carte visible: distribution}."""
    return {u: dealer_distribution(u, decks, h17, peek, exact) for u in UPCARDS}


def overall_distribution(decks=6, h17=False, exact=False):
    """Distribution toutes cartes visibles confondues (sans carte cachée).

    Pondération : fréquence de chaque carte visible dans un sabot neuf.
    """
    num = Fraction if exact else float
    n = 52 * decks
    out = {k: num(0) for k in OUTCOMES}
    for u in UPCARDS:
        w = num(16 * decks if u == 10 else 4 * decks) / n
        for k, v in dealer_distribution(u, decks, h17, False, exact).items():
            out[k] += w * v
    return out
