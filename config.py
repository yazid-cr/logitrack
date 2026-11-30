import os
from dotenv import load_dotenv

load_dotenv()

# Fournisseur LLM : "groq" ou "openai"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

# Clés API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "")

# Modèles selon fournisseur
if LLM_PROVIDER == "groq":
    MODEL_NAME   = os.getenv("MODEL_NAME",   "llama-3.3-70b-versatile")
    VISION_MODEL = os.getenv("VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")
else:
    MODEL_NAME   = os.getenv("MODEL_NAME",   "gpt-4o")
    VISION_MODEL = os.getenv("VISION_MODEL", "gpt-4o")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

# Répertoires
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
DATA_DIR       = "./data"
HISTORIQUE_DIR = "./data/historique"
RULES_DIR      = "./rag/rules"

# Paramètres LLM
MAX_TOKENS  = int(os.getenv("MAX_TOKENS",  "4096"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))

# Niveaux de gravité
GRAVITY_LEVELS = {"aucun": 0, "mineur": 1, "majeur": 2, "critique": 3}

# Décisions possibles
DECISIONS = ["accepter", "accepter_sous_reserve", "refuser"]
