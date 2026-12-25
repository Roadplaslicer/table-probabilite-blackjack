# Table probabilité blackjack

Avec un 6 visible, le croupier dépasse 21 dans 42,3 % des mains, avec un as dans 11,5 % seulement (six jeux, croupier qui reste sur tous les 17, sans carte cachée). Ce dépôt contient le script Python qui calcule exactement la table du total final du croupier pour chaque carte visible, de 1 à 8 jeux, en S17 ou H17, avec les résultats en CSV et en HTML.

![Table probabilité blackjack : histogramme des totaux finaux du croupier et cartes](assets/banner.webp)

Mise à jour : 25.12.2026 · 18+ · Connaître ces probabilités n'enlève rien à l'avantage de la maison. Si jouer cesse d'être un plaisir, [Joueurs Info Service](https://www.joueurs-info-service.fr/) répond gratuitement et sans jugement au 09 74 75 13 13.

## Méthode de calcul exact

Le script ne tire aucune carte au hasard. Il part d'un sabot neuf (4 cartes de chaque valeur de l'as au 9 et 16 cartes à 10 points par jeu), retire la carte visible, puis déroule toutes les suites de cartes que le croupier peut encore tirer. Chaque suite pèse le produit des probabilités de ses tirages, calculées sur ce qui reste dans le sabot à ce moment-là, et les suites qui finissent sur le même total sont additionnées.

Le croupier s'arrête sur 17 ou plus. En S17 il reste sur tous les 17, en H17 il tire sur un 17 souple, c'est-à-dire un 17 où l'as compte 11. L'as compte 11 tant que la main ne dépasse pas 21.

Le calcul accepte des fractions (`exact=True`), ce qui permet de vérifier qu'une ligne vaut exactement 1 :

```python
from blackjack_proba import dealer_distribution

d = dealer_distribution(1, decks=6, exact=True)   # as visible, six jeux
print(d["BJ"])                # 96/311
print(sum(d.values()))        # 1
```

Les 96/311 sont les 96 cartes à 10 points parmi les 311 cartes restantes, soit 30,9 %. Deux simplifications sont assumées. Les cartes des autres joueurs ne sont pas retirées du sabot, et le sabot est supposé neuf.

## Table par carte visible

Lancez `python -m blackjack_proba` pour la configuration par défaut : six jeux, S17, sans carte cachée. Chaque ligne fait 100 % à l'arrondi près.

```text
$ python -m blackjack_proba
6 jeu(x), S17, sans carte cachée (en %)
Visible          17     18     19     20     21     BJ   bust
2              14,0   13,4   13,0   12,4   11,8    0,0   35,4
3              13,4   13,1   12,5   12,1   11,5    0,0   37,4
4              13,1   12,4   12,1   11,6   11,2    0,0   39,6
5              12,2   12,2   11,8   11,2   10,8    0,0   41,8
6              16,6   10,6   10,6   10,2    9,7    0,0   42,3
7              36,9   13,8    7,8    7,9    7,4    0,0   26,2
8              12,9   36,0   12,9    6,9    6,9    0,0   24,4
9              12,0   11,7   35,2   12,0    6,1    0,0   22,9
10, V, D, R    11,2   11,2   11,2   34,0    3,5    7,7   21,2
As             13,0   13,1   13,1   13,1    5,4   30,9   11,5
```

La colonne BJ compte le blackjack du croupier. Elle n'est non nulle qu'avec un as ou une carte à 10 points visible, et la colonne 21 ne contient que les 21 obtenus en trois cartes ou plus. Le total le plus probable dépend de la carte visible : 17 avec un 7 (36,9 %), 18 avec un 8, 19 avec un 9, 20 avec un 10. De 2 à 6, c'est le risque de dépasser 21 qui domine, avec un pic à 42,3 % sur le 6.

Sans regarder la carte visible et en pondérant chaque ligne par sa fréquence dans le sabot, le croupier dépasse 21 dans 28,2 % des mains en S17 (`python -m blackjack_proba --overall`).

## Effet S17/H17

En H17, seules les lignes de l'as, du 2, 3, 4, 5 et 6 changent. À partir du 7 le croupier ne peut plus former de 17 souple, et les lignes sont identiques. Voici la ligne du 6 et celle de l'as, avec `--h17` :

| Carte visible | Règle | 17 | 18 | 19 | 20 | 21 | BJ | Saute |
|---|---|---|---|---|---|---|---|---|
| 6 | S17 | 16,6 | 10,6 | 10,6 | 10,2 | 9,7 | 0,0 | 42,3 |
| 6 | H17 | 11,5 | 11,5 | 11,5 | 11,0 | 10,6 | 0,0 | 43,9 |
| As | S17 | 13,0 | 13,1 | 13,1 | 13,1 | 5,4 | 30,9 | 11,5 |
| As | H17 | 5,7 | 14,3 | 14,3 | 14,3 | 6,6 | 30,9 | 13,9 |

Tirer sur un 17 souple le fait sauter plus souvent (+1,6 point avec un 6, +2,4 points avec un as), mais il transforme aussi beaucoup de 17 en 18 à 21. Toutes cartes visibles confondues, la répartition passe de 14,5 % à 13,3 % de 17 finaux et de 28,2 % à 28,6 % de dépassements.

## Avec ou sans vérification du blackjack

Deux conventions circulent. En blackjack européen, dont la variante française, le croupier n'a qu'une carte pendant que vous jouez : son blackjack fait partie des issues possibles. Dans le jeu américain, il vérifie sa carte cachée avant que vous jouiez avec un as ou un 10 visible, et vous savez que la partie continue parce qu'il n'a pas de blackjack. Les probabilités sont alors conditionnelles (option `--peek`, colonne BJ supprimée) :

| Carte visible | Mode | 17 | 18 | 19 | 20 | 21 | Saute |
|---|---|---|---|---|---|---|---|
| 10, V, D, R | sans carte cachée | 11,2 | 11,2 | 11,2 | 34,0 | 3,5 | 21,2 |
| 10, V, D, R | `--peek` | 12,1 | 12,1 | 12,1 | 36,8 | 3,8 | 23,0 |
| As | sans carte cachée | 13,0 | 13,1 | 13,1 | 13,1 | 5,4 | 11,5 |
| As | `--peek` | 18,8 | 18,9 | 18,9 | 18,9 | 7,7 | 16,7 |

Les lignes de 2 à 9 ne changent pas. Prenez la table qui correspond à la façon dont votre jeu se déroule, sinon vous comparez deux problèmes différents.

## Nombre de jeux

Dans un petit paquet, chaque carte sortie modifie davantage ce qui reste. Probabilité que le croupier dépasse 21 (S17, sans carte cachée), en % :

| Jeux | Visible 2 | Visible 6 | Visible 10 | As |
|---|---|---|---|---|
| 1 | 35,3 | 42,1 | 21,4 | 11,7 |
| 2 | 35,3 | 42,2 | 21,3 | 11,6 |
| 4 | 35,3 | 42,3 | 21,3 | 11,6 |
| 6 | 35,4 | 42,3 | 21,2 | 11,5 |
| 8 | 35,4 | 42,3 | 21,2 | 11,5 |

Entre six et huit jeux, aucune case de la table ne bouge de plus de 0,15 point. Avec un seul jeu, certaines cases s'écartent de plus d'un point de la table à six jeux, jusqu'à 1,3 point sur la ligne du 9. Le croupier avec un 5 visible saute alors 42,9 % du temps, contre 41,8 % avec six jeux.

## Export CSV

```bash
python -m blackjack_proba --csv data/probabilites-croupier.csv
```

Le fichier [`data/probabilites-croupier.csv`](data/probabilites-croupier.csv) contient les 320 lignes de toutes les configurations (8 nombres de jeux, S17 et H17, avec et sans carte cachée, 10 cartes visibles). Les probabilités sont en pourcentage, avec 4 décimales et le point comme séparateur.

| Colonne | Contenu |
|---|---|
| `decks` | nombre de jeux, de 1 à 8 |
| `rule` | `S17` ou `H17` |
| `mode` | `no_hole_card` (sans carte cachée) ou `peek` (sachant que le croupier n'a pas de blackjack) |
| `upcard` | 2 à 10, 1 pour l'as (10 pour toute carte à 10 points) |
| `17` à `21`, `BJ`, `bust` | probabilités du total final, en % |

Pour une table HTML prête à intégrer dans une page : `python -m blackjack_proba --html data/tables-6-jeux.html --decks 6` écrit les quatre variantes (S17 et H17, avec et sans carte cachée). Un exemple est dans [`data/tables-6-jeux.html`](data/tables-6-jeux.html).

## Vérification par simulation et par comparaison

Les tests (`python -m unittest discover -s tests`) contrôlent que chaque ligne vaut exactement 1 en fractions, que le calcul coïncide avec une seconde implémentation, écrite sans mémoïsation et par listes de cartes, et que les chiffres de ce README sortent bien du code.

`python tools/simulation.py` mélange un vrai sabot de six jeux et fait jouer le croupier 200 000 fois pour chacune de huit configurations. L'écart maximal avec le calcul exact est de 0,30 point, ce qui est la dispersion attendue pour cet échantillon.

Les tables du dépôt ont aussi été comparées aux tables publiées par Wizard of Odds pour les règles européennes ([Dealer Odds in Blackjack under European Rules](https://wizardofodds.com/games/blackjack/appendix/2b/)), pour 1 à 8 jeux en S17 et H17. Sur les 1 120 valeurs, l'écart maximal est de 5·10⁻⁷, soit l'arrondi de leur affichage (`python tools/compare_wizard.py`, avec curl et un accès réseau).

## Prérequis

Python 3 récent, sans dépendance. Pillow n'est utile que pour régénérer la bannière (`tools/banner.py`).

## Pour aller plus loin

La page [Table probabilité blackjack : chances du croupier et du joueur](https://roadplaslicer.github.io/slot-rtp-data/fr/probabilites-blackjack/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer) reprend ces tables avec le côté joueur (gain moyen en restant sur un total) et un calculateur qui tourne dans le navigateur. Pour savoir quoi faire de ces probabilités à chaque décision, voir le [tableau blackjack de stratégie de base](https://roadplaslicer.github.io/slot-rtp-data/fr/tableau-blackjack/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer) en français.

## Questions fréquentes

### Quelle est la probabilité que le croupier saute au blackjack ?

Sur six jeux, en S17 et sans carte cachée, il dépasse 21 dans 28,2 % des mains toutes cartes visibles confondues. Selon sa carte visible, cela va de 35,4 % avec un 2 à 42,3 % avec un 6, puis 26,2 % avec un 7 et 11,5 % avec un as.

### Avec quelle carte visible le croupier saute-t-il le plus ?

Avec un 6 : 42,3 % en S17, 43,9 % en H17, sur six jeux.

### Quelle différence entre S17 et H17 ?

En S17, le croupier reste sur tous les 17. En H17, il tire sur un 17 souple. Cela ne change que les lignes du 2 au 6 et de l'as, et la règle H17 est la moins favorable au joueur.

### Pourquoi deux tables pour l'as et le 10 ?

Si le croupier vérifie sa carte cachée, son blackjack est écarté avant que vous jouiez et les probabilités se calculent en le supposant absent. Sans vérification, il reste une issue possible. L'option `--peek` donne la première version, l'option par défaut la seconde.

### Le nombre de jeux change-t-il beaucoup la table ?

Peu entre quatre et huit jeux, où aucune case ne bouge de plus de 0,2 point. Avec un seul jeu, certaines cases bougent de plus d'un point.

## Licence

Code et tables : [MIT](LICENSE). Les probabilités sont le résultat d'un calcul du dépôt et ne reprennent aucune donnée tierce.
