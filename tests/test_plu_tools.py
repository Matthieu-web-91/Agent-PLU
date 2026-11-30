import unittest
from unittest.mock import patch

from plu_tools import documents_urbanisme, rechercher_communes

COMMUNES_VANNES = [
    {"code": "56260", "nom": "Vannes", "codesPostaux": ["56000"]},
    {"code": "86265", "nom": "Vannes-le-Châtel", "codesPostaux": ["86110"]},
]

DOCUMENTS_VANNES = [
    {
        "id": "307bad3afaf54d85437de571841ed714",
        "status": "document.production",
        "effectiveStatus": "EN_VIGUEUR",
        "legalStatus": "APPROVED",
        "publicationDate": "14/06/2024 22:06:57",
        "originalName": "56260_PLU_20240408",
        "type": "PLU",
        "name": "DU_56260",
        "grid": {"name": "56260", "title": "VANNES", "type": "municipality", "rnu": False},
    },
    {
        "id": "fc14c5df8752390785ac18d720e119a5",
        "status": "document.deleted",
        "effectiveStatus": "ARCHIVE",
        "legalStatus": "APPROVED",
        "publicationDate": "07/04/2022 10:07:38",
        "originalName": "56260_\nPLU_20220404",
        "type": "PLU",
        "name": "DU_56260",
        "grid": {"name": "56260", "title": "VANNES", "type": "municipality", "rnu": False},
    },
]


class TestRechercherCommunes(unittest.TestCase):
    @patch("plu_tools._get_json", return_value=COMMUNES_VANNES)
    def test_renvoie_code_insee_et_nom(self, _mock):
        resultats = rechercher_communes("Vannes")
        self.assertEqual(resultats[0]["code_insee"], "56260")
        self.assertEqual(resultats[0]["nom"], "Vannes")

    def test_nom_vide_leve_erreur(self):
        with self.assertRaises(ValueError):
            rechercher_communes("   ")


class TestDocumentsUrbanisme(unittest.TestCase):
    @patch("plu_tools._get_json", return_value=DOCUMENTS_VANNES)
    def test_marque_le_document_en_vigueur(self, _mock):
        resultats = documents_urbanisme("56260")
        self.assertEqual(len(resultats), 2)
        self.assertEqual(resultats[0]["en_vigueur"], True)
        self.assertEqual(resultats[1]["en_vigueur"], False)

    @patch("plu_tools._get_json", return_value=DOCUMENTS_VANNES)
    def test_url_archive_propre_et_complete(self, _mock):
        resultats = documents_urbanisme("56260")
        self.assertEqual(
            resultats[0]["url_archive_zip"],
            "https://www.geoportail-urbanisme.gouv.fr/api/document/"
            "307bad3afaf54d85437de571841ed714/download/56260_PLU_20240408.zip",
        )
        self.assertNotIn("\n", resultats[1]["url_archive_zip"])

    def test_code_insee_invalide_leve_erreur(self):
        with self.assertRaises(ValueError):
            documents_urbanisme("5626")
        with self.assertRaises(ValueError):
            documents_urbanisme("abcde")


if __name__ == "__main__":
    unittest.main()
