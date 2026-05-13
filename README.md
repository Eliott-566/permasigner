# Block Blast pour calculatrice NumWorks

Ce dépôt contient un jeu **Block Blast** complet et jouable en MicroPython pour la calculatrice NumWorks.

Le fichier principal est [`block_blast_numworks.py`](block_blast_numworks.py). Il utilise uniquement les modules NumWorks standards `kandinsky`, `ion`, `time` et `random`.

## Installation sur NumWorks

1. Ouvre l'application **Python** de ta calculatrice NumWorks.
2. Crée un nouveau script nommé `block_blast`.
3. Copie le contenu de `block_blast_numworks.py` dans ce script.
4. Lance le script avec **OK** ou **EXE**.

Tu peux aussi transférer le fichier depuis l'éditeur Python NumWorks en ligne, puis l'envoyer vers ta calculatrice.

## Commandes

| Touche | Action |
| --- | --- |
| Flèches | Déplacer la pièce sélectionnée sur la grille |
| OK | Poser la pièce |
| EXE | Choisir la pièce à poser en premier, deuxième ou troisième |
| Backspace | Choisir aussi une autre pièce disponible |
| OK ou EXE après défaite | Recommencer une partie |

## Règles du jeu

- La grille fait 8 × 8 cases.
- Trois blocs sont proposés à droite de l'écran.
- Appuie sur **EXE** avant de poser pour choisir quel bloc utiliser en premier, en deuxième ou en troisième.
- Place les blocs pour remplir des lignes ou des colonnes.
- Une ligne ou une colonne pleine disparaît et rapporte des points bonus.
- Quand les trois blocs ont été posés, trois nouveaux blocs apparaissent.
- La partie se termine lorsqu'aucun bloc restant ne peut être placé, puis un écran de défaite affiche ton score et le meilleur score.

## Développement

Le script est volontairement autonome pour rester facile à copier sur NumWorks. Les déplacements ne redessinent que les cases concernées afin de limiter le scintillement sur la calculatrice. Un contrôle syntaxique CPython peut être lancé avec :

```bash
python3 -m py_compile block_blast_numworks.py
```
