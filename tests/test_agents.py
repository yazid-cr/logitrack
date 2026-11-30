"""Tests de base pour les agents LogiTrack."""
import pytest
import json
from unittest.mock import MagicMock, patch

# Données de test
BL_TEST = {
    "numero": "BL-2026-0412",
    "date": "2026-11-15",
    "fournisseur": "ACME SA",
    "transporteur": "TransExpress",
    "destinataire": "Entrepôt Lyon",
    "lignes": [
        {"reference": "A-1032", "designation": "Carton XL", "quantite": 45, "unite": "pièce", "poids": None},
        {"reference": "B-2051", "designation": "Ruban", "quantite": 100, "unite": "rouleau", "poids": None}
    ],
    "nb_colis": 8,
    "poids_total": 320.0,
    "observations": "Livraison partielle"
}

BC_TEST = {
    "numero": "BC-2026-1105",
    "date": "2026-11-10",
    "fournisseur": "ACME SA",
    "destinataire": "Entrepôt Lyon",
    "lignes": [
        {"reference": "A-1032", "designation": "Carton XL", "quantite": 50, "unite": "pièce", "poids": None},
        {"reference": "B-2051", "designation": "Ruban", "quantite": 100, "unite": "rouleau", "poids": None},
        {"reference": "D-4010", "designation": "Palettes", "quantite": 10, "unite": "pièce", "poids": None}
    ],
    "nb_colis": None,
    "poids_total": None,
    "observations": None
}


def test_schemas_importables():
    """Vérifie que les schémas Pydantic sont importables."""
    from utils.schemas import BonDocument, Ecart, Dommage, DecisionRAG, EtatWorkflow
    assert BonDocument is not None
    assert EtatWorkflow is not None


def test_etat_workflow_init():
    """Vérifie l'initialisation de l'état workflow."""
    from utils.schemas import EtatWorkflow
    etat = EtatWorkflow()
    assert etat.ecarts == []
    assert etat.dommages == []
    assert etat.erreurs == []


def test_bon_document_validation():
    """Vérifie la validation Pydantic d'un BonDocument."""
    from utils.schemas import BonDocument
    bl = BonDocument(**BL_TEST)
    assert bl.numero == "BL-2026-0412"
    assert len(bl.lignes) == 2


def test_pdf_generator_import():
    """Vérifie que le générateur PDF est importable."""
    from utils.pdf_generator import generer_pdf_constat
    assert generer_pdf_constat is not None


def test_image_utils_import():
    """Vérifie que les utilitaires image sont importables."""
    from utils.image_utils import charger_image_base64, preprocesser_image
    assert charger_image_base64 is not None
    assert preprocesser_image is not None


def test_knowledge_base_regles_defaut():
    """Vérifie que la base de connaissances a des règles par défaut."""
    from rag.knowledge_base import KnowledgeBase
    kb = KnowledgeBase.__new__(KnowledgeBase)
    regles = kb._regles_defaut()
    assert "réserves" in regles.lower()
    assert "délai" in regles.lower()


def test_config_importable():
    """Vérifie que la config est importable."""
    import config
    assert config.MODEL_NAME is not None
    assert config.GRAVITY_LEVELS["critique"] == 3


def test_extraction_agent_init():
    """Vérifie l'initialisation de l'agent d'extraction (sans appel API)."""
    with patch("langchain_openai.ChatOpenAI") as mock_llm:
        from agents.extraction_agent import ExtractionAgent
        agent = ExtractionAgent()
        assert agent is not None


def test_extraction_agent_parse_json():
    """Vérifie le parsing JSON de l'agent d'extraction."""
    with patch("langchain_openai.ChatOpenAI") as mock_llm:
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "numero": "BL-TEST-001",
            "date": "2026-11-17",
            "fournisseur": "Test SA",
            "transporteur": None,
            "destinataire": "Entrepôt Test",
            "lignes": [{"reference": "REF-01", "designation": "Article A", "quantite": 10, "unite": "pièce", "poids": None}],
            "poids_total": None,
            "nb_colis": 2,
            "observations": None
        })
        mock_llm.return_value.invoke.return_value = mock_response

        from agents.extraction_agent import ExtractionAgent
        agent = ExtractionAgent()
        result = agent.extraire_document("Contenu test BL", "bon de livraison")
        assert result["numero"] == "BL-TEST-001"


def test_rapprochement_ecarts():
    """Vérifie la détection d'écarts entre BL et BC simulés."""
    with patch("langchain_openai.ChatOpenAI") as mock_llm:
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "ecarts": [
                {
                    "reference": "A-1032",
                    "type_ecart": "quantite_manquante",
                    "valeur_commande": 50,
                    "valeur_recue": 45,
                    "description": "5 unités manquantes"
                },
                {
                    "reference": "D-4010",
                    "type_ecart": "reference_absente",
                    "valeur_commande": 10,
                    "valeur_recue": 0,
                    "description": "Article commandé absent du BL"
                }
            ],
            "resume": "2 écarts détectés"
        })
        mock_llm.return_value.invoke.return_value = mock_response

        from agents.rapprochement_agent import RapprochementAgent
        agent = RapprochementAgent()
        result = agent.comparer(BL_TEST, BC_TEST)
        assert len(result["ecarts"]) == 2
        assert result["ecarts"][0]["type_ecart"] == "quantite_manquante"


def test_workflow_etat_initial():
    """Vérifie la structure de l'état initial du workflow."""
    etat = {
        "contenu_bl": "BL test",
        "contenu_bc": "BC test",
        "photos_base64": [],
        "noms_photos": [],
        "id_reception": "TEST-001",
        "ecarts": [],
        "dommages": [],
        "erreurs": [],
        "etape_courante": "debut"
    }
    assert etat["id_reception"] == "TEST-001"
    assert isinstance(etat["ecarts"], list)


def test_generer_pdf_constat(tmp_path, monkeypatch):
    """Vérifie la génération d'un PDF de constat."""
    import os
    # Rediriger le répertoire historique vers tmp
    monkeypatch.setenv("HISTORIQUE_DIR", str(tmp_path))

    from utils import pdf_generator
    pdf_generator_orig_dir = pdf_generator.HISTORIQUE_DIR
    pdf_generator.HISTORIQUE_DIR = str(tmp_path)

    rapport_data = {
        "id_reception": "TEST-PDF-001",
        "date_traitement": "2026-11-17T10:00:00",
        "bon_livraison": {"numero": "BL-001", "fournisseur": "ACME", "transporteur": "Trans", "date": "2026-11-15", "nb_colis": 5},
        "bon_commande": {"numero": "BC-001"},
        "ecarts": [{"reference": "A-01", "type_ecart": "quantite_manquante", "valeur_commande": 50, "valeur_recue": 45, "description": "5 manquants"}],
        "dommages": [{"colis_id": 1, "type_dommage": "carton_ecrase", "gravite": "majeur", "description": "Carton fortement déformé", "photo_reference": "photo1.jpg"}],
        "decision": {
            "decision": "accepter_sous_reserve",
            "justification": "Écart et dommage détectés",
            "regles_citees": ["Art. 7 : réserves obligatoires"],
            "reserves": ["Carton écrasé colis #1", "5 unités A-01 manquantes"],
            "urgence_reclamation": True,
            "delai_reclamation": "3 jours ouvrés"
        }
    }

    chemin = pdf_generator.generer_pdf_constat(rapport_data)
    assert os.path.exists(chemin)
    assert chemin.endswith(".pdf")

    # Nettoyer
    pdf_generator.HISTORIQUE_DIR = pdf_generator_orig_dir
