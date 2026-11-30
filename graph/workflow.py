from typing import Annotated
from langgraph.graph import StateGraph, END
from agents.extraction_agent import ExtractionAgent
from agents.rapprochement_agent import RapprochementAgent
from agents.inspection_agent import InspectionAgent
from agents.rag_agent import RAGAgent
from agents.rapport_agent import RapportAgent


def creer_workflow():
    """
    Crée et retourne le graphe d'agents LangGraph.

    Flux :
    extraction → inspection → rapprochement → rag_conformite → rapport → END
    """
    # Initialiser les agents
    extraction_agent = ExtractionAgent()
    rapprochement_agent = RapprochementAgent()
    inspection_agent = InspectionAgent()
    rag_agent = RAGAgent()
    rapport_agent = RapportAgent()

    # Créer le graphe
    workflow = StateGraph(dict)

    # Ajouter les nœuds
    workflow.add_node("extraction", extraction_agent.run)
    workflow.add_node("inspection", inspection_agent.run)
    workflow.add_node("rapprochement", rapprochement_agent.run)
    workflow.add_node("rag_conformite", rag_agent.run)
    workflow.add_node("rapport", rapport_agent.run)
    workflow.add_node("fusion", _noeud_fusion)

    # Définir le point d'entrée
    workflow.set_entry_point("extraction")

    # Flux principal
    workflow.add_edge("extraction", "inspection")
    workflow.add_edge("inspection", "rapprochement")
    workflow.add_edge("rapprochement", "rag_conformite")
    workflow.add_edge("rag_conformite", "rapport")
    workflow.add_edge("rapport", END)

    return workflow.compile()


def _noeud_fusion(state: dict) -> dict:
    """Nœud de fusion des résultats parallèles (réservé pour évolution)."""
    return state


def _routage_conditionnel(state: dict) -> str:
    """
    Routage conditionnel : si aucun écart ni dommage, simplifier le rapport.
    """
    ecarts = state.get("ecarts", [])
    dommages = state.get("dommages", [])
    dommages_reels = [d for d in dommages if d.get("gravite") != "aucun"]

    if not ecarts and not dommages_reels:
        return "rapport_simple"
    return "rag_conformite"


def executer_workflow(
    contenu_bl: str,
    contenu_bc: str,
    photos_base64: list,
    noms_photos: list,
    id_reception: str
) -> dict:
    """
    Exécute le workflow complet de vérification.

    Args:
        contenu_bl: Texte du bon de livraison
        contenu_bc: Texte du bon de commande
        photos_base64: Liste des photos encodées en base64
        noms_photos: Noms des fichiers photos
        id_reception: Identifiant unique de la réception

    Returns:
        dict: État final avec tous les résultats
    """
    etat_initial = {
        "contenu_bl": contenu_bl,
        "contenu_bc": contenu_bc,
        "photos_base64": photos_base64,
        "noms_photos": noms_photos,
        "id_reception": id_reception,
        "ecarts": [],
        "dommages": [],
        "erreurs": [],
        "etape_courante": "debut"
    }

    app = creer_workflow()
    etat_final = app.invoke(etat_initial)

    return etat_final
