import csv
import io
import itertools
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from blackjack_proba import OUTCOMES, UPCARDS, dealer_distribution, overall_distribution, table  # noqa: E402
from blackjack_proba import export  # noqa: E402


def pct(x):
    return round(float(x) * 100, 1)


def brute(upcard, decks, h17, peek):
    """Deuxième implémentation, sans mémoïsation, en fractions, par listes de cartes."""
    cnt = [4 * decks] * 9 + [16 * decks]
    cnt[upcard - 1] -= 1
    res = dict.fromkeys(OUTCOMES, Fraction(0))

    def value(cards):
        s = sum(cards)
        if 1 in cards and s + 10 <= 21:
            return s + 10, s + 10 == 17 and True
        return s, False

    def rec(cards, p):
        total, soft = value(cards)
        if total > 21:
            res["bust"] += p
            return
        if len(cards) == 2 and total == 21:
            res["BJ"] += p
            return
        if total > 17 or (total == 17 and not (h17 and soft)):
            res[str(total)] += p
            return
        n = sum(cnt)
        for j in range(10):
            if cnt[j]:
                q = Fraction(cnt[j], n)
                cnt[j] -= 1
                rec(cards + [j + 1], p * q)
                cnt[j] += 1

    rec([upcard], Fraction(1))
    if peek:
        r = 1 - res["BJ"]
        res = {k: (Fraction(0) if k == "BJ" else v / r) for k, v in res.items()}
    return res


class TestExact(unittest.TestCase):
    def test_rows_sum_to_one(self):
        for d, h17, peek in itertools.product((1, 2, 6, 8), (False, True), (False, True)):
            for u in UPCARDS:
                dist = dealer_distribution(u, d, h17, peek, exact=True)
                self.assertEqual(sum(dist.values()), 1, (d, h17, peek, u))

    def test_matches_independent_enumeration(self):
        for u in UPCARDS:
            for h17 in (False, True):
                for peek in (False, True):
                    a = dealer_distribution(u, 1, h17, peek, exact=True)
                    b = brute(u, 1, h17, peek)
                    self.assertEqual(a, b, (u, h17, peek))
        # plusieurs jeux : deux cartes visibles représentatives
        for u in (6, 1):
            self.assertEqual(dealer_distribution(u, 2, True, False, exact=True),
                             brute(u, 2, True, False))

    def test_blackjack_only_on_ace_and_ten(self):
        for u in UPCARDS:
            bj = dealer_distribution(u, 6)["BJ"]
            if u in (1, 10):
                self.assertGreater(bj, 0)
            else:
                self.assertEqual(bj, 0)

    def test_blackjack_probabilities_six_decks(self):
        self.assertEqual(dealer_distribution(1, 6, exact=True)["BJ"], Fraction(96, 311))
        self.assertEqual(dealer_distribution(10, 6, exact=True)["BJ"], Fraction(24, 311) )

    def test_h17_only_changes_ace_through_six(self):
        for u in (7, 8, 9, 10):
            self.assertEqual(dealer_distribution(u, 6, False), dealer_distribution(u, 6, True))
        for u in (2, 3, 4, 5, 6, 1):
            self.assertNotEqual(dealer_distribution(u, 6, False), dealer_distribution(u, 6, True))

    def test_h17_busts_more(self):
        for u in (2, 3, 4, 5, 6, 1):
            self.assertGreater(dealer_distribution(u, 6, True)["bust"],
                               dealer_distribution(u, 6, False)["bust"])


class TestPublishedFigures(unittest.TestCase):
    """Chiffres de la page probabilites-blackjack, six jeux."""

    S17 = {
        2: (14.0, 13.4, 13.0, 12.4, 11.8, 0.0, 35.4),
        3: (13.4, 13.1, 12.5, 12.1, 11.5, 0.0, 37.4),
        4: (13.1, 12.4, 12.1, 11.6, 11.2, 0.0, 39.6),
        5: (12.2, 12.2, 11.8, 11.2, 10.8, 0.0, 41.8),
        6: (16.6, 10.6, 10.6, 10.2, 9.7, 0.0, 42.3),
        7: (36.9, 13.8, 7.8, 7.9, 7.4, 0.0, 26.2),
        8: (12.9, 36.0, 12.9, 6.9, 6.9, 0.0, 24.4),
        9: (12.0, 11.7, 35.2, 12.0, 6.1, 0.0, 22.9),
        10: (11.2, 11.2, 11.2, 34.0, 3.5, 7.7, 21.2),
        1: (13.0, 13.1, 13.1, 13.1, 5.4, 30.9, 11.5),
    }
    H17_ROWS = {
        2: (13.0, 13.6, 13.2, 12.6, 12.0, 0.0, 35.7),
        6: (11.5, 11.5, 11.5, 11.0, 10.6, 0.0, 43.9),
        1: (5.7, 14.3, 14.3, 14.3, 6.6, 30.9, 13.9),
    }
    PEEK_ROWS = {
        10: (12.1, 12.1, 12.1, 36.8, 3.8, 0.0, 23.0),
        1: (18.8, 18.9, 18.9, 18.9, 7.7, 0.0, 16.7),
    }

    def check(self, expected, h17, peek):
        for u, row in expected.items():
            d = dealer_distribution(u, 6, h17, peek)
            self.assertEqual(tuple(pct(d[k]) for k in OUTCOMES), row, (u, h17, peek))

    def test_s17(self):
        self.check(self.S17, False, False)

    def test_h17(self):
        self.check(self.H17_ROWS, True, False)

    def test_peek(self):
        self.check(self.PEEK_ROWS, False, True)

    def test_overall(self):
        s = overall_distribution(6, False)
        h = overall_distribution(6, True)
        self.assertEqual([pct(s[k]) for k in OUTCOMES], [14.5, 13.9, 13.4, 18.0, 7.3, 4.7, 28.2])
        self.assertEqual([pct(h[k]) for k in OUTCOMES], [13.3, 14.1, 13.6, 18.2, 7.5, 4.7, 28.6])

    def test_one_deck_five(self):
        self.assertEqual(pct(dealer_distribution(5, 1)["bust"]), 42.9)

    def test_six_vs_eight_decks_within_a_tenth(self):
        for u in UPCARDS:
            a, b = dealer_distribution(u, 6), dealer_distribution(u, 8)
            for k in OUTCOMES:
                self.assertLess(abs(a[k] - b[k]), 0.0015, (u, k))


class TestExport(unittest.TestCase):
    def test_csv_shape(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "p.csv")
            n = export.write_csv(p)
            self.assertEqual(n, 8 * 2 * 2 * 10)
            with open(p, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), n)
            for r in rows:
                s = sum(float(r[k]) for k in OUTCOMES)
                self.assertAlmostEqual(s, 100, delta=0.001)

    def test_html_table(self):
        h = export.html_table(6, False, False)
        self.assertEqual(h.count("<tr>"), 11)
        self.assertIn("<td>42,3</td>", h)
        self.assertNotIn("BJ", export.html_table(6, False, True))


if __name__ == "__main__":
    unittest.main()
