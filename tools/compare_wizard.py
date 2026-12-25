"""Compare les tables à celles de Wizard of Odds (règles européennes, sans vérification).

Nécessite curl et un accès réseau : python tools/compare_wizard.py
"""
import re
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from blackjack_proba import dealer_distribution  # noqa: E402

URL = "https://wizardofodds.com/games/blackjack/appendix/2b/"
KEYS = ("17", "18", "19", "20", "21", "BJ", "bust")


def fetch():
    return subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", URL], check=True,
                          capture_output=True, text=True).stdout


def main():
    page = fetch()
    cells = lambda r: [re.sub(r"<[^>]+>", "", c).strip()
                       for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S)]
    worst, n = 0.0, 0
    words = {w: i for i, w in enumerate(
        "Zero One Two Three Four Five Six Seven Eight".split())}
    pat = r"(\d|One|Two|Three|Four|Five|Six|Seven|Eight) Decks? — Dealer (Stands|Hits) on Soft 17(.*?)</table>"
    for m in re.finditer(pat, page, flags=re.S):
        decks = int(m.group(1)) if m.group(1).isdigit() else words[m.group(1)]
        h17 = m.group(2) == "Hits"
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(3), flags=re.S):
            c = cells(r)
            if len(c) != 8 or c[0] in ("All", "Dealer's up Card"):
                continue
            up = 1 if c[0] == "Ace" else int(c[0])
            mine = dealer_distribution(up, decks, h17)
            for k, v in zip(KEYS, c[1:]):
                worst = max(worst, abs(mine[k] - float(v)))
                n += 1
    print("%d valeurs comparées, écart maximal %.2e (en probabilité)" % (n, worst))


if __name__ == "__main__":
    main()
