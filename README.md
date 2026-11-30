# LogiTrack 📦

**Assistant multimodal et agentique de vérification des bons de livraison et de détection des colis endommagés**

---

## Présentation

LogiTrack automatise le contrôle de réception des livraisons grâce à un système multi-agents qui :

- Lit des bons de livraison et de commande (PDF, image, texte)
- Analyse des photos de colis pour détecter les dommages
- Rapproche les documents et identifie les écarts (quantités, références)
- Recommande une décision (*accepter / sous réserve / refuser*) avec citations des règles applicables
- Génère un constat de réception en PDF et un brouillon d'email de réclamation

---

## Architecture des agents

```
┌─────────────────────────────────────────────────────┐
│                 Interface Streamlit                  │
│          (dépôt fichiers + consultation)             │
└──────────────────────┬──────────────────────────────┘
                       │
           ┌───────────▼───────────┐
           │   Agent Extraction    │  ← PDF / image / texte
           │   (OCR + LLM)        │  → JSON structuré BL + BC
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │  Agent Inspection     │  ← Photos base64
           │  Visuelle (VLM)       │  → Dommages + gravité
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │  Agent Rapprochement  │  ← JSON BL + BC
           │  (BL / BC)            │  → Liste des écarts
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │   Agent RAG           │  ← Écarts + dommages
           │   Conformité          │  → Décision + règles citées
           └───────────┬───────────┘
                       │
           ┌───────────▼───────────┐
           │   Agent Rapport       │  → PDF constat
           │   (PDF + Email)       │  → Brouillon email
           └───────────────────────┘
```

---

## Installation

### Prérequis

- Python 3.11+
- Clé API OpenAI (GPT-4o)
- Tesseract OCR *(optionnel, pour les images scannées)*

### Étapes

```bash
# 1. Cloner le dépôt
git clone https://github.com/votre-org/logitrack.git
cd logitrack

# 2. Créer un environnement virtuel
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / Mac

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer les variables d'environnement
copy .env.example .env
# Éditer .env et ajouter votre OPENAI_API_KEY
```

### Lancement

```bash
streamlit run app.py
```

L'application s'ouvre à `http://localhost:8501`

---

## Utilisation

### 1 — Nouvelle réception
1. Déposer le **bon de livraison** (PDF ou texte)
2. Déposer le **bon de commande** (PDF ou texte)
3. Ajouter les **photos des colis** (optionnel)
4. Cliquer sur **Lancer l'analyse**

### 2 — Consulter les résultats
| Onglet | Contenu |
|--------|---------|
| 🎯 Décision | Accepter / Sous réserve / Refuser + justification |
| 📋 Documents | Données extraites du BL et du BC |
| ⚠️ Écarts | Différences quantités / références |
| 📸 Dommages | État des colis photo par photo |
| 📧 Réclamation | Brouillon d'email si nécessaire |

### 3 — Télécharger le constat PDF
Disponible en un clic depuis la page Résultats.

### 4 — Mode Démo
Testez sans documents réels depuis l'onglet **🧪 Démo**.

---

## Configuration

Copiez `.env.example` → `.env` et renseignez vos valeurs :

| Variable | Description | Défaut |
|----------|-------------|--------|
| `OPENAI_API_KEY` | Clé API OpenAI | **requis** |
| `MODEL_NAME` | Modèle LLM | `gpt-4o` |
| `VISION_MODEL` | Modèle vision | `gpt-4o` |
| `EMBEDDING_MODEL` | Modèle embeddings | `text-embedding-3-small` |
| `CHROMA_PERSIST_DIR` | Répertoire ChromaDB | `./chroma_db` |
| `TEMPERATURE` | Température LLM | `0.1` |

---

## Structure du projet

```
logitrack/
├── app.py                        # Interface Streamlit
├── config.py                     # Variables de configuration
├── requirements.txt              # Dépendances Python
├── .env.example                  # Modèle de configuration
│
├── agents/
│   ├── extraction_agent.py       # OCR + extraction structurée (LLM)
│   ├── rapprochement_agent.py    # Comparaison BL / BC
│   ├── inspection_agent.py       # Détection dommages (VLM)
│   ├── rag_agent.py              # Conformité avec base de règles (RAG)
│   └── rapport_agent.py          # Génération PDF + brouillon email
│
├── graph/
│   └── workflow.py               # Orchestration LangGraph
│
├── rag/
│   ├── knowledge_base.py         # Indexation et recherche ChromaDB
│   └── rules/
│       └── conditions_transport.md  # Base de règles transport
│
├── utils/
│   ├── schemas.py                # Modèles Pydantic
│   ├── pdf_generator.py          # Génération PDF ReportLab
│   └── image_utils.py            # Prétraitement images + OCR
│
├── data/
│   ├── test/
│   │   ├── bons_livraison/       # BL de test (.txt / .pdf)
│   │   ├── bons_commande/        # BC de test (.txt / .pdf)
│   │   └── photos_colis/         # Photos de test
│   └── historique/               # Rapports JSON + PDF générés
│
└── tests/
    └── test_agents.py            # Tests unitaires (pytest)
```

---

## Stack technique

| Couche | Technologie |
|--------|-------------|
| Orchestration agents | LangGraph |
| LLM & Vision | GPT-4o (OpenAI) |
| RAG vectorstore | ChromaDB + OpenAI Embeddings |
| Interface web | Streamlit |
| Génération PDF | ReportLab |
| Traitement images | Pillow + OpenCV |
| Extraction PDF | PyPDF |
| OCR (optionnel) | Tesseract |
| Validation données | Pydantic v2 |
| Langage | Python 3.11+ |

---

## Tests

```bash
# Lancer les tests unitaires
pytest tests/ -v

# Lancer un test spécifique
pytest tests/test_agents.py::test_bon_document_validation -v
```

---

## Critères de performance (cibles du cahier des charges)

| Indicateur | Cible |
|------------|-------|
| Exactitude extraction des champs | ≥ 90 % |
| Détection des écarts de quantité | ≥ 90 % |
| Détection des colis endommagés (rappel) | ≥ 80 % |
| Décisions conformes aux règles | ≥ 85 % |
| Temps de traitement par réception | < 60 s |

---

## Contribuer

1. Forkez le dépôt
2. Créez une branche (`git checkout -b feature/ma-fonctionnalite`)
3. Committez (`git commit -m "feat: description"`)
4. Pushez (`git push origin feature/ma-fonctionnalite`)
5. Ouvrez une Pull Request

---

## Licence

MIT — voir `LICENSE`
