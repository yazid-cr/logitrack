import json
from langchain_core.messages import HumanMessage, SystemMessage
from utils.llm_factory import get_llm
from utils.schemas import BonDocument


SYSTEM_PROMPT_EXTRACTION = """Tu es un agent spécialisé dans l'extraction d'informations à partir de documents logistiques (bons de livraison et bons de commande).

Extrait les informations suivantes du document et retourne-les STRICTEMENT en JSON valide selon ce schéma :
{
  "numero": "numéro du document",
  "date": "date au format YYYY-MM-DD",
  "fournisseur": "nom du fournisseur",
  "transporteur": "nom du transporteur (si présent, sinon null)",
  "destinataire": "nom du destinataire",
  "lignes": [
    {
      "reference": "référence article",
      "designation": "désignation article",
      "quantite": nombre,
      "unite": "unité (pièce, kg, etc.)",
      "poids": nombre ou null
    }
  ],
  "poids_total": nombre ou null,
  "nb_colis": nombre ou null,
  "observations": "observations éventuelles ou null"
}

Règles strictes :
- Si une information est absente, utilise null (pas de chaîne vide)
- Les quantités doivent être des nombres (pas des chaînes)
- Retourne UNIQUEMENT le JSON brut, sans balises markdown, sans texte avant ou après
- Langue : français
"""


class ExtractionAgent:
    def __init__(self):
        self._llm = None

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_llm()
        return self._llm

    def extraire_document(self, contenu_texte: str, type_document: str = "bon de livraison") -> dict:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_EXTRACTION),
            HumanMessage(content=f"Voici le contenu d'un {type_document} :\n\n{contenu_texte}\n\nExtrait les informations en JSON.")
        ]
        try:
            response = self.llm.invoke(messages)
            content = response.content.strip()
            # Nettoyer balises markdown
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            data = json.loads(content)
            validated = BonDocument(**data)
            return validated.model_dump()
        except json.JSONDecodeError as e:
            return {"numero": "ERREUR_EXTRACTION", "erreur": f"JSON invalide : {str(e)}", "contenu_brut": contenu_texte[:300]}
        except Exception as e:
            return {"numero": "ERREUR_EXTRACTION", "erreur": str(e)}

    def run(self, state: dict) -> dict:
        state["etape_courante"] = "extraction"
        if state.get("contenu_bl"):
            state["bon_livraison"] = self.extraire_document(state["contenu_bl"], "bon de livraison")
        if state.get("contenu_bc"):
            state["bon_commande"] = self.extraire_document(state["contenu_bc"], "bon de commande")
        return state
