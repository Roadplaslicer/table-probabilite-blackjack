"""Vérification Monte-Carlo : tirage réel dans un sabot mélangé."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from blackjack_proba import OUTCOMES, dealer_distribution  # noqa: E402


def simulate(upcard, decks, h17, n, seed=1):
    rnd = random.Random(seed)
    base = [v for v in range(1, 10) for _ in range(4 * decks)] + [10] * (16 * decks)
    base.remove(upcard)
    res = dict.fromkeys(OUTCOMES, 0)
    for _ in range(n):
        shoe = rnd.sample(base, 12)          # 12 cartes suffisent largement
        hand = [upcard] + shoe[:1]
        if sorted(hand) in ([1, 10], ):
            res["BJ"] += 1
            continue
        i = 1
        while True:
            s = sum(hand)
            soft = 1 in hand and s + 10 <= 21
            best = s + 10 if soft else s
            if best > 21:
                res["bust"] += 1
                break
            if best > 17 or (best == 17 and not (h17 and soft)):
                res[str(best)] += 1
                break
            hand.append(shoe[i])
            i += 1
    return {k: v / n for k, v in res.items()}


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    worst = 0.0
    for h17 in (False, True):
        for up in (2, 6, 10, 1):
            ex = dealer_distribution(up, 6, h17)
            sim = simulate(up, 6, h17, n)
            gap = max(abs(ex[k] - sim[k]) for k in OUTCOMES)
            worst = max(worst, gap)
            print("%s carte %2d : écart max %.2f point(s)" % (
                "H17" if h17 else "S17", up, gap * 100))
    print("écart maximal : %.2f point(s) sur %d tirages par cas" % (worst * 100, n))
