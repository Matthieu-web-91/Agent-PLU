"""Accès aux API publiques du Géoportail de l'Urbanisme (GPU) et de l'administration française."""

import json
import urllib.parse
import urllib.request

GPU_BASE = "https://www.geoportail-urbanisme.gouv.fr"
COMMUNES_URL = "https://geo.api.gouv.fr/communes"

_USER_AGENT = "agent-plu/0.1 (Mistral Agents SDK)"


def _get_json(url: str, timeout: int = 30):
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": _USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rechercher_communes(nom: str) -> list[dict]:
    nom = (nom or "").strip()
    if not nom:
        raise ValueError("Le nom de commune est obligatoire.")
    query = urllib.parse.urlencode({"nom": nom, "fields": "code,nom,codesPostaux"})
    data = _get_json(f"{COMMUNES_URL}?{query}")
    return [
        {
            "code_insee": commune["code"],
            "nom": commune["nom"],
            "codes_postaux": commune.get("codesPostaux", []),
        }
        for commune in data
    ]


def _archive_url(document: dict) -> str:
    nom_archive = (document.get("originalName") or "").replace("\n", "").replace("\r", "").strip()
    if not nom_archive:
        nom_archive = document.get("name") or "document"
    return f"{GPU_BASE}/api/document/{document['id']}/download/{nom_archive}.zip"


def documents_urbanisme(code_insee: str) -> list[dict]:
    code = str(code_insee or "").strip()
    if not (len(code) == 5 and code.isdigit()):
        raise ValueError("Le code INSEE doit comporter exactement 5 chiffres.")
    documents = _get_json(f"{GPU_BASE}/api/document?partition=DU_{code}")
    resultats = []
    for document in documents:
        maillage = document.get("grid") or {}
        statut = document.get("status")
        statut_effectif = document.get("effectiveStatus")
        resultats.append(
            {
                "id": document.get("id"),
                "type": document.get("type"),
                "nom": (document.get("originalName") or "").replace("\n", "").strip(),
                "commune": maillage.get("title"),
                "rnu": maillage.get("rnu"),
                "en_vigueur": statut == "document.production" and statut_effectif == "EN_VIGUEUR",
                "statut": statut,
                "statut_effectif": statut_effectif,
                "date_publication": document.get("publicationDate"),
                "url_fiche": f"{GPU_BASE}/document/{document.get('id')}",
                "url_archive_zip": _archive_url(document),
            }
        )
    return resultats
