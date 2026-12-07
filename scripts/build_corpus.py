#!/usr/bin/env python3
"""Construit le corpus de publications ESI, le tableau de recensement et les lots SAF.

Sources : OpenAlex (metadonnees, OA, mots-cles), Crossref (notice bibliographique,
auteurs, licences), ORCID (identifiants auteurs).
"""
import csv
import html
import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
IMPORT = os.path.join(BASE, "import")
SAF = os.path.join(IMPORT, "saf")
UA = {"User-Agent": "ESI-OpenRepository/1.0 (travail de session; mailto:admin@esi.ac.ma)"}

COLLECTION_NAMES = {
    "Article": "Articles scientifiques",
    "Communication": "Communications",
    "Chapitre": "Ouvrages et chapitres",
    "Ouvrage": "Ouvrages et chapitres",
    "Thèse": "Thèses et mémoires",
}

DC_TYPES = {
    "Article": "Article scientifique",
    "Communication": "Communication",
    "Chapitre": "Chapitre d’ouvrage",
    "Ouvrage": "Ouvrage",
    "Thèse": "Thèse de doctorat",
}

STRUCTURE_LABELS = {
    "LyRICA": "Laboratoire LyRICA – Informatique, Sciences de données et Intelligence Artificielle",
    "MIKS": "Laboratoire MIKS – Médiation, Information, Knowledge, Society",
    "GDCC": "Département Génie des données, des contenus et des connaissances (GDCC)",
    "GDVSRM": "Département Génie documentaire, veille stratégique et records management (GDVSRM)",
}

TEAM_LABELS = {
    "ITQAN": "Équipe ITQAN",
    "MERIDIAN": "Équipe MERIDIAN",
    "MMLO": "Équipe MMLO",
    "TICAR": "Équipe TICAR",
    "IRIS": "Équipe IRIS",
    "CIAS": "Équipe CIAS",
    "AMEPIC": "Équipe AMEPIC",
    "ITS": "Équipe ITS",
}

EXTRA_ITEMS = [
    {
        "id": "ESI-2026-JIS-001",
        "doi": "10.34874/imist.prsm/jis-v25i2.66324",
        "title": "Public Archives Held by Public Records Creators in Morocco",
        "authors": ["Bouihi, Houda", "El Mostafa, Fayad", "Zerouali, Hayat"],
        "year": 2026,
        "doc_type": "Article",
        "structure": "MIKS",
        "team": "AMEPIC",
        "source": "OpenAlex (Journal of Information Sciences)",
        "abstract": "Public archives held by public records creators have long been perceived as a mere administrative management tool. Yet they constitute a documentary resource with a broader social purpose. In Morocco, this diversification of uses is beginning to emerge, driven by Law No. 31-13 on the right of access to information (2018). Based on an exploratory online questionnaire administered from July 2024 to March 2025 (40 usable responses), this article analyses the uses and governance of public archives in Morocco.",
        "keywords": ["public archives", "right of access to information", "archival governance", "archival management", "Morocco"],
        "language": "fr",
        "venue": "Journal of Information Sciences",
        "rights": "Accès ouvert – Diamond OA (PDF autorisé)",
        "license_url": "",
        "orcid": [],
        "pdf_urls": ["https://revues.imist.ma/index.php/JIS/article/download/66324/34819"],
        "pdf": "",
        "cited_by": "",
        "affiliations": "Laboratoire MIKS — Équipe AMEPIC",
        "citation": "Bouihi, Houda; El Mostafa, Fayad; Zerouali, Hayat (2026). Public Archives Held by Public Records Creators in Morocco. Journal of Information Sciences. https://doi.org/10.34874/imist.prsm/jis-v25i2.66324",
    },
    {
        "id": "ESI-TH-2021-001",
        "doi": "",
        "title": "Données et industries des contenus : modélisation et prototypage d’un système de recommandation pour le catalogue d’un service d’information documentaire",
        "authors": ["Sennouni, Amine"],
        "year": 2021,
        "doc_type": "Thèse",
        "structure": "MIKS",
        "team": "IRIS",
        "source": "Site ESI / RTHsic (CPdirsic)",
        "abstract": "Thèse de doctorat en sciences de l’information soutenue le 1er juillet 2021, "
                    "préparée à l’École des Sciences de l’Information (Rabat) en codirection internationale.",
        "keywords": ["système de recommandation", "industries des contenus", "catalogue documentaire", "sciences de l’information"],
        "language": "fr",
        "venue": "École des Sciences de l’Information, Rabat",
        "rights": "Accès restreint – métadonnées seules",
        "license_url": "",
        "orcid": [],
        "pdf": "",
        "cited_by": "",
        "affiliations": "Laboratoire MIKS — Équipe IRIS",
    },
    {
        "id": "ESI-TH-2026-002",
        "doi": "",
        "title": "Enhancing ANLP through the BAHI Framework: Specification and realisation through the Mukhtassar System",
        "authors": ["Bourahouat, Ghizlane"],
        "year": 2026,
        "doc_type": "Thèse",
        "structure": "LyRICA",
        "team": "ITQAN",
        "source": "Site ESI (soutenance du 14 février 2026)",
        "abstract": "Thèse de doctorat en traitement automatique du langage naturel arabe, "
                    "soutenue le 14 février 2026 à l’École des Sciences de l’Information (Rabat).",
        "keywords": ["TALN arabe", "framework BAHI", "système Mukhtassar", "apprentissage automatique"],
        "language": "en",
        "venue": "École des Sciences de l’Information, Rabat",
        "rights": "Accès restreint – métadonnées seules",
        "license_url": "",
        "orcid": [],
        "pdf": "",
        "cited_by": "",
        "affiliations": "Laboratoire LyRICA — Équipe ITQAN",
    },
]


def norm_text(value):
    if not value:
        return ""
    value = re.sub(r"<[^>]+>", " ", str(value))
    value = html.unescape(value)
    value = value.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", value).strip()


def clean_doi(value):
    value = (value or "").strip().lower()
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", value)
    return value.rstrip(" .")


def normalize_name(value):
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z ]", " ", value.lower()).strip()


def crossref_get(doi, retries=3):
    url = "https://api.crossref.org/works/" + requests.utils.quote(doi, safe="/:;().<>_-")
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=UA, timeout=45,
                             params={"mailto": "admin@esi.ac.ma"})
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.json()["message"]
        except Exception:
            if attempt == retries - 1:
                return None
            time.sleep(1.5 * (attempt + 1))
    return None


def openalex_batch(dois):
    records = {}
    for i in range(0, len(dois), 25):
        chunk = dois[i:i + 25]
        filt = "doi:" + "|".join(chunk)
        params = {
            "filter": filt,
            "per-page": 50,
            "select": ("doi,title,display_name,publication_year,type,language,cited_by_count,"
                       "open_access,best_oa_location,primary_location,keywords,topics,"
                       "abstract_inverted_index,authorships,biblio"),
        }
        for attempt in range(3):
            try:
                r = requests.get("https://api.openalex.org/works", params=params,
                                 headers=UA, timeout=90)
                if r.ok:
                    for w in r.json().get("results", []):
                        records[clean_doi(w.get("doi"))] = w
                    break
            except Exception:
                pass
            time.sleep(2 * (attempt + 1))
        time.sleep(0.4)
    return records


def abstract_from_inverted(index):
    if not index:
        return ""
    positions = []
    for word, places in index.items():
        for p in places:
            positions.append((p, word))
    positions.sort()
    text = " ".join(w for _, w in positions)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 1800:
        cut = text[:1800]
        cut = cut.rsplit(". ", 1)[0] if ". " in cut else cut
        text = cut.rstrip(".") + "…"
    return text


def clean_title(crm):
    if not crm:
        return ""
    title = norm_text((crm.get("title") or [""])[0])
    subtitle = norm_text((crm.get("subtitle") or [""])[0]) if crm.get("subtitle") else ""
    if subtitle and subtitle.lower() not in title.lower():
        title = f"{title} : {subtitle}"
    return title


def crossref_authors(crm, oa):
    authors = []
    for a in (crm or {}).get("author", []) or []:
        family = norm_text(a.get("family"))
        given = norm_text(a.get("given"))
        name = norm_text(a.get("name"))
        if family and given:
            authors.append(f"{family}, {given}")
        elif family:
            authors.append(family)
        elif given:
            authors.append(given)
        elif name:
            authors.append(name)
    if not authors and oa:
        authors = [norm_text(a["author"]["display_name"]) for a in oa.get("authorships", [])
                   if a.get("author", {}).get("display_name")]
    deduped = []
    for name in authors:
        if name and name not in deduped:
            deduped.append(name)
    return deduped


def license_info(oa, crm):
    """Retourne (url_licence, libelle_licence)."""
    urls = []
    for loc_key in ("best_oa_location", "primary_location"):
        loc = (oa or {}).get(loc_key) or {}
        if loc.get("license"):
            lv = str(loc["license"]).lower()
            urls.append(lv)
    for lic in (crm or {}).get("license", []) or []:
        if lic.get("URL"):
            urls.append(lic["URL"])
    text = " ".join(urls).lower()
    if "by-nc-nd" in text:
        return (first_url(urls), "CC BY-NC-ND")
    if "by-nc-sa" in text:
        return (first_url(urls), "CC BY-NC-SA")
    if "by-nc" in text:
        return (first_url(urls), "CC BY-NC")
    if "by-nd" in text:
        return (first_url(urls), "CC BY-ND")
    if "by-sa" in text:
        return (first_url(urls), "CC BY-SA")
    if re.search(r"\bby\b|cc-by", text):
        return (first_url(urls), "CC BY")
    if "cc0" in text or "publicdomain" in text:
        return (first_url(urls), "CC0")
    return ("", "")


def first_url(urls):
    for u in urls:
        if str(u).startswith("http"):
            return u
        if "cc-" in str(u):
            mapping = {
                "cc-by-nc-nd": "https://creativecommons.org/licenses/by-nc-nd/4.0/",
                "cc-by-nc-sa": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
                "cc-by-nc": "https://creativecommons.org/licenses/by-nc/4.0/",
                "cc-by-nd": "https://creativecommons.org/licenses/by-nd/4.0/",
                "cc-by-sa": "https://creativecommons.org/licenses/by-sa/4.0/",
                "cc-by": "https://creativecommons.org/licenses/by/4.0/",
                "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
            }
            if str(u).lower() in mapping:
                return mapping[str(u).lower()]
    return ""


def rights_status(oa, crm):
    url, label = license_info(oa, crm)
    oa_status = ((oa or {}).get("open_access") or {}).get("oa_status", "closed")
    is_oa = ((oa or {}).get("open_access") or {}).get("is_oa")
    if label:
        commercial = "NC" in label
        suffix = " (PDF autorisé, usage non commercial)" if commercial else " (PDF autorisé)"
        return f"Accès ouvert – {label}{suffix}", url
    if is_oa or oa_status in ("gold", "hybrid", "diamond", "bronze", "green"):
        return "Accès ouvert – texte intégral disponible", url
    return "Accès restreint – métadonnées seules (politique éditeur)", url


def venue(crm, oa):
    if crm and crm.get("container-title"):
        return norm_text(crm["container-title"][0])
    loc = (oa or {}).get("primary_location") or {}
    return norm_text((loc.get("source") or {}).get("display_name"))


def citation_text(authors, year, title, src, crm, doi):
    parts = []
    if authors:
        parts.append("; ".join(authors))
    parts.append(f"({year})." if year else ".")
    parts.append(title + ".")
    if src:
        parts.append(src + ".")
    if crm:
        vol = crm.get("volume")
        issue = crm.get("issue")
        page = crm.get("page")
        if vol:
            parts.append(f"Vol. {vol}" + (f"({issue})" if issue else "") + (f", p. {page}" if page else "") + ".")
        elif page:
            parts.append(f"p. {page}.")
    if doi:
        parts.append(f"https://doi.org/{doi}")
    return " ".join(p for p in parts if p and p != ".").strip()


def safe_slug(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return text[:60] or "lot"


def download_pdf(urls, target):
    for url in urls:
        if not url:
            continue
        try:
            r = requests.get(url, headers=UA, timeout=90, allow_redirects=True)
            if r.ok and r.content[:4] == b"%PDF" and 10_000 < len(r.content) < 40_000_000:
                with open(target, "wb") as fh:
                    fh.write(r.content)
                return True
        except Exception:
            continue
    return False


def xml_escape(value):
    return (str(value).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def write_dublin_core(path, item):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<dublin_core schema=\"dc\">"]
    def field(element, qualifier, value):
        if value not in (None, ""):
            lines.append(f'  <dcvalue element="{element}" qualifier="{qualifier}">{xml_escape(value)}</dcvalue>')
    field("title", "none", item["title"])
    for author in item["authors"]:
        field("contributor", "author", author)
    field("date", "issued", item["year"])
    field("type", "none", DC_TYPES[item["doc_type"]])
    if item["doi"]:
        field("identifier", "doi", item["doi"])
        field("identifier", "uri", f"https://doi.org/{item['doi']}")
    field("identifier", "citation", item["citation"])
    for orcid in item.get("orcid_ids", []):
        field("identifier", "orcid", orcid)
    field("description", "abstract", item["abstract"])
    field("description", "affiliation", item["affiliations"])
    for kw in item["keywords"]:
        field("subject", "none", kw)
    field("language", "iso", item["language"])
    if item["venue"]:
        field("publisher", "none", item["venue"])
        field("source", "none", item["venue"])
    field("rights", "none", item["rights"])
    if item["license_url"]:
        field("rights", "uri", item["license_url"])
    field("description", "provenance", "Import par lots (SAF) – Travail de session ESI Open Repository, "
                                       + datetime.now().strftime("%Y-%m-%d"))
    lines.append("</dublin_core>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SAF, exist_ok=True)
    with open(os.path.join(DATA, "structure.json"), encoding="utf-8") as fh:
        structure = json.load(fh)
    orcid_works = {}
    p = os.path.join(DATA, "orcid_works.json")
    if os.path.exists(p):
        orcid_works = json.load(open(p, encoding="utf-8"))
    orcid_authors = {}
    p = os.path.join(DATA, "orcid_authors.json")
    if os.path.exists(p):
        orcid_authors = json.load(open(p, encoding="utf-8"))
    surname_orcid = {}
    for full, info in orcid_authors.items():
        tokens = normalize_name(full).split()
        surname = " ".join(tokens[1:]) if len(tokens) > 1 else tokens[0]
        surname_orcid[surname] = info["orcid"]

    with open(os.path.join(DATA, "corpus_source.csv"), encoding="utf-8") as fh:
        source_rows = list(csv.DictReader(fh))
    dois = [clean_doi(r["doi"]) for r in source_rows if r.get("doi")]
    print(f"Recuperation de {len(dois)} notices Crossref et OpenAlex...")
    oa_records = openalex_batch(dois)

    items = []
    valid = 0
    missing_crossref = []
    for idx, row in enumerate(source_rows, 1):
        doi = clean_doi(row["doi"])
        crm = crossref_get(doi)
        if not crm:
            missing_crossref.append(doi)
            print(f"  ! DOI introuvable dans Crossref : {doi}")
            continue
        valid += 1
        oa = oa_records.get(doi, {})
        title = clean_title(crm) or norm_text((oa.get("title") or ""))
        authors = crossref_authors(crm, oa)
        year = ""
        for key in ("issued", "published-print", "published-online", "created"):
            parts = ((crm.get(key) or {}).get("date-parts") or [])
            if parts and parts[0] and parts[0][0]:
                year = str(parts[0][0])
                break
        if not year and oa.get("publication_year"):
            year = str(oa["publication_year"])
        src = venue(crm, oa)
        rights, license_url = rights_status(oa, crm)
        keywords = [norm_text(k.get("display_name")) for k in (oa.get("keywords") or []) if k.get("display_name")]
        if not keywords:
            keywords = [norm_text(s) for s in (crm.get("subject") or [])]
        if not keywords:
            keywords = [norm_text(t.get("display_name")) for t in (oa.get("topics") or [])[:4]
                        if t.get("display_name")]
        keywords = [k for k in keywords if k][:6]
        abstract = abstract_from_inverted(oa.get("abstract_inverted_index"))
        language = (oa.get("language") or crm.get("language") or "fr").split("-")[0]
        if language not in ("fr", "en", "ar"):
            language = "fr"
        orcid_ids = []
        for author in authors:
            surname = normalize_name(author.split(",")[0])
            if surname in surname_orcid:
                orcid_ids.append(surname_orcid[surname])
        orcid_ids = sorted(set(orcid_ids))
        source = "OpenAlex + Crossref"
        if doi in orcid_works:
            source += " + ORCID"
        oa_services = ((oa.get("open_access") or {}).get("is_oa"))
        pdf_urls = []
        if str(row.get("include_pdf", "")).strip().lower() in ("oui", "yes", "1", "true"):
            for loc_key in ("best_oa_location", "primary_location"):
                loc = oa.get(loc_key) or {}
                if loc.get("pdf_url"):
                    pdf_urls.append(loc["pdf_url"])
            if (oa.get("open_access") or {}).get("oa_url"):
                pdf_urls.append(oa["open_access"]["oa_url"])
        citation = citation_text(authors, year, title, src, crm, doi)
        items.append({
            "id": f"ESI-{year or '0000'}-{idx:03d}",
            "citation": citation,
            "doi": doi,
            "title": title,
            "authors": authors,
            "year": year,
            "doc_type": row["doc_type"],
            "structure": row["structure"],
            "team": row.get("team", ""),
            "source": source,
            "abstract": abstract,
            "keywords": keywords,
            "language": language,
            "venue": src,
            "rights": rights,
            "license_url": license_url,
            "orcid_ids": orcid_ids,
            "pdf_urls": pdf_urls,
            "cited_by": oa.get("cited_by_count", ""),
            "affiliations": " — ".join(
                x for x in (STRUCTURE_LABELS.get(row["structure"], row["structure"]),
                            TEAM_LABELS.get(row.get("team", ""), "")) if x),
            "oa_status": ((oa.get("open_access") or {}).get("oa_status") or "closed"),
            "is_oa": bool(oa_services),
        })
        print(f"  + [{valid:02d}] {year} {row['doc_type']:<13} {title[:70]}")

    items.extend(EXTRA_ITEMS)
    for extra in EXTRA_ITEMS:
        extra["citation"] = citation_text(extra["authors"], extra["year"], extra["title"],
                                          extra["venue"], None, "")
        extra["orcid_ids"] = extra.get("orcid", [])
        extra["pdf_urls"] = []
        extra["is_oa"] = extra.get("rights", "").startswith("Accès ouvert")
        if "Diamond" in extra.get("rights", ""):
            extra["oa_status"] = "diamond"
        elif extra["is_oa"]:
            extra["oa_status"] = "gold"
        else:
            extra["oa_status"] = "closed"

    for item in items:
        if not item.get("citation"):
            crm = None
            item["citation"] = citation_text(item["authors"], item["year"], item["title"],
                                             item["venue"], None, item["doi"])

    # Generation des lots SAF par collection
    for old in os.listdir(SAF):
        old_path = os.path.join(SAF, old)
        if os.path.isdir(old_path):
            import shutil
            shutil.rmtree(old_path)
    os.makedirs(os.path.join(IMPORT, "map"), exist_ok=True)
    manifest = []
    pdf_count = 0
    counters = {}
    for item in items:
        structure_key = item["structure"]
        collection_name = COLLECTION_NAMES[item["doc_type"]]
        collection = structure["structures"][structure_key]["collections"][collection_name]
        slug = safe_slug(structure_key + "_" + collection_name)
        lot_dir = os.path.join(SAF, slug)
        os.makedirs(lot_dir, exist_ok=True)
        counters[slug] = counters.get(slug, 0) + 1
        item_dir = os.path.join(lot_dir, f"item_{counters[slug]:04d}")
        os.makedirs(item_dir, exist_ok=True)
        write_dublin_core(os.path.join(item_dir, "dublin_core.xml"), item)
        pdf_name = ""
        if item["pdf_urls"]:
            pdf_name = "article.pdf"
            if download_pdf(item["pdf_urls"], os.path.join(item_dir, pdf_name)):
                with open(os.path.join(item_dir, "contents"), "w", encoding="utf-8") as fh:
                    fh.write(pdf_name + "\n")
                pdf_count += 1
            else:
                pdf_name = ""
        item["pdf"] = pdf_name
        manifest.append({
            "id": item["id"],
            "doi": item["doi"],
            "titre": item["title"],
            "annee": item["year"],
            "type": DC_TYPES[item["doc_type"]],
            "structure": structure_key,
            "equipe": item.get("team", ""),
            "collection": collection_name,
            "handle_collection": collection["handle"],
            "lot": slug,
            "dossier": os.path.relpath(item_dir, IMPORT),
            "pdf": pdf_name,
            "statut_droits": item["rights"],
            "source": item["source"],
        })
        print(f"    SAF {slug}/{os.path.basename(item_dir)}"
              + (" [PDF]" if pdf_name else ""))

    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "corpus.json"), "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, indent=2)

    recensement_path = os.path.join(DATA, "recensement_publications.csv")
    with open(recensement_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["auteur", "titre", "type", "annee", "doi", "source", "statut_droits",
                         "identifiant_local", "laboratoire", "equipe", "collection", "langue",
                         "mots_cles", "url_doi", "fichier_pdf"])
        for item in items:
            writer.writerow([
                "; ".join(item["authors"]),
                item["title"],
                DC_TYPES[item["doc_type"]],
                item["year"],
                item["doi"] or "—",
                item["source"],
                item["rights"],
                item["id"],
                STRUCTURE_LABELS.get(item["structure"], item["structure"]),
                TEAM_LABELS.get(item.get("team", ""), item.get("team", "")),
                item["collection"] if "collection" in item else COLLECTION_NAMES[item["doc_type"]],
                item["language"],
                "; ".join(item["keywords"]),
                f"https://doi.org/{item['doi']}" if item["doi"] else "",
                item.get("pdf", ""),
            ])

    manifest_path = os.path.join(DATA, "import_manifest.csv")
    with open(manifest_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(manifest[0].keys()))
        writer.writeheader()
        writer.writerows(manifest)

    summary = {
        "date_generation": datetime.now().isoformat(timespec="seconds"),
        "notices": len(items),
        "avec_doi": sum(1 for i in items if i["doi"]),
        "pdf_telecharges": pdf_count,
        "lots": counters,
        "doi_non_trouves": missing_crossref,
        "oa_notices": sum(1 for i in items if i.get("is_oa")),
    }
    with open(os.path.join(DATA, "generation_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print("\nResume :", json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
