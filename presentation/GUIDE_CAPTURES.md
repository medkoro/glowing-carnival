# Guide de prise des captures d'écran

Ce guide permet de compléter la présentation Beamer avec des captures de l'interface DSpace.
Les fichiers doivent être déposés dans `presentation/screenshots/` avec les noms indiqués.
Tant qu'une capture manque, la présentation affiche un cadre « Capture à insérer » ; dès que
le fichier est présent, il est intégré automatiquement à la compilation suivante.

## 1. Démarrer l'environnement

Docker Desktop doit être lancé depuis Windows :

```powershell
powershell.exe -NoProfile -Command "Start-Process -FilePath 'C:\Program Files\Docker\Docker\Docker Desktop.exe'"
```

Attendre que Docker soit prêt, puis vérifier que les conteneurs tournent :

```bash
cd /home/einar/ds/esi-repository/docker
docker compose -p esi ps
```

Si nécessaire, démarrer la pile :

```bash
docker compose -p esi up -d
```

URL de l'interface : <http://localhost:4000>

Compte administrateur : `admin@esi.ac.ma` / `Esidspace2026!`

## 2. Réglages de capture

- Navigateur en plein écran, zoom à 100 %, barre de favoris masquée.
- Résolution conseillée : 1600 × 900 ou 1920 × 1080 (format 16:9).
- Format PNG, captures nettes, sans curseur ni information personnelle.
- Enregistrer directement dans `presentation/screenshots/`.
- Attendre la fin du chargement des pages (squelettes de chargement disparus).

## 3. Liens directs utiles

- Communauté racine :
  <http://localhost:4000/communities/ff3f3ec4-d2a0-431f-9fc4-36cf9ba52d68>
- Collection LyRICA / Articles scientifiques :
  <http://localhost:4000/collections/3680ec6d-5344-41c3-991f-6bc5b38d455f>
- Notice avec PDF :
  <http://localhost:4000/items/3133ee5e-6cf2-4908-be43-fcbec2912f68>
- Recherche « open data » :
  <http://localhost:4000/search?query=open%20data>
- Administration : <http://localhost:4000/admin>

## 4. Captures à réaliser

### `home.png` — page d'accueil
1. Ouvrir <http://localhost:4000>.
2. Attendre l'affichage de la page d'accueil.
3. Cadrer le bandeau de recherche, les communautés et les dernières notices.

### `structure.png` — arborescence de l'ESI
1. Depuis l'accueil, cliquer sur « ESI – École des Sciences de l'Information ».
2. La page de la communauté racine affiche les quatre sous-communautés :
   GDCC, GDVSRM, LyRICA et MIKS.
3. Cadrer les quatre sous-communautés avec leurs collections visibles.

### `collection.png` — collection LyRICA / Articles scientifiques
1. Naviguer : ESI → LyRICA → Articles scientifiques.
2. Attendre l'affichage de la liste des 20 notices.
3. Cadrer la liste, les facettes à gauche et le compteur de résultats.

### `item.png` — notice détaillée
1. Rechercher « Optimizing Cheating Detection in Online Exams ».
2. Ouvrir la notice correspondante (elle contient un PDF).
3. Cadrer le titre, les auteurs, le DOI, l'ORCID, l'affiliation, le statut de droits
   et le fichier PDF dans la colonne de droite.

### `search.png` — recherche facettée
1. Saisir une requête représentative, par exemple « open data » ou « MOOCs ».
2. Lancer la recherche.
3. Cadrer les résultats et les facettes (auteur, type, année, langue, collection).

### `admin.png` — administration
1. Se connecter avec le compte administrateur.
2. Ouvrir le menu utilisateur puis « Administration ».
3. Cadrer le tableau de bord ou la page « Communities & Collections ».
4. Ne pas laisser apparaître le mot de passe.

### `submission.png` — formulaire de dépôt
1. En administrateur, ouvrir une collection (par exemple GDCC / Articles scientifiques).
2. Cliquer sur « Submit a new item » (ou « Nouveau dépôt »).
3. Cadrer le formulaire de saisie des métadonnées.
4. Ne pas valider le dépôt.

### `statistics.png` — statistiques (facultatif)
1. Dans l'administration, ouvrir la page de statistiques si elle est disponible.
2. Cadrer les indicateurs ou le graphique d'usage.
3. Cette capture n'est pas utilisée dans la présentation actuelle ; elle peut enrichir
   le rapport ou une version ultérieure.

## 5. Recompiler la présentation

```bash
cd /home/einar/ds/esi-repository/presentation
pdflatex presentation.tex
pdflatex presentation.tex
```

Le PDF `presentation.pdf` intègre alors les captures présentes. En cas de capture
manquante, le cadre de remplacement reste affiché : il suffit d'ajouter le fichier
et de relancer la compilation.

Le rapport utilise également `structure.png` et `item.png`. Pour l'actualiser :

```bash
cd /home/einar/ds/esi-repository/rapport
pdflatex rapport.tex
pdflatex rapport.tex
```

## 6. Vérifications avant la soutenance

- Remplacer « Nom Prénom » sur la page de titre.
- Vérifier que les sept captures sont présentes ou assumer les cadres de remplacement.
- Relire les chiffres (70 notices, 68 DOI, 39 accès ouverts, 4 PDF).
- Préparer une démonstration courte : accueil, structure, collection, notice, recherche.
- Sauvegarder une copie du PDF final sur un support externe.
