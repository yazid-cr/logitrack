# LogiTrack 📦

**Assistant multimodal et agentique de vérification des bons de livraison et de détection des colis endommagés**

> Module : IA Générative Multimodale et Agentique

---

## Présentation

LogiTrack automatise le contrôle de réception des livraisons grâce à un système multi-agents qui :

- Lit des bons de livraison et de commande (PDF, image, texte collé)
- Analyse des photos de colis pour détecter les dommages
- Rapproche les documents et identifie les écarts (quantités, références)
- Recommande une décision (*accepter / sous réserve / refuser*) avec citations des règles
- Génère un constat de réception en PDF et un brouillon d'email de réclamation

---

## Architecture des agents

```
┌─────────────────────────────────────────────────────┐
│              Interface Streamlit                    │
│    (dépôt fichiers / texte / photos + résultats)    │
└──────────────────────┬──────────────────────────────┘
                       │
           ┌───────────▼───────────┐
           │   Agent Extraction    │  ← PDF / image / texte
           │   (LLM Groq)          │  → JSON structuré BL + BC
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │  Agent Inspection     │  ← Photos base64
           │  Visuelle (VLM Groq)  │  → Dommages + gravité
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │  Agent Rapprochement  │  ← JSON BL + BC
           │                       │  → Liste des écarts
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │   Agent RAG           │  ← Écarts + dommages
           │   Conformité          │  → Décision + règles citées
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │   Agent Rapport       │  → PDF constat (ReportLab)
           │   (PDF + Email)       │  → Brouillon email réclamation
           └───────────────────────┘
```

---

## Stack technique

| Couche | Technologie |
|--------|-------------|
| Orchestration agents | LangGraph |
| LLM texte | Groq — `openai/gpt-oss-120b` |
| LLM vision | Groq — `qwen/qwen3.8-27b` |
| RAG | Recherche par mots-clés (sans base vectorielle) |
| **Interface web** | **React (Vite) + React Router** |
| **API backend** | **FastAPI + Uvicorn** |
| Génération PDF | ReportLab |
| Extraction PDF | PyPDF |
| Validation données | Pydantic v2 |
| Langage backend | Python 3.11+ |
| Langage frontend | JavaScript (JSX) |

---

## Installation

### Prérequis

- Python 3.11+
- Node.js 18+
- Clé API **Groq** gratuite → [https://console.groq.com](https://console.groq.com)

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/yazid-cr/logitrack.git
cd logitrack

# 2. Environnement Python
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / Mac

# 3. Dépendances Python
pip install -r requirements.txt

# 4. Configuration
copy .env.example .env
# Ouvrir .env et renseigner GROQ_API_KEY

# 5. Dépendances frontend
cd frontend && npm install && cd ..
```

### Lancement

**Terminal 1 — Backend FastAPI :**
```bash
python -m uvicorn api:app --reload --port 8000
```

**Terminal 2 — Frontend React :**
```bash
cd frontend
npm run dev
```

| Service | URL |
|---------|-----|
| **Interface React** | http://localhost:5173 |
| **API FastAPI** | http://localhost:8000 |
| **Docs API** | http://localhost:8000/docs |

---

## Configuration `.env`

```env
GROQ_API_KEY=gsk_...            # Clé API Groq (obligatoire)
OPENAI_API_KEY=sk-...           # Clé API OpenAI (optionnel, si LLM_PROVIDER=openai)
LLM_PROVIDER=groq               # "groq" ou "openai"
MODEL_NAME=openai/gpt-oss-120b  # Modèle LLM texte
VISION_MODEL=qwen/qwen3.8-27b   # Modèle vision pour les photos
MAX_TOKENS=4096                 # Longueur max des réponses
TEMPERATURE=0.1                 # Factuel et déterministe
CHROMA_PERSIST_DIR=./chroma_db  # Répertoire ChromaDB (non utilisé actuellement)
```

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Clé API Groq — gratuite sur [console.groq.com](https://console.groq.com) |
| `LLM_PROVIDER` | `groq` (défaut, gratuit) ou `openai` (payant) |
| `MODEL_NAME` | Modèle pour l'extraction, le rapprochement, la décision et l'email |
| `VISION_MODEL` | Modèle pour l'analyse des photos de colis |
| `TEMPERATURE` | `0.1` = réponses stables et factuelles (recommandé) |

---

## Utilisation

### 1 — Nouvelle réception
1. Coller le texte du **bon de livraison** à gauche
2. Coller le texte du **bon de commande** à droite
3. Ajouter des **photos des colis** (optionnel)
4. Cliquer **🚀 Lancer l'analyse**

### 2 — Résultats (affichés directement)

| Onglet | Contenu |
|--------|---------|
| 🎯 Décision | Accepter / Sous réserve / Refuser + justification + règles |
| 📋 Documents | JSON extrait du BL et du BC |
| ⚠️ Écarts | Différences quantités / références manquantes / inconnues |
| 📸 Dommages | État des colis photo par photo avec gravité |
| 📧 Réclamation | Brouillon d'email de réclamation au transporteur |

### 3 — Télécharger le constat PDF
Bouton de téléchargement direct sous les résultats.

### 4 — Mode Démo
Testez sans documents réels depuis **🧪 Démo** — BL/BC de test intégrés avec écarts volontaires.

### 5 — Historique
Consultez toutes les réceptions passées dans **📚 Historique** avec accès aux PDF.

---

## Exemples de test

### Exemple — Livraison avec écarts (⚠️ Sous réserve attendu)

**BL :**
```
BON DE LIVRAISON : BL-2026-0412
Date : 2026-11-15 | Fournisseur : ACME Fournitures SA | Transporteur : TransExpress
A-1032  Carton XL      45  pièce
B-2051  Ruban 50mm    100  rouleau
F-9999  Colle 1L        5  flacon
Poids : 320kg | Colis : 8
```

**BC :**
```
BON DE COMMANDE : BC-2026-1105
Date : 2026-11-10 | Fournisseur : ACME Fournitures SA
A-1032  Carton XL      50  pièce
B-2051  Ruban 50mm    100  rouleau
D-4010  Palettes bois  10  pièce
```

**Résultat :** A-1032 manquant · D-4010 absent · F-9999 non commandé → Accepté sous réserve

---

## Structure du projet

```
logitrack/
├── api.py                        # Backend FastAPI (endpoints REST)
├── app.py                        # Interface Streamlit (legacy)
├── config.py                     # Variables de configuration
├── requirements.txt              # Dépendances Python
├── .env.example                  # Template de configuration
├── generate_roadmap.py           # Génération PDF feuille de route
│
├── frontend/                     # Application React (Vite)
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── main.jsx              # Point d'entrée React
│       ├── App.jsx               # Layout + navigation React Router
│       ├── App.css               # Styles globaux
│       ├── api.js                # Client Axios vers FastAPI
│       └── pages/
│           ├── Nouvelle.jsx      # Page nouvelle réception
│           ├── Resultats.jsx     # Page résultats (5 onglets)
│           ├── Historique.jsx    # Page historique
│           └── Demo.jsx          # Page démo
│
├── agents/
│   ├── extraction_agent.py       # Extraction BL/BC → JSON (LLM Groq)
│   ├── rapprochement_agent.py    # Comparaison BL/BC → écarts
│   ├── inspection_agent.py       # Détection dommages photos (VLM Groq)
│   ├── rag_agent.py              # Décision + règles citées (RAG)
│   └── rapport_agent.py          # PDF constat + brouillon email
│
├── graph/
│   └── workflow.py               # Orchestration LangGraph
│
├── rag/
│   ├── knowledge_base.py         # Recherche par mots-clés
│   └── rules/
│       └── conditions_transport.md
│
├── utils/
│   ├── schemas.py                # Modèles Pydantic
│   ├── pdf_generator.py          # Constat PDF ReportLab
│   ├── image_utils.py            # Prétraitement images
│   └── llm_factory.py            # Factory Groq / OpenAI
│
├── data/
│   ├── test/                     # BL et BC de test
│   └── historique/               # Réceptions traitées (JSON + PDF)
│
└── tests/
    └── test_agents.py            # Tests unitaires (pytest)
```
│   └── rapport_agent.py          # PDF constat + brouillon email
│
├── graph/
│   └── workflow.py               # Orchestration LangGraph
│
├── rag/
│   ├── knowledge_base.py         # Recherche par mots-clés
│   └── rules/
│       └── conditions_transport.md  # 8 articles de règles transport
│
├── utils/
│   ├── schemas.py                # Modèles Pydantic (BonDocument, Ecart, Dommage…)
│   ├── pdf_generator.py          # Constat PDF ReportLab
│   ├── image_utils.py            # Prétraitement images + extraction PDF
│   └── llm_factory.py            # Factory Groq / OpenAI
│
├── data/
│   ├── test/                     # BL et BC de test
│   └── historique/               # Réceptions traitées (JSON + PDF)
│
└── tests/
    └── test_agents.py            # Tests unitaires (pytest)
```

---

## Critères de performance

| Indicateur | Cible |
|------------|-------|
| Exactitude extraction BL/BC | ≥ 90 % |
| Détection des écarts | ≥ 90 % |
| Détection colis endommagés | ≥ 80 % |
| Décisions conformes aux règles | ≥ 85 % |
| Temps de traitement | < 60 s |

---

## Tests

```bash
pytest tests/ -v
```

---

## Générer la feuille de route PDF

```bash
python generate_roadmap.py
```

Le PDF est généré dans `data/feuille_de_route_logitrack.pdf`.

---

## Dépôt GitHub

👉 [https://github.com/yazid-cr/logitrack](https://github.com/yazid-cr/logitrack)

---

## Licence

MIT
