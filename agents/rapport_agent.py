import json
import os
from datetime import datetime
from langchain_core.messages import HumanMessage, SystemMessage
from utils.llm_factory import get_llm
from config import HISTORIQUE_DIR
from utils.pdf_generator import generer_pdf_constat


SYSTEM_PROMPT_EMAIL = """Tu es un agent spécialisé dans la rédaction de courriers logistiques professionnels en français.

Rédige un brouillon d'email de réclamation au transporteur, structuré et professionnel.

L'email doit contenir :
1. Objet clair avec référence du bon de livraison
2. Description précise des écarts et/ou dommages constatés
3. Demande de livraison complémentaire ou remboursement
4. Mention des réserves émises sur le bon de livraison
5. Délai de réponse demandé (30 jours)

Ton : formel, factuel.
Langue : français.
Format : email complet avec Objet / Corps / Signature.
"""


class RapportAgent:
    def __init__(self):
        self._llm = None
        os.makedirs(HISTORIQUE_DIR, exist_ok=True)

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_llm(temperature=0.3)
        return self._llm

    def generer_email(self, rapport_data: dict) -> str:
        bl       = rapport_data.get("bon_livraison", {})
        ecarts   = rapport_data.get("ecarts", [])
        dommages = rapport_data.get("dommages", [])
        decision = rapport_data.get("decision", {})

        prompt = f"""Génère un email de réclamation pour :

BON DE LIVRAISON : {bl.get('numero', 'N/A')}
DATE LIVRAISON   : {bl.get('date', 'N/A')}
TRANSPORTEUR     : {bl.get('transporteur', bl.get('fournisseur', 'N/A'))}

ÉCARTS ({len(ecarts)}) :
{json.dumps(ecarts, ensure_ascii=False, indent=2)}

DOMMAGES ({len([d for d in dommages if d.get('gravite') != 'aucun'])}) :
{json.dumps([d for d in dommages if d.get('gravite') != 'aucun'], ensure_ascii=False, indent=2)}

DÉCISION : {decision.get('decision', 'N/A')}
RÉSERVES : {', '.join(decision.get('reserves', []))}
DÉLAI    : {decision.get('delai_reclamation', '3 jours ouvrés')}
"""
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_EMAIL),
            HumanMessage(content=prompt)
        ]
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            return f"Erreur génération email : {str(e)}"

    def sauvegarder_historique(self, rapport_data: dict, id_reception: str) -> str:
        # Retirer les photos base64 pour ne pas surcharger le JSON
        data_sans_photos = {k: v for k, v in rapport_data.items() if k != "photos_base64"}
        chemin = os.path.join(HISTORIQUE_DIR, f"{id_reception}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(data_sans_photos, f, ensure_ascii=False, indent=2)
        return chemin

    def run(self, state: dict) -> dict:
        state["etape_courante"] = "rapport"
        rapport_data = {
            "id_reception":    state.get("id_reception"),
            "date_traitement": datetime.now().isoformat(),
            "bon_livraison":   state.get("bon_livraison", {}),
            "bon_commande":    state.get("bon_commande", {}),
            "ecarts":          state.get("ecarts", []),
            "dommages":        state.get("dommages", []),
            "decision":        state.get("decision", {}),
        }

        decision = state.get("decision", {})
        if decision.get("decision") in ["accepter_sous_reserve", "refuser"]:
            state["email_reclamation"] = self.generer_email(rapport_data)
            rapport_data["email_reclamation"] = state["email_reclamation"]

        try:
            chemin_pdf = generer_pdf_constat(rapport_data)
            state["chemin_pdf"] = chemin_pdf
            rapport_data["chemin_pdf"] = chemin_pdf
        except Exception as e:
            state["erreurs"] = state.get("erreurs", []) + [f"Erreur PDF : {str(e)}"]

        self.sauvegarder_historique(rapport_data, state.get("id_reception", "unknown"))
        state["rapport_final"] = rapport_data
        return state
