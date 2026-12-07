#!/usr/bin/env python3
"""Cree l'arborescence de communautes et collections du depot ouvert de l'ESI."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dspace_api import DSpaceClient

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "structure.json")

ROOT = {
    "name": "ESI – École des Sciences de l’Information",
    "description": "Archive ouverte institutionnelle de l’École des Sciences de l’Information "
                   "(Rabat, Maroc) : centralisation, structuration et analyse de la production scientifique.",
}

STRUCTURES = [
    {
        "key": "GDCC",
        "name": "Département Génie des données, des contenus et des connaissances (GDCC)",
        "description": "Département GDCC de l’ESI : ingénierie des données, des contenus, "
                       "des connaissances et intelligence artificielle.",
    },
    {
        "key": "GDVSRM",
        "name": "Département Génie documentaire, veille stratégique et records management (GDVSRM)",
        "description": "Département GDVSRM de l’ESI : ingénierie documentaire, veille stratégique, "
                       "records management et intelligence compétitive.",
    },
    {
        "key": "LyRICA",
        "name": "Laboratoire LyRICA – Informatique, Sciences de données et Intelligence Artificielle",
        "description": "Laboratoire LyRICA (Pr Mounia MIKRAM). Équipes : ITQAN, MERIDIAN, MMLO, TICAR.",
    },
    {
        "key": "MIKS",
        "name": "Laboratoire MIKS – Médiation, Information, Knowledge, Society",
        "description": "Laboratoire MIKS (Pr Hayat ZEROUALI). Équipes : ITS, AMEPIC, CIAS, IRIS.",
    },
]

COLLECTIONS = [
    ("Articles scientifiques", "Articles publiés dans des revues scientifiques."),
    ("Communications", "Communications présentées dans des conférences et colloques."),
    ("Ouvrages et chapitres", "Ouvrages, chapitres d’ouvrage et monographies."),
    ("Thèses et mémoires", "Thèses de doctorat et mémoires de fin d’études."),
]


def find_by_name(items, name):
    for item in items:
        if item.get("name") == name:
            return item
    return None


def ensure_community(client, parent, name, description):
    if parent is None:
        existing = client.paginate("/core/communities", "communities")
    else:
        existing = client.paginate(f"/core/communities/{parent['uuid']}/subcommunities", "subcommunities")
    found = find_by_name(existing, name)
    if found:
        print(f"  = communaute existante : {name} [{found.get('handle')}]")
        return found
    payload = {
        "name": name,
        "metadata": {
            "dc.title": [{"value": name, "language": "fr"}],
            "dc.description.abstract": [{"value": description, "language": "fr"}],
        },
    }
    if parent is None:
        created = client.post("/core/communities", payload)
    else:
        created = client.post("/core/communities", payload, params={"parent": parent["uuid"]})
    print(f"  + communaute creee : {name} [{created.get('handle')}]")
    return created


def ensure_collection(client, community, name, description):
    existing = client.paginate(f"/core/communities/{community['uuid']}/collections", "collections")
    found = find_by_name(existing, name)
    if found:
        print(f"      = collection existante : {name} [{found.get('handle')}]")
        return found
    payload = {
        "name": name,
        "metadata": {
            "dc.title": [{"value": name, "language": "fr"}],
            "dc.description.abstract": [{"value": description, "language": "fr"}],
        },
    }
    created = client.post("/core/collections", payload, params={"parent": community["uuid"]})
    print(f"      + collection creee : {name} [{created.get('handle')}]")
    return created


def main():
    client = DSpaceClient()
    print("Connexion API DSpace : OK")
    root = ensure_community(client, None, ROOT["name"], ROOT["description"])

    structure = {"root": {"name": root["name"], "uuid": root["uuid"], "handle": root["handle"]}, "structures": {}}
    for s in STRUCTURES:
        community = ensure_community(client, root, s["name"], s["description"])
        collections = {}
        for cname, cdesc in COLLECTIONS:
            collection = ensure_collection(client, community, cname, cdesc)
            collections[cname] = {
                "uuid": collection["uuid"],
                "handle": collection["handle"],
                "name": collection["name"],
            }
        structure["structures"][s["key"]] = {
            "name": community["name"],
            "uuid": community["uuid"],
            "handle": community["handle"],
            "collections": collections,
        }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(structure, fh, ensure_ascii=False, indent=2)
    print(f"\nArborescence enregistree dans {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
