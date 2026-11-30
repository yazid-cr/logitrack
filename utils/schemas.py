from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date


class LigneDocument(BaseModel):
    reference: str
    designation: Optional[str] = None
    quantite: float
    unite: Optional[str] = None
    poids: Optional[float] = None


class BonDocument(BaseModel):
    numero: str
    date: Optional[str] = None
    fournisseur: Optional[str] = None
    transporteur: Optional[str] = None
    destinataire: Optional[str] = None
    lignes: List[LigneDocument] = Field(default_factory=list)
    poids_total: Optional[float] = None
    nb_colis: Optional[int] = None
    observations: Optional[str] = None


class Ecart(BaseModel):
    reference: str
    type_ecart: str  # quantite_manquante, quantite_excedentaire, reference_absente, reference_inconnue
    valeur_commande: Optional[float] = None
    valeur_recue: Optional[float] = None
    description: str


class Dommage(BaseModel):
    colis_id: int
    type_dommage: str  # carton_ecrase, dechirure, humidite, emballage_ouvert, autre
    gravite: str  # aucun, mineur, majeur, critique
    description: str
    photo_reference: Optional[str] = None


class DecisionRAG(BaseModel):
    decision: str  # accepter, accepter_sous_reserve, refuser
    justification: str
    regles_citees: List[str] = Field(default_factory=list)
    reserves: List[str] = Field(default_factory=list)


class RapportReception(BaseModel):
    id_reception: str
    date_traitement: str
    bon_livraison: BonDocument
    bon_commande: BonDocument
    ecarts: List[Ecart] = Field(default_factory=list)
    dommages: List[Dommage] = Field(default_factory=list)
    decision: DecisionRAG
    email_reclamation: Optional[str] = None
    chemin_pdf: Optional[str] = None


class EtatWorkflow(BaseModel):
    """État partagé entre les agents du graphe LangGraph"""
    # Entrées
    contenu_bl: Optional[str] = None       # texte extrait du BL
    contenu_bc: Optional[str] = None       # texte extrait du BC
    photos_base64: List[str] = Field(default_factory=list)
    noms_photos: List[str] = Field(default_factory=list)

    # Sorties intermédiaires
    bon_livraison: Optional[dict] = None
    bon_commande: Optional[dict] = None
    ecarts: List[dict] = Field(default_factory=list)
    dommages: List[dict] = Field(default_factory=list)

    # Sortie finale
    decision: Optional[dict] = None
    email_reclamation: Optional[str] = None
    chemin_pdf: Optional[str] = None

    # Métadonnées
    id_reception: Optional[str] = None
    erreurs: List[str] = Field(default_factory=list)
    etape_courante: Optional[str] = None
