# ESI Open Repository (DSpace 10)

Archive ouverte institutionnelle de l’**École des Sciences de l’Information (ESI, Rabat)**, réalisée dans le cadre du module *M.5.5.1 Cadre réglementaire de protection et d'accès à l'information* (Pr. Hanae Lrhoul).

## Contexte et objectifs (cahier des charges)

Mettre en place une archive ouverte institutionnelle permettant de centraliser, structurer et analyser la production scientifique de l’ESI afin de renforcer le pilotage stratégique de la recherche.

**Objectifs spécifiques :**
- Recenser et centraliser l’ensemble de la production scientifique de l’ESI.
- Structurer les métadonnées et les informations bibliographiques.
- Créer un référentiel institutionnel des chercheurs.
- Identifier les thématiques et dynamiques de recherche.
- Produire des indicateurs et tableaux de bord pour la direction.
- Renforcer la visibilité institutionnelle des activités scientifiques.

**Volets du travail :**
- **A – Technique :** installation et paramétrage de DSpace.
- **B – Structuration :** communautés, collections, schéma de métadonnées.
- **C – Collecte :** corpus des publications (recherche par enseignants-chercheurs / sources ouvertes : OpenAlex, ORCID, Google Scholar, Crossref…).
- **D – Métadonnées & contrôle qualité :** métadonnées de qualité (Dublin Core, identifiants pérennes DOI/ORCID), respect des droits d’auteur/politiques éditeurs, alimentation du dépôt.

## État du projet (ce dépôt)

| Élément | Détail |
|---|---|
| Plateforme | DSpace 10.1 (`dspace/dspace:dspace-10.1`, Angular `dspace-10.1-dist`, PostgreSQL 15, Solr) |
| Arborescence | 1 communauté racine **ESI** + 4 sous-communautés (GDCC, GDVSRM, LyRICA, MIKS) × 4 collections = **16 collections** |
| Collections | Articles scientifiques, Communications, Ouvrages et chapitres, Thèses et mémoires (par structure) |
| Notices déposées | **70** items dans DSpace (import SAF) |
| Métadonnées | Dublin Core ; **68/70 DOI** renseignés (résolus) ; **33** notices avec ORCID ; **9** profils ORCID ; mots-clés sur 70/70 ; résumé sur 63/70 |
| Typologie | 33 Articles, 31 Communications, 4 Chapitres, 2 Thèses |
| Couverture | Corpus collecté pour **LyRICA** (46) et **MIKS** (24). Les 8 collections **GDCC/GDVSRM** sont créées et prêtes, mais vides (à compléter avec les dépôts des enseignants-chercheurs GDCC/GDVSRM). |
| Accès ouvert | 39 notices en accès ouvert ; 4 PDF déposés / 4 attendus |
| Contrôle qualité | `data/rapport_qualite.md` — 0 erreur, 6 avertissements, 8 infos (collections vides) |

## Structure du dépôt

```
esi-repository/
├── docker/docker-compose.yml   # Stack DSpace 10.1 (backend, db, solr, angular)
├── config/                     # Config DSpace (ex. dspace.cfg / métadonnées)
├── scripts/
│   ├── dspace_api.py           # Client REST DSpace 10 (JWT + CSRF)
│   ├── create_structure.py     # Création communautés/collections
│   ├── build_corpus.py         # Construction du corpus (OpenAlex/Crossref/ORCID)
│   ├── import_saf.py           # Import SAF (Simple Archive Format)
│   └── quality_control.py      # Contrôles qualité (doublons, DOI, champs)
├── data/
│   ├── structure.json          # Arborescence créée (UUID/handles)
│   ├── corpus.json             # Corpus normalisé (70 notices)
│   ├── corpus_source.csv       # Recensement source
│   ├── recensement_publications.csv
│   ├── orcid_authors.json      # Référentiel auteurs (ORCID)
│   ├── orcid_works.json
│   ├── import_manifest.csv
│   ├── controle_qualite.csv    # Anomalies ligne à ligne
│   ├── rapport_qualite.md      # Rapport qualité synthèse
│   └── generation_summary.json
├── import/                     # Lots SAF + mapfiles + logs d’import
├── rapport/                    # Rapport du projet
└── presentation/               # Support de présentation
```

## Arborescence DSpace (communautés / collections)

- **ESI – École des Sciences de l’Information** (racine, `123456789/1`)
  - **GDCC** (`…/2`) : Articles (`…/3`), Communications (`…/4`), Ouvrages et chapitres (`…/5`), Thèses et mémoires (`…/6`)
  - **GDVSRM** (`…/7`) : Articles (`…/8`), Communications (`…/9`), Ouvrages et chapitres (`…/10`), Thèses et mémoires (`…/11`)
  - **LyRICA** – Informatique, Sciences de données et IA (`…/12`) : Articles (`…/13`), Communications (`…/14`), Ouvrages et chapitres (`…/15`), Thèses et mémoires (`…/16`)
  - **MIKS** – Médiation, Information, Knowledge, Society (`…/17`) : Articles (`…/18`), Communications (`…/19`), Ouvrages et chapitres (`…/20`), Thèses et mémoires (`…/21`)

## Lancer le dépôt (local)

Prérequis : Docker + Docker Compose.

```bash
cd docker
docker compose up -d
```

Services :
- UI (Angular) : http://localhost:4000/
- API REST : http://localhost:8081/server/api
- Solr/PostgreSQL : internes au réseau Docker.

> Note : `docker-compose.yml` expose l’UI sur `localhost:4000` et l’API sur `localhost:8081` (valeurs `dspace__P__ui__P__url` / `dspace__P__server__P__url`). Pour un accès depuis une autre machine du réseau, adapter ces URLs à l’IP/nom d’hôte de la machine.

## Reproduire la création / l’alimentation

```bash
pip install requests
export DSPACE_URL=http://localhost:8081/server/api
export DSPACE_ADMIN_EMAIL=admin@esi.ac.ma
export DSPACE_ADMIN_PASSWORD=Esidspace2026!

python3 scripts/create_structure.py   # communautés & collections
python3 scripts/import_saf.py         # import des notices (SAF)
python3 scripts/quality_control.py    # contrôle qualité
```

## Métadonnées & qualité

- Schéma **Dublin Core** (titre, auteur, date, type, langue, sujet/mots-clés, description, identifiants, droits).
- Identifiants pérennes : **DOI** (dc.identifier / citation), **ORCID** pour les auteurs (référentiel `data/orcid_authors.json`).
- Contrôles : doublons DOI/titres, format & résolution des DOI, champs obligatoires, forme des noms d’auteur, cohérence droits/accès/PDF, présence des fichiers.
- Voir le détail : `data/rapport_qualite.md` et `data/controle_qualite.csv`.

## Limites connues / pistes

- Compléter les 8 collections GDCC/GDVSRM avec les dépôts des enseignants-chercheurs concernés.
- Renseigner systématiquement ORCID/licences, ajouter les PDF OA autorisés par la politique éditeur.
- Relecture des métadonnées avant validation (workflow) et contrôle qualité périodique.

## Auteurs / cadre

Travail de session — création de l'open repository de l'ESI (livrables : présentation + rapport, 10 pages max).
