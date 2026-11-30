import json
from typing import List
from langchain_core.messages import HumanMessage, SystemMessage
from utils.llm_factory import get_vision_llm
from config import LLM_PROVIDER


SYSTEM_PROMPT_INSPECTION = """Tu es un agent spécialisé dans l'inspection visuelle de colis logistiques.

Analyse l'image fournie et détecte les dommages visibles.

Types de dommages :
- carton_ecrase : déformation, aplatissement
- dechirure : déchirure, perforation
- humidite : traces d'eau, mouillure
- emballage_ouvert : ruban décollé, rabats ouverts
- autre : tout autre dommage visible

Niveaux de gravité :
- aucun : aucun dommage
- mineur : dommage léger n'affectant pas le contenu
- majeur : dommage significatif pouvant affecter le contenu
- critique : dommage grave, contenu probablement atteint

Retourne STRICTEMENT ce JSON (sans markdown) :
{
  "colis_detectes": nombre,
  "dommages": [
    {
      "colis_id": 1,
      "type_dommage": "type",
      "gravite": "niveau",
      "description": "description précise du dommage"
    }
  ],
  "observation_generale": "observation globale"
}

Si aucun dommage : dommages = [].
Retourne UNIQUEMENT le JSON brut.
"""


class InspectionAgent:
    def __init__(self):
        self._llm = None

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_vision_llm()
        return self._llm

    def analyser_photo(self, image_base64: str, nom_photo: str = "photo", colis_id: int = 1) -> dict:
        # Construction du message selon le fournisseur
        content_parts = [
            {
                "type": "text",
                "text": f"Analyse cette image (référence : {nom_photo}, colis #{colis_id}) et détecte les dommages."
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{image_base64}",
                    "detail": "high"
                }
            }
        ]

        messages = [
            SystemMessage(content=SYSTEM_PROMPT_INSPECTION),
            HumanMessage(content=content_parts)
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
            data = json.loads(content.strip())
            for d in data.get("dommages", []):
                d["photo_reference"] = nom_photo
            return data
        except Exception as e:
            return {
                "colis_detectes": 1,
                "dommages": [],
                "observation_generale": f"Erreur analyse : {str(e)}",
                "erreur": str(e)
            }

    def analyser_toutes_photos(self, photos_base64: List[str], noms_photos: List[str]) -> List[dict]:
        tous_dommages = []
        for idx, (photo, nom) in enumerate(zip(photos_base64, noms_photos)):
            resultat = self.analyser_photo(photo, nom, colis_id=idx + 1)
            dommages = resultat.get("dommages", [])
            if not dommages:
                tous_dommages.append({
                    "colis_id": idx + 1,
                    "type_dommage": "aucun",
                    "gravite": "aucun",
                    "description": resultat.get("observation_generale", "Aucun dommage visible"),
                    "photo_reference": nom
                })
            else:
                tous_dommages.extend(dommages)
        return tous_dommages

    def run(self, state: dict) -> dict:
        state["etape_courante"] = "inspection"
        photos = state.get("photos_base64", [])
        noms   = state.get("noms_photos", [])
        if photos:
            state["dommages"] = self.analyser_toutes_photos(photos, noms)
        else:
            state["dommages"] = []
        return state
