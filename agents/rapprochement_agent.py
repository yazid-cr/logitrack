import json
from langchain_core.messages import HumanMessage, SystemMessage
from utils.llm_factory import get_llm


SYSTEM_PROMPT_RAPPROCHEMENT = """Tu es un agent spécialisé dans le rapprochement de documents logistiques.

Compare le bon de livraison (BL) avec le bon de commande (BC) et identifie TOUS les écarts.

Types d'écarts :
- quantite_manquante : quantité reçue < quantité commandée
- quantite_excedentaire : quantité reçue > quantité commandée
- reference_absente : article commandé absent du BL
- reference_inconnue : article dans BL non présent dans BC

Retourne STRICTEMENT ce JSON (sans markdown) :
{
  "ecarts": [
    {
      "reference": "ref article",
      "type_ecart": "type",
      "valeur_commande": nombre ou null,
      "valeur_recue": nombre ou null,
      "description": "description claire de l'écart"
    }
  ],
  "resume": "résumé textuel"
}

Si aucun écart : {"ecarts": [], "resume": "Aucun écart détecté."}
Retourne UNIQUEMENT le JSON brut.
"""


class RapprochementAgent:
    def __init__(self):
        self._llm = None

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_llm()
        return self._llm

    def comparer(self, bon_livraison: dict, bon_commande: dict) -> dict:
        prompt = f"""Bon de Commande (BC) :
{json.dumps(bon_commande, ensure_ascii=False, indent=2)}

Bon de Livraison (BL) :
{json.dumps(bon_livraison, ensure_ascii=False, indent=2)}

Identifie tous les écarts entre ces deux documents."""

        messages = [
            SystemMessage(content=SYSTEM_PROMPT_RAPPROCHEMENT),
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
            return {"ecarts": [], "resume": f"Erreur rapprochement : {str(e)}", "erreur": str(e)}

    def run(self, state: dict) -> dict:
        state["etape_courante"] = "rapprochement"
        bl = state.get("bon_livraison", {})
        bc = state.get("bon_commande", {})
        if bl and bc:
            resultat = self.comparer(bl, bc)
            state["ecarts"] = resultat.get("ecarts", [])
            state["resume_ecarts"] = resultat.get("resume", "")
        else:
            state["ecarts"] = []
            state["resume_ecarts"] = "Documents manquants."
        return state
