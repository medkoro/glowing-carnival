# Rapport de contrôle qualité — Archive ouverte de l'ESI

Date du contrôle : 2026-12-06  
Périmètre : corpus de 70 notices, dépôt DSpace 10.1 (8 lots SAF importés).

## 1. Synthèse

| Indicateur | Valeur |
|---|---|
| Notices du corpus | 70 |
| Notices dans DSpace | 70 |
| DOI renseignés | 68 |
| DOI résolus (doi.org) | 68 |
| DOI non résolus | 0 |
| DOI non vérifiables (erreur réseau) | 0 |
| Notices en accès ouvert | 39 |
| PDF déposés | 4 / 4 attendus |
| Notices avec ORCID | 33 |
| Mots-clés moyens par notice | 5.8 |
| Collections alimentées | 8 / 16 |
| Anomalies (erreur / avertissement / info) | 0 / 6 / 8 |

## 2. Répartition par collection

| Structure | Collection | Handle | Notices |
|---|---|---|---|
| Département Génie des données, des contenus et des connaissances (GDCC) | Articles scientifiques | 123456789/3 | 0 |
| Département Génie des données, des contenus et des connaissances (GDCC) | Communications | 123456789/4 | 0 |
| Département Génie des données, des contenus et des connaissances (GDCC) | Ouvrages et chapitres | 123456789/5 | 0 |
| Département Génie des données, des contenus et des connaissances (GDCC) | Thèses et mémoires | 123456789/6 | 0 |
| Département Génie documentaire, veille stratégique et records management (GDVSRM) | Articles scientifiques | 123456789/8 | 0 |
| Département Génie documentaire, veille stratégique et records management (GDVSRM) | Communications | 123456789/9 | 0 |
| Département Génie documentaire, veille stratégique et records management (GDVSRM) | Ouvrages et chapitres | 123456789/10 | 0 |
| Département Génie documentaire, veille stratégique et records management (GDVSRM) | Thèses et mémoires | 123456789/11 | 0 |
| Laboratoire LyRICA – Informatique, Sciences de données et Intelligence Artificielle | Articles scientifiques | 123456789/13 | 20 |
| Laboratoire LyRICA – Informatique, Sciences de données et Intelligence Artificielle | Communications | 123456789/14 | 22 |
| Laboratoire LyRICA – Informatique, Sciences de données et Intelligence Artificielle | Ouvrages et chapitres | 123456789/15 | 3 |
| Laboratoire LyRICA – Informatique, Sciences de données et Intelligence Artificielle | Thèses et mémoires | 123456789/16 | 1 |
| Laboratoire MIKS – Médiation, Information, Knowledge, Society | Articles scientifiques | 123456789/18 | 13 |
| Laboratoire MIKS – Médiation, Information, Knowledge, Society | Communications | 123456789/19 | 9 |
| Laboratoire MIKS – Médiation, Information, Knowledge, Society | Ouvrages et chapitres | 123456789/20 | 1 |
| Laboratoire MIKS – Médiation, Information, Knowledge, Society | Thèses et mémoires | 123456789/21 | 1 |
| **Total** | | | **70** |

## 3. Contrôles effectués

- Doublons de DOI et de titres normalisés (corpus et dépôt).
- Format des DOI et résolution auprès de doi.org.
- Présence des champs obligatoires : titre, auteur, année, type, langue, mots-clés, statut de droits, structure (l'équipe est contrôlée à titre indicatif).
- Format des noms d'auteurs (forme « Famille, Prénom »).
- Richesse des mots-clés (seuil de 3).
- Cohérence entre statut de droits, accès ouvert et présence d'un PDF.
- Présence des fichiers PDF attendus dans les bundles ORIGINAL.
- Unicité et complétude des métadonnées dans DSpace.

## 4. Anomalies par champ

| Champ | Nombre |
|---|---|
| collection | 8 |
| equipe | 6 |

## 5. Points d'attention

- 8 collections sont vides : Département Génie des données, des contenus et des connaissances (GDCC) / Articles scientifiques, Département Génie des données, des contenus et des connaissances (GDCC) / Communications, Département Génie des données, des contenus et des connaissances (GDCC) / Ouvrages et chapitres, Département Génie des données, des contenus et des connaissances (GDCC) / Thèses et mémoires, Département Génie documentaire, veille stratégique et records management (GDVSRM) / Articles scientifiques, Département Génie documentaire, veille stratégique et records management (GDVSRM) / Communications, Département Génie documentaire, veille stratégique et records management (GDVSRM) / Ouvrages et chapitres, Département Génie documentaire, veille stratégique et records management (GDVSRM) / Thèses et mémoires.
  Ces collections sont prêtes à recevoir les dépôts des départements GDCC et GDVSRM ; le corpus collecté porte uniquement sur les laboratoires LyRICA et MIKS.
- Aucune anomalie bloquante de niveau « erreur » n'a été détectée.

## 6. Fichiers produits

- `data/controle_qualite.csv` : détail ligne à ligne des anomalies.
- `data/rapport_qualite.md` : le présent rapport de synthèse.

## 7. Recommandations

- Compléter les 8 collections départementales avec les dépôts des enseignants-chercheurs du GDCC et du GDVSRM.
- Mettre en place une relecture des métadonnées avant validation dans le workflow DSpace.
- Renseigner systématiquement les ORCID et les licences dans les notices.
- Ajouter les PDF des publications en accès ouvert lorsque la politique éditeur le permet.
- Planifier un contrôle qualité trimestriel (doublons, DOI, droits, intégrité des fichiers).
