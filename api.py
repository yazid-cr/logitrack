"""
Backend FastAPI pour LogiTrack.
Lance avec : uvicorn api:app --reload --port 8000
"""
import os
import json
import uuid
import base64
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="LogiTrack API",
    description="API de vérification des bons de livraison",
    version="1.0.0"
)

# CORS pour React (localhost:3000 et localhost:5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Schémas ───────────────────────────────────────────────────
class AnalyseTextRequest(BaseModel):
    contenu_bl: str
    contenu_bc: str
    id_reception: Optional[str] = None


class AnalyseResponse(BaseModel):
    id_reception: str
    bon_livraison: dict
    bon_commande: dict
    ecarts: list
    dommages: list
    decision: dict
    email_reclamation: Optional[str] = None
    chemin_pdf: Optional[str] = None
    erreurs: list = []


# ── Routes ────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "LogiTrack API v1.0", "status": "running"}


@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.post("/analyse/texte", response_model=AnalyseResponse)
def analyser_texte(body: AnalyseTextRequest):
    """Analyse BL + BC depuis du texte brut."""
    from graph.workflow import executer_workflow

    id_rec = body.id_reception or f"REC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    os.makedirs("data/historique", exist_ok=True)

    try:
        etat = executer_workflow(
            contenu_bl=body.contenu_bl,
            contenu_bc=body.contenu_bc,
            photos_base64=[],
            noms_photos=[],
            id_reception=id_rec
        )
        return AnalyseResponse(
            id_reception=id_rec,
            bon_livraison=etat.get("bon_livraison") or {},
            bon_commande=etat.get("bon_commande") or {},
            ecarts=etat.get("ecarts") or [],
            dommages=etat.get("dommages") or [],
            decision=etat.get("decision") or {},
            email_reclamation=etat.get("email_reclamation"),
            chemin_pdf=etat.get("chemin_pdf"),
            erreurs=etat.get("erreurs") or []
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyse/fichiers", response_model=AnalyseResponse)
async def analyser_fichiers(
    contenu_bl: str = Form(""),
    contenu_bc: str = Form(""),
    fichier_bl: Optional[UploadFile] = File(None),
    fichier_bc: Optional[UploadFile] = File(None),
    photos: Optional[List[UploadFile]] = File(None),
):
    """Analyse BL + BC depuis fichiers PDF/image + photos de colis."""
    from graph.workflow import executer_workflow
    from utils.image_utils import image_bytes_to_base64, preprocesser_image, extraire_texte_pdf

    id_rec = f"REC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    os.makedirs("data/historique", exist_ok=True)
    os.makedirs("data/tmp", exist_ok=True)

    # Extraire texte BL
    bl_texte = contenu_bl
    if fichier_bl and fichier_bl.filename:
        raw = await fichier_bl.read()
        if fichier_bl.content_type == "application/pdf":
            tmp = f"data/tmp/bl_{id_rec}.pdf"
            with open(tmp, "wb") as f:
                f.write(raw)
            bl_texte = extraire_texte_pdf(tmp)
            os.remove(tmp)

    # Extraire texte BC
    bc_texte = contenu_bc
    if fichier_bc and fichier_bc.filename:
        raw = await fichier_bc.read()
        if fichier_bc.content_type == "application/pdf":
            tmp = f"data/tmp/bc_{id_rec}.pdf"
            with open(tmp, "wb") as f:
                f.write(raw)
            bc_texte = extraire_texte_pdf(tmp)
            os.remove(tmp)

    # Préparer photos
    photos_b64, noms_photos = [], []
    if photos:
        for photo in photos:
            if photo and photo.filename:
                raw = await photo.read()
                try:
                    traite = preprocesser_image(raw)
                    photos_b64.append(image_bytes_to_base64(traite))
                    noms_photos.append(photo.filename)
                except Exception:
                    pass

    if not bl_texte and not bc_texte:
        raise HTTPException(status_code=400, detail="Fournir au moins un document BL ou BC.")

    try:
        etat = executer_workflow(
            contenu_bl=bl_texte,
            contenu_bc=bc_texte,
            photos_base64=photos_b64,
            noms_photos=noms_photos,
            id_reception=id_rec
        )
        return AnalyseResponse(
            id_reception=id_rec,
            bon_livraison=etat.get("bon_livraison") or {},
            bon_commande=etat.get("bon_commande") or {},
            ecarts=etat.get("ecarts") or [],
            dommages=etat.get("dommages") or [],
            decision=etat.get("decision") or {},
            email_reclamation=etat.get("email_reclamation"),
            chemin_pdf=etat.get("chemin_pdf"),
            erreurs=etat.get("erreurs") or []
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/historique")
def get_historique():
    """Retourne la liste des réceptions passées."""
    historique_dir = "data/historique"
    os.makedirs(historique_dir, exist_ok=True)
    fichiers = sorted(
        [f for f in os.listdir(historique_dir) if f.endswith(".json")],
        reverse=True
    )
    resultats = []
    for f in fichiers[:50]:
        try:
            with open(os.path.join(historique_dir, f), "r", encoding="utf-8") as fp:
                data = json.load(fp)
            resultats.append({
                "id_reception":  data.get("id_reception", f.replace(".json", "")),
                "date":          data.get("date_traitement", "")[:10],
                "decision":      data.get("decision", {}).get("decision", "N/A"),
                "nb_ecarts":     len(data.get("ecarts", [])),
                "nb_dommages":   len([d for d in data.get("dommages", []) if d.get("gravite") != "aucun"]),
                "bl_numero":     data.get("bon_livraison", {}).get("numero", "N/A"),
                "fournisseur":   data.get("bon_livraison", {}).get("fournisseur", "N/A"),
                "has_pdf":       bool(data.get("chemin_pdf") and os.path.exists(data.get("chemin_pdf", ""))),
            })
        except Exception:
            pass
    return resultats


@app.get("/historique/{id_reception}")
def get_reception(id_reception: str):
    """Retourne le détail d'une réception."""
    chemin = f"data/historique/{id_reception}.json"
    if not os.path.exists(chemin):
        raise HTTPException(status_code=404, detail="Réception non trouvée.")
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/historique/{id_reception}/pdf")
def telecharger_pdf(id_reception: str):
    """Télécharge le constat PDF d'une réception."""
    chemin_json = f"data/historique/{id_reception}.json"
    if not os.path.exists(chemin_json):
        raise HTTPException(status_code=404, detail="Réception non trouvée.")
    with open(chemin_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    chemin_pdf = data.get("chemin_pdf")
    if not chemin_pdf or not os.path.exists(chemin_pdf):
        raise HTTPException(status_code=404, detail="PDF non disponible.")
    return FileResponse(
        chemin_pdf,
        media_type="application/pdf",
        filename=f"constat_{id_reception}.pdf"
    )


@app.get("/demo")
def get_demo_data():
    """Retourne les données de démonstration."""
    return {
        "bl": """BON DE LIVRAISON : BL-2026-0412
Date : 2026-11-15
Fournisseur : ACME Fournitures SA
Transporteur : TransExpress
Destinataire : Entrepôt Central Lyon

Référence    Désignation              Qté    Unité
A-1032       Carton d'emballage XL    45     pièce
B-2051       Ruban adhésif 50mm       100    rouleau
C-3002       Film étirable 500m       20     bobine
F-9999       Colle industrielle 1L    5      flacon

Poids total : 320 kg  |  Colis : 8
Observations : Livraison partielle""",
        "bc": """BON DE COMMANDE : BC-2026-1105
Date : 2026-11-10
Fournisseur : ACME Fournitures SA
Destinataire : Entrepôt Central Lyon

Référence    Désignation              Qté    Unité
A-1032       Carton d'emballage XL    50     pièce
B-2051       Ruban adhésif 50mm       100    rouleau
C-3002       Film étirable 500m       20     bobine
D-4010       Palettes bois 120x80     10     pièce
E-5021       Mousse de calage 2cm     30     feuille"""
    }
