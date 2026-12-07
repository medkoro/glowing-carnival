#!/usr/bin/env python3
"""Controle qualite du corpus et des notices importees dans DSpace."""
import collections
import concurrent.futures
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
from dspace_api import DSpaceClient  # noqa: E402

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
TITLE_CLEAN_RE = re.compile(r"[^a-z0-9]+")
USER_AGENT = "ESI-OpenRepository-QC/1.0 (mailto:admin@esi.ac.ma)"


def clean_title(value):
    return TITLE_CLEAN_RE.sub(" ", (value or "").lower()).strip()


def doi_check(doi):
    url = "https://doi.org/api/handles/" + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            if data.get("responseCode") == 1:
                return True, ""
            return False, "DOI non resolu par doi.org"
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False, "DOI non resolu par doi.org"
            if exc.code in (429, 503) and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            return None, f"doi.org HTTP {exc.code}"
        except Exception as exc:  # noqa: BLE001
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            return None, f"Erreur doi.org : {exc}"
    return None, "DOI non verifiable"


def repo_items(client):
    r = client.get("/discover/search/objects", query="*", dsoType="ITEM", size=100)
    objs = r["_embedded"]["searchResult"]["_embedded"]["objects"]
    items = []
    for obj in objs:
        ind = obj["_embedded"]["indexableObject"]
        meta = ind.get("metadata", {})
        items.append({
            "uuid": ind["uuid"],
            "handle": ind.get("handle", ""),
            "title": (meta.get("dc.title") or [{}])[0].get("value", ""),
            "authors": [x["value"] for x in meta.get("dc.contributor.author", [])],
            "doi": ((meta.get("dc.identifier.doi") or [{}])[0].get("value", "")).lower(),
            "year": ((meta.get("dc.date.issued") or [{}])[0].get("value", "")),
            "type": ((meta.get("dc.type") or [{}])[0].get("value", "")),
            "language": ((meta.get("dc.language.iso") or [{}])[0].get("value", "")),
            "rights": ((meta.get("dc.rights") or [{}])[0].get("value", "")),
            "keywords": [x["value"] for x in meta.get("dc.subject", [])],
            "orcid": [x["value"] for x in meta.get("dc.identifier.orcid", [])],
            "affiliation": [x["value"] for x in meta.get("dc.description.affiliation", [])],
        })
    return items


def bitstream_names(client, item_uuid):
    bundles = client.get(f"/core/items/{item_uuid}/bundles", size=20)
    names = []
    for bundle in bundles.get("_embedded", {}).get("bundles", []):
        streams = client.get(f"/core/bundles/{bundle['uuid']}/bitstreams", size=20)
        for stream in streams.get("_embedded", {}).get("bitstreams", []):
            names.append(stream["name"])
    return names


def main():
    corpus = json.load(open(os.path.join(BASE, "data", "corpus.json"), encoding="utf-8"))
    recensement = list(csv.DictReader(open(os.path.join(BASE, "data", "recensement_publications.csv"), encoding="utf-8-sig")))
    structure = json.load(open(os.path.join(BASE, "data", "structure.json"), encoding="utf-8"))
    issues = []

    def add(ident, champ, gravite, message, valeur=""):
        issues.append({
            "identifiant": ident,
            "champ": champ,
            "gravite": gravite,
            "message": message,
            "valeur": str(valeur)[:200],
        })

    # Doublons
    doi_map = collections.defaultdict(list)
    title_map = collections.defaultdict(list)
    for rec in corpus:
        if rec.get("doi"):
            doi_map[rec["doi"].lower()].append(rec["id"])
        title_map[clean_title(rec.get("title"))].append(rec["id"])
    for doi, ids in doi_map.items():
        if len(ids) > 1:
            add(", ".join(ids), "doi", "erreur", f"DOI en doublon : {doi}", doi)
    for title, ids in title_map.items():
        if len(ids) > 1:
            add(", ".join(ids), "titre", "avertissement", "Titre normalise en doublon", title[:120])

    # Champs obligatoires et coherence
    required = {
        "titre": lambda r: r.get("title"),
        "auteur": lambda r: r.get("authors"),
        "annee": lambda r: r.get("year"),
        "type": lambda r: r.get("doc_type"),
        "langue": lambda r: r.get("language"),
        "mots_cles": lambda r: r.get("keywords"),
        "statut_droits": lambda r: r.get("rights"),
        "structure": lambda r: r.get("structure"),
    }
    for rec in corpus:
        for label, getter in required.items():
            if not getter(rec):
                add(rec["id"], label, "erreur", f"Champ obligatoire vide : {label}")
        if not rec.get("team"):
            add(rec["id"], "equipe", "avertissement", "Equipe de recherche non renseignee")
        if not rec.get("doi") and rec.get("doc_type") != "Thèse":
            add(rec["id"], "doi", "avertissement", "DOI absent pour une publication non thésarde")
        if rec.get("doi"):
            if not DOI_RE.match(rec["doi"]):
                add(rec["id"], "doi", "erreur", "Format DOI invalide", rec["doi"])
        if len(rec.get("keywords") or []) < 3:
            add(rec["id"], "mots_cles", "avertissement",
                f"Moins de 3 mots-cles ({len(rec.get('keywords') or [])})")
        if rec.get("pdf") and not rec.get("is_oa"):
            add(rec["id"], "pdf", "erreur", "PDF attache alors que la notice n'est pas en acces ouvert")
        if rec.get("pdf") and not rec.get("rights", "").startswith("Accès ouvert"):
            add(rec["id"], "pdf", "erreur", "PDF attache avec un statut de droits non ouvert")

    # Format des noms d'auteurs
    for rec in corpus:
        for author in rec.get("authors") or []:
            if "," not in author:
                add(rec["id"], "auteur", "avertissement",
                    "Nom d'auteur sans forme 'Famille, Prenom'", author)
            elif author.count(",") > 1:
                add(rec["id"], "auteur", "avertissement", "Nom d'auteur ambigu", author)

    # Verification de la resolution des DOI
    dois = [r["doi"] for r in corpus if r.get("doi") and DOI_RE.match(r["doi"])]
    doi_checks = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for doi, result in zip(dois, pool.map(doi_check, dois)):
            doi_checks[doi] = result
    for doi, (ok, message) in doi_checks.items():
        rec = next(r for r in corpus if r.get("doi") == doi)
        if ok is False:
            add(rec["id"], "doi", "erreur", message, doi)
        elif ok is None:
            add(rec["id"], "doi", "avertissement", message, doi)

    # Verification du depot DSpace
    client = DSpaceClient()
    items = repo_items(client)
    repo_dois = collections.defaultdict(list)
    repo_titles = collections.defaultdict(list)
    for item in items:
        if item["doi"]:
            repo_dois[item["doi"]].append(item)
        repo_titles[clean_title(item["title"])].append(item)
        for label, value in [("titre", item["title"]), ("auteur", item["authors"]),
                             ("annee", item["year"]), ("type", item["type"]),
                             ("langue", item["language"]),
                             ("mots_cles", item["keywords"]),
                             ("statut_droits", item["rights"])]:
            if not value:
                add(item["handle"], label, "erreur", f"Metadonnee absente dans DSpace : {label}")
        if not item["handle"]:
            add(item["uuid"], "handle", "erreur", "Notice sans handle")
        if item["doi"] and item["doi"] not in doi_map:
            add(item["handle"], "doi", "avertissement", "DOI present dans DSpace mais absent du corpus", item["doi"])
    for doi, group in repo_dois.items():
        if len(group) > 1:
            add(", ".join(i["handle"] for i in group), "doi", "erreur",
                f"DOI en doublon dans DSpace : {doi}", doi)
    for title, group in repo_titles.items():
        if len(group) > 1:
            add(", ".join(i["handle"] for i in group), "titre", "erreur",
                "Titre en doublon dans DSpace", title[:120])

    corpus_by_doi = {r["doi"].lower(): r for r in corpus if r.get("doi")}
    pdf_expected = 0
    pdf_found = 0
    for item in items:
        rec = corpus_by_doi.get(item["doi"])
        if not rec:
            continue
        if rec.get("pdf"):
            pdf_expected += 1
            names = bitstream_names(client, item["uuid"])
            if any(n.lower().endswith(".pdf") for n in names):
                pdf_found += 1
            else:
                add(item["handle"], "fichier", "erreur", "PDF attendu mais absent du depot", rec["id"])
    if len(items) != len(corpus):
        add("depot", "nombre", "erreur",
            f"{len(items)} notices dans DSpace pour {len(corpus)} notices dans le corpus")

    # Lots et collections
    collection_counts = []
    total_repo = 0
    for key, s in structure["structures"].items():
        for cname, coll in s["collections"].items():
            r = client.get("/discover/search/objects", scope=coll["uuid"], dsoType="ITEM", size=1)
            count = r["_embedded"]["searchResult"]["page"]["totalElements"]
            total_repo += count
            collection_counts.append({
                "structure": s["name"], "collection": cname, "handle": coll["handle"],
                "items": count,
            })
            if count == 0:
                add(coll["handle"], "collection", "info", f"Collection vide : {s['name']} / {cname}")

    # Rapport
    out_csv = os.path.join(BASE, "data", "controle_qualite.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["identifiant", "champ", "gravite", "message", "valeur"])
        writer.writeheader()
        writer.writerows(issues)

    by_severity = collections.Counter(i["gravite"] for i in issues)
    by_field = collections.Counter(i["champ"] for i in issues)
    doi_valid = sum(1 for ok, _ in doi_checks.values() if ok is True)
    doi_missing = sum(1 for ok, _ in doi_checks.values() if ok is False)
    doi_error = sum(1 for ok, _ in doi_checks.values() if ok is None)
    avg_kw = sum(len(r.get("keywords") or []) for r in corpus) / max(len(corpus), 1)
    orcid_items = sum(1 for r in corpus if r.get("orcid_ids"))
    oa = sum(1 for r in corpus if r.get("is_oa"))
    pdf_attached = sum(1 for r in corpus if r.get("pdf"))
    empty_collections = [c for c in collection_counts if c["items"] == 0]
    populated = [c for c in collection_counts if c["items"] > 0]

    lines = []
    lines.append("# Rapport de contrôle qualité — Archive ouverte de l'ESI")
    lines.append("")
    lines.append(f"Date du contrôle : {date.today().isoformat()}  ")
    lines.append("Périmètre : corpus de 70 notices, dépôt DSpace 10.1 (8 lots SAF importés).")
    lines.append("")
    lines.append("## 1. Synthèse")
    lines.append("")
    lines.append("| Indicateur | Valeur |")
    lines.append("|---|---|")
    lines.append(f"| Notices du corpus | {len(corpus)} |")
    lines.append(f"| Notices dans DSpace | {len(items)} |")
    lines.append(f"| DOI renseignés | {sum(1 for r in corpus if r.get('doi'))} |")
    lines.append(f"| DOI résolus (doi.org) | {doi_valid} |")
    lines.append(f"| DOI non résolus | {doi_missing} |")
    lines.append(f"| DOI non vérifiables (erreur réseau) | {doi_error} |")
    lines.append(f"| Notices en accès ouvert | {oa} |")
    lines.append(f"| PDF déposés | {pdf_found} / {pdf_expected} attendus |")
    lines.append(f"| Notices avec ORCID | {orcid_items} |")
    lines.append(f"| Mots-clés moyens par notice | {avg_kw:.1f} |")
    lines.append(f"| Collections alimentées | {len(populated)} / {len(collection_counts)} |")
    lines.append(f"| Anomalies (erreur / avertissement / info) | {by_severity.get('erreur',0)} / {by_severity.get('avertissement',0)} / {by_severity.get('info',0)} |")
    lines.append("")
    lines.append("## 2. Répartition par collection")
    lines.append("")
    lines.append("| Structure | Collection | Handle | Notices |")
    lines.append("|---|---|---|---|")
    for c in collection_counts:
        lines.append(f"| {c['structure']} | {c['collection']} | {c['handle']} | {c['items']} |")
    lines.append(f"| **Total** | | | **{total_repo}** |")
    lines.append("")
    lines.append("## 3. Contrôles effectués")
    lines.append("")
    lines.append("- Doublons de DOI et de titres normalisés (corpus et dépôt).")
    lines.append("- Format des DOI et résolution auprès de doi.org.")
    lines.append("- Présence des champs obligatoires : titre, auteur, année, type, langue, mots-clés, statut de droits, structure (l'équipe est contrôlée à titre indicatif).")
    lines.append("- Format des noms d'auteurs (forme « Famille, Prénom »).")
    lines.append("- Richesse des mots-clés (seuil de 3).")
    lines.append("- Cohérence entre statut de droits, accès ouvert et présence d'un PDF.")
    lines.append("- Présence des fichiers PDF attendus dans les bundles ORIGINAL.")
    lines.append("- Unicité et complétude des métadonnées dans DSpace.")
    lines.append("")
    lines.append("## 4. Anomalies par champ")
    lines.append("")
    lines.append("| Champ | Nombre |")
    lines.append("|---|---|")
    for field, count in by_field.most_common():
        lines.append(f"| {field} | {count} |")
    lines.append("")
    lines.append("## 5. Points d'attention")
    lines.append("")
    if doi_missing:
        lines.append(f"- {doi_missing} DOI ne se résolvent pas auprès de doi.org ; ils nécessitent une vérification manuelle.")
    missing_kw = sum(1 for i in issues if i["champ"] == "mots_cles" and i["gravite"] == "avertissement")
    if missing_kw:
        lines.append(f"- {missing_kw} notices ont moins de 3 mots-clés ; un enrichissement manuel est recommandé.")
    if empty_collections:
        lines.append(f"- {len(empty_collections)} collections sont vides : " + ", ".join(f"{c['structure']} / {c['collection']}" for c in empty_collections) + ".")
        lines.append("  Ces collections sont prêtes à recevoir les dépôts des départements GDCC et GDVSRM ; le corpus collecté porte uniquement sur les laboratoires LyRICA et MIKS.")
    if by_severity.get("erreur"):
        lines.append(f"- {by_severity['erreur']} anomalies de niveau « erreur » sont détaillées dans `data/controle_qualite.csv`.")
    else:
        lines.append("- Aucune anomalie bloquante de niveau « erreur » n'a été détectée.")
    lines.append("")
    lines.append("## 6. Fichiers produits")
    lines.append("")
    lines.append("- `data/controle_qualite.csv` : détail ligne à ligne des anomalies.")
    lines.append("- `data/rapport_qualite.md` : le présent rapport de synthèse.")
    lines.append("")
    lines.append("## 7. Recommandations")
    lines.append("")
    lines.append("- Compléter les 8 collections départementales avec les dépôts des enseignants-chercheurs du GDCC et du GDVSRM.")
    lines.append("- Mettre en place une relecture des métadonnées avant validation dans le workflow DSpace.")
    lines.append("- Renseigner systématiquement les ORCID et les licences dans les notices.")
    lines.append("- Ajouter les PDF des publications en accès ouvert lorsque la politique éditeur le permet.")
    lines.append("- Planifier un contrôle qualité trimestriel (doublons, DOI, droits, intégrité des fichiers).")

    out_md = os.path.join(BASE, "data", "rapport_qualite.md")
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"Rapport ecrit : {out_md}")
    print(f"Detail ecrit : {out_csv}")
    print(f"Anomalies : {dict(by_severity)}")
    print(f"DOI resolus : {doi_valid}, non resolus : {doi_missing}, erreurs : {doi_error}")
    print(f"PDF : {pdf_found}/{pdf_expected}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
