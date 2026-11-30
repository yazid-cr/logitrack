import json
from langchain_core.messages import HumanMessage, SystemMessage
from utils.llm_factory import get_llm
from rag.knowledge_base import KnowledgeBase


SYSTEM_PROMPT_RAG = """Tu es un agent expert en réglementation du transport et en droit logistique français.

Sur la base des règles de transport fournies, des écarts constatés et des dommages détectés, formule une recommandation de décision argumentée.

Décisions possibles :
- accepter : livraison conforme, aucun problème
- accepter_sous_reserve : livraison acceptée avec réserves notées sur le bon
- refuser : livraison refusée (dommages critiques ou écarts majeurs)

Retourne STRICTEMENT ce JSON (sans markdown) :
{
  "decision": "accepter|accepter_sous_reserve|refuser",
  "justification": "explication détaillée",
  "regles_citees": ["règle 1 citée textuellement", "règle 2..."],
  "reserves": ["réserve 1 à noter", "réserve 2..."],
  "urgence_reclamation": true|false,
  "delai_reclamation": "délai applicable"
}

IMPORTANT : Cite toujours les articles précis des règles sur lesquels tu t'appuies.
Retourne UNIQUEMENT le JSON brut.
"""


class RAGAgent:
    def __init__(self):
        self._llm = None
        self._kb  = None

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_llm()
        return self._llm

    @property
    def kb(self):
        if self._kb is None:
            self._kb = KnowledgeBase()
        return self._kb

    def recommander(self, ecarts: list, dommages: list, contexte: str = "") -> dict:
        query = self._construire_query(ecarts, dommages)
        regles = self.kb.rechercher(query, k=5)
        contexte_regles = "\n\n---\n\n".join(regles)

        prompt = f"""RÈGLES DE TRANSPORT APPLICABLES :
{contexte_regles}

---

ÉCARTS CONSTATÉS :
{json.dumps(ecarts, ensure_ascii=False, indent=2)}

DOMMAGES DÉTECTÉS :
{json.dumps(dommages, ensure_ascii=False, indent=2)}

{f"CONTEXTE : {contexte}" if contexte else ""}

Formule la recommandation."""

        messages = [
            SystemMessage(content=SYSTEM_PROMPT_RAG),
            HumanMessage(content=prompt)
        ]
        try:
            response = self.llm.invoke(messages)
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            return json.loads(content.strip())
        except Exception as e:
            # Décision de repli basée sur les données
            gravites = [d.get("gravite", "aucun") for d in dommages]
            if "critique" in gravites:
                decision = "refuser"
            elif ecarts or "majeur" in gravites:
                decision = "accepter_sous_reserve"
            else:
                decision = "accepter"
            return {
                "decision": decision,
                "justification": f"Décision automatique (erreur RAG : {str(e)})",
                "regles_citees": ["Art. 3 – Délai de réclamation : 3 jours ouvrés"],
                "reserves": [e.get("description", "") for e in ecarts],
                "urgence_reclamation": bool(ecarts or [d for d in dommages if d.get("gravite") != "aucun"]),
                "delai_reclamation": "3 jours ouvrés"
            }

    def _construire_query(self, ecarts: list, dommages: list) -> str:
        elements = []
        if ecarts:
            elements.append(f"{len(ecarts)} écart(s) : manquants et références absentes")
        gravites = [d.get("gravite") for d in dommages if d.get("gravite") not in ("aucun", None)]
        if gravites:
            elements.append(f"dommages {', '.join(set(gravites))} sur colis")
        if not elements:
            return "livraison conforme sans écart ni dommage, procédure acceptation"
        return "procédure pour " + " et ".join(elements) + " lors de la réception marchandises"

    def run(self, state: dict) -> dict:
        state["etape_courante"] = "rag_conformite"
        ecarts   = state.get("ecarts", [])
        dommages = state.get("dommages", [])
        bl = state.get("bon_livraison", {})
        contexte = f"BL n°{bl.get('numero','N/A')} – Fournisseur : {bl.get('fournisseur','N/A')}"
        state["decision"] = self.recommander(ecarts, dommages, contexte)
        return state
