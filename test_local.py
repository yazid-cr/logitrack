"""
Script de test local — simule une analyse complète SANS clé API OpenAI.
Lance avec : python test_local.py
"""
import sys, os, json
from datetime import datetime

sys.path.insert(0, '.')

print("=" * 60)
print("  LOGITRACK — Test local (sans API)")
print("=" * 60)

# ── 1. Données de test ────────────────────────────────────────
BL_TEXTE = """
BON DE LIVRAISON : BL-2026-0412
Date : 2026-11-15
Fournisseur : ACME Fournitures SA
Transporteur : TransExpress
Destinataire : Entrepôt Central Lyon

Référence    Désignation              Qté    Unité
A-1032       Carton d'emballage XL    45     pièce
B-2051       Ruban adhésif 50mm       100    rouleau
C-3002       Film étirable            20     bobine

Poids total : 320 kg  |  Nombre de colis : 8
Observations : Livraison partielle
"""

BC_TEXTE = """
BON DE COMMANDE : BC-2026-1105
Date : 2026-11-10
Fournisseur : ACME Fournitures SA

Référence    Désignation              Qté    Unité
A-1032       Carton d'emballage XL    50     pièce
B-2051       Ruban adhésif 50mm       100    rouleau
C-3002       Film étirable            20     bobine
D-4010       Palettes bois 120x80     10     pièce
"""

# ── 2. Données mockées (simulent les réponses LLM) ───────────
BON_LIVRAISON_MOCK = {
    "numero": "BL-2026-0412",
    "date": "2026-11-15",
    "fournisseur": "ACME Fournitures SA",
    "transporteur": "TransExpress",
    "destinataire": "Entrepôt Central Lyon",
    "lignes": [
        {"reference": "A-1032", "designation": "Carton d'emballage XL", "quantite": 45, "unite": "pièce", "poids": None},
        {"reference": "B-2051", "designation": "Ruban adhésif 50mm", "quantite": 100, "unite": "rouleau", "poids": None},
        {"reference": "C-3002", "designation": "Film étirable", "quantite": 20, "unite": "bobine", "poids": None},
    ],
    "poids_total": 320.0,
    "nb_colis": 8,
    "observations": "Livraison partielle"
}

BON_COMMANDE_MOCK = {
    "numero": "BC-2026-1105",
    "date": "2026-11-10",
    "fournisseur": "ACME Fournitures SA",
    "transporteur": None,
    "destinataire": "Entrepôt Central Lyon",
    "lignes": [
        {"reference": "A-1032", "designation": "Carton d'emballage XL", "quantite": 50, "unite": "pièce", "poids": None},
        {"reference": "B-2051", "designation": "Ruban adhésif 50mm", "quantite": 100, "unite": "rouleau", "poids": None},
        {"reference": "C-3002", "designation": "Film étirable", "quantite": 20, "unite": "bobine", "poids": None},
        {"reference": "D-4010", "designation": "Palettes bois 120x80", "quantite": 10, "unite": "pièce", "poids": None},
    ],
    "poids_total": None,
    "nb_colis": None,
    "observations": None
}

ECARTS_MOCK = [
    {
        "reference": "A-1032",
        "type_ecart": "quantite_manquante",
        "valeur_commande": 50,
        "valeur_recue": 45,
        "description": "5 cartons manquants sur les 50 commandés"
    },
    {
        "reference": "D-4010",
        "type_ecart": "reference_absente",
        "valeur_commande": 10,
        "valeur_recue": 0,
        "description": "Article commandé (Palettes bois) totalement absent de la livraison"
    }
]

DOMMAGES_MOCK = []  # Pas de photos dans ce test

DECISION_MOCK = {
    "decision": "accepter_sous_reserve",
    "justification": (
        "La livraison présente 2 écarts : un manquant de 5 unités A-1032 et l'absence "
        "totale de la référence D-4010 (10 palettes). Conformément à l'article 5 des "
        "conditions de transport, ces manquants doivent être signalés sur le BL et feront "
        "l'objet d'une réclamation dans les 10 jours ouvrés."
    ),
    "regles_citees": [
        "Art. 5 – Manquants : réclamation dans les 10 jours ouvrés avec BL signé sous réserve",
        "Art. 2 – Réserves : noter précisément les manquants sur le bon de livraison",
        "Art. 7 – Responsabilité du transporteur présumée sauf force majeure"
    ],
    "reserves": [
        "Manquant : 5 unités réf. A-1032 (reçu 45 / commandé 50)",
        "Article absent : réf. D-4010 – 10 palettes non livrées"
    ],
    "urgence_reclamation": True,
    "delai_reclamation": "10 jours ouvrés"
}

EMAIL_MOCK = """De : reception@entrepot-lyon.fr
À : litiges@transexpress.fr
Objet : Réclamation – Bon de livraison BL-2026-0412 – Manquants constatés

Madame, Monsieur,

Nous accusons réception ce jour 15/11/2026 de votre livraison référencée BL-2026-0412,
correspondant à notre bon de commande BC-2026-1105.

Lors du contrôle de réception, nous avons constaté les anomalies suivantes :

1. MANQUANT – Réf. A-1032 (Carton d'emballage XL)
   Quantité commandée : 50 pièces | Quantité reçue : 45 pièces
   Écart : 5 unités manquantes

2. ARTICLE ABSENT – Réf. D-4010 (Palettes bois 120x80 cm)
   Quantité commandée : 10 pièces | Quantité reçue : 0
   Ces articles n'ont pas été livrés.

Ces réserves ont été dûment notées sur le bon de livraison signé par votre chauffeur.

En conséquence, nous vous demandons de bien vouloir :
- Procéder à la livraison complémentaire des articles manquants dans les meilleurs délais
- Ou procéder au remboursement correspondant

Nous vous rappelons que, conformément aux conditions générales de transport,
toute réclamation doit être traitée dans un délai de 30 jours à compter de la présente.

Dans l'attente de votre retour, nous restons à votre disposition.

Cordialement,
Service Réception – Entrepôt Central Lyon
Tél : +33 4 XX XX XX XX
"""

# ── 3. Exécution du pipeline mocké ───────────────────────────
print("\n[1/5] ✅ Extraction BL...")
print(f"      → BL n°{BON_LIVRAISON_MOCK['numero']} | {len(BON_LIVRAISON_MOCK['lignes'])} lignes")

print("[2/5] ✅ Extraction BC...")
print(f"      → BC n°{BON_COMMANDE_MOCK['numero']} | {len(BON_COMMANDE_MOCK['lignes'])} lignes")

print("[3/5] ✅ Inspection visuelle...")
print("      → Aucune photo fournie — dommages : 0")

print("[4/5] ✅ Rapprochement BL/BC...")
print(f"      → {len(ECARTS_MOCK)} écart(s) détecté(s)")
for e in ECARTS_MOCK:
    print(f"         • {e['reference']} : {e['type_ecart']} ({e['description'][:50]}...)")

print("[5/5] ✅ Décision RAG...")
print(f"      → Décision : {DECISION_MOCK['decision'].upper()}")
print(f"      → Règles citées : {len(DECISION_MOCK['regles_citees'])}")

# ── 4. Génération du PDF ──────────────────────────────────────
print("\n📄 Génération du constat PDF...")
from utils.pdf_generator import generer_pdf_constat

id_reception = f"TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
rapport_data = {
    "id_reception": id_reception,
    "date_traitement": datetime.now().isoformat(),
    "bon_livraison": BON_LIVRAISON_MOCK,
    "bon_commande": BON_COMMANDE_MOCK,
    "ecarts": ECARTS_MOCK,
    "dommages": DOMMAGES_MOCK,
    "decision": DECISION_MOCK,
    "email_reclamation": EMAIL_MOCK,
}

os.makedirs("data/historique", exist_ok=True)
chemin_pdf = generer_pdf_constat(rapport_data)
print(f"   ✅ PDF généré : {chemin_pdf}")

# ── 5. Sauvegarde JSON ────────────────────────────────────────
chemin_json = f"data/historique/{id_reception}.json"
with open(chemin_json, "w", encoding="utf-8") as f:
    json.dump(rapport_data, f, ensure_ascii=False, indent=2)
print(f"   ✅ JSON sauvegardé : {chemin_json}")

# ── 6. Résumé ────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  RÉSULTAT FINAL")
print("=" * 60)
print(f"  Réception    : {id_reception}")
print(f"  BL           : {BON_LIVRAISON_MOCK['numero']}")
print(f"  Fournisseur  : {BON_LIVRAISON_MOCK['fournisseur']}")
print(f"  Écarts       : {len(ECARTS_MOCK)}")
print(f"  Dommages     : {len(DOMMAGES_MOCK)}")
print(f"  Décision     : {DECISION_MOCK['decision'].upper()}")
print(f"  PDF          : {chemin_pdf}")
print("=" * 60)
print("\n✅ Test réussi — ouvrez le PDF pour voir le constat généré.")
print(f"   Commande : start {chemin_pdf}")
