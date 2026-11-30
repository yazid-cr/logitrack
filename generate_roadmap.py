"""
Génère la feuille de route du projet LogiTrack en PDF.
Lance avec : python generate_roadmap.py
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.platypus import PageBreak
from reportlab.lib.colors import HexColor

# ── Couleurs ──────────────────────────────────────────────────
BLEU        = HexColor("#1E3A5F")
BLEU_MED    = HexColor("#2E86AB")
BLEU_CLAIR  = HexColor("#D6E8F7")
BLEU_PALE   = HexColor("#EEF5FB")
ORANGE      = HexColor("#E67E22")
ORANGE_PALE = HexColor("#FEF0E3")
VERT        = HexColor("#27AE60")
VERT_PALE   = HexColor("#E8F8EF")
ROUGE       = HexColor("#C0392B")
GRIS        = HexColor("#7F8C8D")
GRIS_CLAIR  = HexColor("#F2F3F4")
BLANC       = colors.white

W, H = A4


def build_pdf(chemin: str):
    doc = SimpleDocTemplate(
        chemin, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # ── Styles personnalisés ──────────────────────────────────
    s_titre = ParagraphStyle("Titre", fontSize=22, textColor=BLANC,
                             fontName="Helvetica-Bold", alignment=TA_CENTER,
                             spaceAfter=4)
    s_sous_titre = ParagraphStyle("SousTitre", fontSize=12, textColor=BLANC,
                                  fontName="Helvetica", alignment=TA_CENTER,
                                  spaceAfter=2)
    s_auteur = ParagraphStyle("Auteur", fontSize=10, textColor=HexColor("#B0C8E0"),
                              fontName="Helvetica-Oblique", alignment=TA_CENTER)

    s_h1 = ParagraphStyle("H1", fontSize=14, textColor=BLEU,
                           fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=4,
                           borderPad=0)
    s_h2 = ParagraphStyle("H2", fontSize=11, textColor=BLEU_MED,
                           fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=3,
                           leftIndent=0)
    s_body = ParagraphStyle("Body", fontSize=9, fontName="Helvetica",
                            leading=14, spaceAfter=3, alignment=TA_JUSTIFY)
    s_bullet = ParagraphStyle("Bullet", fontSize=9, fontName="Helvetica",
                               leading=13, spaceAfter=2, leftIndent=12,
                               firstLineIndent=-12)
    s_caption = ParagraphStyle("Caption", fontSize=8, textColor=GRIS,
                                fontName="Helvetica-Oblique", alignment=TA_CENTER)
    s_contrainte = ParagraphStyle("Contrainte", fontSize=9, fontName="Helvetica",
                                   leading=13, spaceAfter=2, leftIndent=14,
                                   firstLineIndent=-14, textColor=HexColor("#4A235A"))

    story = []

    # ══════════════════════════════════════════════════════════
    # BANNIÈRE TITRE
    # ══════════════════════════════════════════════════════════
    banner_data = [[
        Paragraph("LogiTrack", s_titre),
    ]]
    banner = Table(banner_data, colWidths=[17*cm])
    banner.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), BLEU),
        ("PADDING",      (0,0), (-1,-1), 14),
        ("ROUNDEDCORNERS", [8]),
    ]))
    story.append(banner)
    story.append(Spacer(1, 0.3*cm))

    sub_data = [[
        Paragraph("Assistant multimodal et agentique de vérification des bons de livraison<br/>et de détection des colis endommagés", s_sous_titre),
    ]]
    sub = Table(sub_data, colWidths=[17*cm])
    sub.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), BLEU_MED),
        ("PADDING",    (0,0), (-1,-1), 8),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(sub)
    story.append(Spacer(1, 0.2*cm))

    story.append(Paragraph("Feuille de route du projet", ParagraphStyle(
        "FDR", fontSize=11, textColor=BLEU, fontName="Helvetica-Bold",
        alignment=TA_CENTER, spaceBefore=4, spaceAfter=2)))
    story.append(Paragraph("Module : IA Générative Multimodale et Agentique", ParagraphStyle(
        "Mod", fontSize=9, textColor=GRIS, fontName="Helvetica-Oblique",
        alignment=TA_CENTER, spaceAfter=8)))

    story.append(HRFlowable(width="100%", thickness=1.5, color=BLEU_MED))
    story.append(Spacer(1, 0.4*cm))

    # ══════════════════════════════════════════════════════════
    # OBJECTIF GÉNÉRAL
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("Objectif général", s_h1))
    story.append(Paragraph(
        "Construire un système multi-agents capable d'automatiser le contrôle de réception "
        "des livraisons en entreprise. LogiTrack lit des documents (PDF, scans), analyse des "
        "photographies de colis, détecte les écarts entre bons de livraison et bons de commande, "
        "recommande une décision argumentée citant les règles applicables, puis génère un "
        "constat de réception en PDF et un brouillon d'email de réclamation. "
        "Le système ne remplace pas le réceptionnaire habilité et toute décision finale "
        "reste soumise à validation humaine.", s_body))
    story.append(Spacer(1, 0.3*cm))

    # ══════════════════════════════════════════════════════════
    # SYNTHÈSE DU PLANNING
    # ══════════════════════════════════════════════════════════
    story.append(Paragraph("Synthèse du planning", s_h1))

    planning_header = [
        Paragraph("<b>Étape</b>", ParagraphStyle("TH", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC)),
        Paragraph("<b>Période</b>", ParagraphStyle("TH", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC)),
        Paragraph("<b>Version livrée</b>", ParagraphStyle("TH", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC)),
    ]
    planning_rows = [
        planning_header,
        [Paragraph("1. Socle documentaire et agents d'extraction", s_body),
         Paragraph("Semaine 1", s_body),
         Paragraph("V1 — Extraction BL/BC + Rapprochement", s_body)],
        [Paragraph("2. Inspection visuelle et RAG de conformité", s_body),
         Paragraph("Semaines 2–3", s_body),
         Paragraph("V2 — Détection dommages + Décision argumentée", s_body)],
        [Paragraph("3. Orchestration agentique et génération de rapports", s_body),
         Paragraph("Semaine 4", s_body),
         Paragraph("V3 — Workflow LangGraph + PDF + Email", s_body)],
        [Paragraph("4. Interface, sécurité et déploiement", s_body),
         Paragraph("Semaines 5–6", s_body),
         Paragraph("V4 — Solution complète déployée", s_body)],
    ]

    t_planning = Table(planning_rows, colWidths=[8*cm, 3.5*cm, 5.5*cm])
    t_planning.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), BLEU),
        ("BACKGROUND",    (0,1), (-1,1), BLEU_PALE),
        ("BACKGROUND",    (0,2), (-1,2), BLANC),
        ("BACKGROUND",    (0,3), (-1,3), BLEU_PALE),
        ("BACKGROUND",    (0,4), (-1,4), BLANC),
        ("GRID",          (0,0), (-1,-1), 0.5, HexColor("#CCCCCC")),
        ("PADDING",       (0,0), (-1,-1), 6),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_planning)
    story.append(Spacer(1, 0.4*cm))

    # ══════════════════════════════════════════════════════════
    # ÉTAPE 1
    # ══════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=1, color=BLEU_MED))

    etape1 = _bloc_etape(
        numero="Étape 1", titre="Socle documentaire et agents d'extraction",
        periode="Semaine 1", couleur=BLEU, couleur_pale=BLEU_PALE,
        objectif="Mettre en place le pipeline d'ingestion des documents et les agents "
                 "d'extraction et de rapprochement produisant des sorties JSON structurées.",
        travaux=[
            "Préparer 15 à 20 bons de livraison et bons de commande de test (PDF ou texte).",
            "Extraire les contenus PDF avec PyPDF et OCR si nécessaire (Tesseract).",
            "Implémenter l'Agent d'extraction : OCR + LLM → JSON validé par Pydantic "
            "(numéro, date, fournisseur, transporteur, lignes articles).",
            "Implémenter l'Agent de rapprochement : comparaison BL/BC → liste des écarts "
            "(quantité manquante, référence absente, référence inconnue).",
            "Créer l'interface Streamlit minimale avec dépôt de fichiers et affichage des résultats.",
        ],
        livrables=[
            ("L1.1", "Architecture du système et schéma des agents"),
            ("L1.2", "Pipeline d'ingestion documentaire (PDF → texte)"),
            ("L1.3", "Agent d'extraction avec schémas Pydantic"),
            ("L1.4", "Agent de rapprochement et détection d'écarts"),
            ("L1.5", "Interface Streamlit V1 — dépôt et résultats"),
            ("L1.6", "Rapport de tests sur jeu de données BL/BC"),
        ],
        critere="Un bon de livraison et un bon de commande produisent une liste d'écarts "
                "structurée en JSON avec références vérifiables.",
        styles=(s_h1, s_h2, s_body, s_bullet)
    )
    story.extend(etape1)

    # ══════════════════════════════════════════════════════════
    # ÉTAPE 2
    # ══════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=1, color=ORANGE))

    etape2 = _bloc_etape(
        numero="Étape 2", titre="Inspection visuelle et RAG de conformité",
        periode="Semaines 2–3", couleur=ORANGE, couleur_pale=ORANGE_PALE,
        objectif="Étendre le système à l'analyse photographique des colis et à la recommandation "
                 "de décision fondée sur une base de règles transport.",
        travaux=[
            "Intégrer un VLM (GPT-4o ou modèle vision Groq) pour l'analyse des photos de colis.",
            "Implémenter l'Agent d'inspection visuelle : détection de dommages "
            "(carton écrasé, déchirure, humidité, emballage ouvert) avec niveau de gravité "
            "(aucun / mineur / majeur / critique).",
            "Préparer 40 à 60 photos de colis de test (intacts et endommagés).",
            "Construire la base de règles transport (conditions générales, délais de réserve, "
            "barème de gravité) au format Markdown.",
            "Implémenter l'Agent RAG de conformité : recherche par mots-clés + LLM → "
            "décision (accepter / accepter_sous_reserve / refuser) avec citations obligatoires.",
            "Produire des sorties structurées Pydantic avec justification et règles citées.",
        ],
        livrables=[
            ("L2.1", "Agent d'inspection visuelle (VLM) avec niveaux de gravité"),
            ("L2.2", "Base de règles transport indexée (RAG)"),
            ("L2.3", "Agent RAG de conformité avec citations"),
            ("L2.4", "Jeu de données de photos de test (40–60 images)"),
            ("L2.5", "Rapport comparatif des décisions vs règles"),
            ("L2.6", "Application V2 : texte + photographies"),
        ],
        critere="Une photo de colis endommagé produit un niveau de gravité justifié et "
                "une décision citant les articles applicables des conditions de transport.",
        styles=(s_h1, s_h2, s_body, s_bullet)
    )
    story.extend(etape2)

    # ══════════════════════════════════════════════════════════
    # ÉTAPE 3
    # ══════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=1, color=VERT))

    etape3 = _bloc_etape(
        numero="Étape 3", titre="Orchestration agentique et génération de rapports",
        periode="Semaine 4", couleur=VERT, couleur_pale=VERT_PALE,
        objectif="Assembler tous les agents dans un workflow LangGraph cohérent et générer "
                 "les documents de sortie (constat PDF, email de réclamation).",
        travaux=[
            "Concevoir le graphe d'états et de transitions avec LangGraph "
            "(extraction → inspection → rapprochement → RAG → rapport).",
            "Implémenter le routage conditionnel : si aucun écart ni dommage, "
            "acceptation directe avec rapport simplifié.",
            "Implémenter l'Agent de rapport : constat de réception PDF (ReportLab) "
            "avec tableau des écarts, dommages, décision et règles citées.",
            "Générer le brouillon d'email de réclamation au transporteur.",
            "Intégrer le human-in-the-loop : l'utilisateur valide ou corrige avant finalisation.",
            "Sauvegarder chaque réception en JSON dans l'historique.",
        ],
        livrables=[
            ("L3.1", "Workflow LangGraph documenté (graphe d'agents)"),
            ("L3.2", "Agent de rapport : constat PDF ReportLab"),
            ("L3.3", "Génération de brouillons d'email de réclamation"),
            ("L3.4", "Human-in-the-loop : validation et correction"),
            ("L3.5", "Historique JSON des réceptions traitées"),
            ("L3.6", "Démonstration bout en bout avec jeu de données complet"),
        ],
        critere="Une réception complète (BL + BC + photos) produit en moins de 60 secondes "
                "un constat PDF téléchargeable et un email de réclamation, avec validation humaine.",
        styles=(s_h1, s_h2, s_body, s_bullet)
    )
    story.extend(etape3)

    # ══════════════════════════════════════════════════════════
    # ÉTAPE 4
    # ══════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=1, color=ROUGE))

    etape4 = _bloc_etape(
        numero="Étape 4", titre="Interface complète, sécurité et déploiement",
        periode="Semaines 5–6", couleur=ROUGE, couleur_pale=HexColor("#FDEDEC"),
        objectif="Finaliser l'interface utilisateur, sécuriser les accès et déployer "
                 "la solution de manière reproductible.",
        travaux=[
            "Finaliser l'interface Streamlit : navigation fluide, historique, démo intégrée, "
            "téléchargement PDF.",
            "Ajouter une API FastAPI exposant les endpoints d'analyse "
            "(POST /analyse, GET /historique, GET /rapport/{id}).",
            "Sécuriser les clés API via variables d'environnement ; aucune donnée sensible "
            "en clair dans le code.",
            "Déployer avec Docker Compose (app Streamlit + FastAPI + volume data).",
            "Évaluer sur 20 scénarios de test : exactitude extraction ≥ 90 %, "
            "détection dommages ≥ 80 %, décisions conformes ≥ 85 %.",
            "Documenter les limites : qualité OCR, hallucinations LLM, photos floues.",
        ],
        livrables=[
            ("L4.1", "Interface Streamlit V4 complète et documentée"),
            ("L4.2", "API FastAPI avec endpoints d'analyse"),
            ("L4.3", "Docker Compose et guide d'installation"),
            ("L4.4", "Tests automatisés (pytest) et scénarios de sécurité"),
            ("L4.5", "Rapport d'évaluation des performances"),
            ("L4.6", "Documentation utilisateur et technique (README)"),
            ("L4.7", "Démonstration et soutenance finale"),
        ],
        critere="Depuis l'interface web, un opérateur dépose BL + BC + photos et obtient "
                "en moins de 60 s un constat PDF et un email ; les actions sans clé API sont bloquées.",
        styles=(s_h1, s_h2, s_body, s_bullet)
    )
    story.extend(etape4)

    # ══════════════════════════════════════════════════════════
    # ÉVALUATION PÉDAGOGIQUE
    # ══════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=1.5, color=BLEU_MED))
    story.append(Paragraph("Évaluation pédagogique", s_h1))

    eval_rows = [
        [Paragraph("<b>Étape</b>", ParagraphStyle("TH2", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC)),
         Paragraph("<b>Pondération</b>", ParagraphStyle("TH2", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER))],
        [Paragraph("1 — Extraction documentaire et rapprochement", s_body), Paragraph("20 %", ParagraphStyle("Pct", fontSize=10, fontName="Helvetica-Bold", textColor=BLEU, alignment=TA_CENTER))],
        [Paragraph("2 — Inspection visuelle et RAG de conformité",  s_body), Paragraph("30 %", ParagraphStyle("Pct2", fontSize=10, fontName="Helvetica-Bold", textColor=ORANGE, alignment=TA_CENTER))],
        [Paragraph("3 — Orchestration agentique et génération de rapports", s_body), Paragraph("30 %", ParagraphStyle("Pct3", fontSize=10, fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER))],
        [Paragraph("4 — Interface, sécurité et déploiement", s_body), Paragraph("20 %", ParagraphStyle("Pct4", fontSize=10, fontName="Helvetica-Bold", textColor=ROUGE, alignment=TA_CENTER))],
    ]
    t_eval = Table(eval_rows, colWidths=[13.5*cm, 3.5*cm])
    t_eval.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), BLEU),
        ("BACKGROUND", (0,1), (-1,1), BLEU_PALE),
        ("BACKGROUND", (0,2), (-1,2), BLANC),
        ("BACKGROUND", (0,3), (-1,3), VERT_PALE),
        ("BACKGROUND", (0,4), (-1,4), BLANC),
        ("GRID",       (0,0), (-1,-1), 0.5, HexColor("#CCCCCC")),
        ("PADDING",    (0,0), (-1,-1), 7),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_eval)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "À chaque jalon : code source versionné (GitHub), README, procédure d'exécution, "
        "tests et démonstration. Les quatre étapes constituent des incréments successifs "
        "d'une seule application, et non quatre projets indépendants.",
        s_body))

    # ══════════════════════════════════════════════════════════
    # CONTRAINTES TRANSVERSALES
    # ══════════════════════════════════════════════════════════
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Contraintes transversales", s_h1))

    contraintes = [
        "Citations vérifiables : chaque décision cite les articles précis des règles de transport utilisées.",
        "Pas de décision automatique définitive : validation humaine obligatoire avant tout envoi de réclamation.",
        "Secrets protégés : clés API dans des variables d'environnement, jamais dans le code source.",
        "Sorties structurées JSON (Pydantic) pour toutes les étapes du pipeline.",
        "Entrées non fiables : prétraitement des images, gestion des documents illisibles ou incomplets.",
        "Mesures de performance présentées comme résultats observés, jamais comme garanties.",
    ]
    for c in contraintes:
        story.append(Paragraph(f"• {c}", s_contrainte))

    # ══════════════════════════════════════════════════════════
    # STACK TECHNIQUE
    # ══════════════════════════════════════════════════════════
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Stack technique", s_h1))

    stack_rows = [
        [Paragraph("<b>Couche</b>", ParagraphStyle("SH", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC)),
         Paragraph("<b>Technologie</b>", ParagraphStyle("SH2", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC))],
        [Paragraph("Orchestration agents", s_body), Paragraph("LangGraph", s_body)],
        [Paragraph("LLM & Vision",         s_body), Paragraph("Groq (llama / qwen) ou GPT-4o", s_body)],
        [Paragraph("RAG",                  s_body), Paragraph("Recherche par mots-clés + LLM (sans base vectorielle externe)", s_body)],
        [Paragraph("Interface web",        s_body), Paragraph("Streamlit", s_body)],
        [Paragraph("API",                  s_body), Paragraph("FastAPI (étape 4)", s_body)],
        [Paragraph("Génération PDF",       s_body), Paragraph("ReportLab", s_body)],
        [Paragraph("Extraction PDF",       s_body), Paragraph("PyPDF + Tesseract (OCR)", s_body)],
        [Paragraph("Validation données",   s_body), Paragraph("Pydantic v2", s_body)],
        [Paragraph("Déploiement",          s_body), Paragraph("Docker Compose (étape 4)", s_body)],
        [Paragraph("Langage",              s_body), Paragraph("Python 3.11+", s_body)],
    ]
    t_stack = Table(stack_rows, colWidths=[5*cm, 12*cm])
    t_stack.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), BLEU),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [BLEU_PALE, BLANC]),
        ("GRID",         (0,0), (-1,-1), 0.5, HexColor("#CCCCCC")),
        ("PADDING",      (0,0), (-1,-1), 6),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t_stack)

    # ══════════════════════════════════════════════════════════
    # CRITÈRES DE PERFORMANCE
    # ══════════════════════════════════════════════════════════
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph("Critères de performance cibles", s_h1))

    perf_rows = [
        [Paragraph("<b>Indicateur</b>", ParagraphStyle("PH", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC)),
         Paragraph("<b>Cible</b>", ParagraphStyle("PH2", fontSize=9, fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER))],
        [Paragraph("Exactitude extraction des champs BL/BC", s_body), Paragraph("≥ 90 %", s_body)],
        [Paragraph("Détection des écarts de quantité",       s_body), Paragraph("≥ 90 %", s_body)],
        [Paragraph("Détection des colis endommagés (rappel)",s_body), Paragraph("≥ 80 %", s_body)],
        [Paragraph("Décisions conformes aux règles",         s_body), Paragraph("≥ 85 %", s_body)],
        [Paragraph("Temps de traitement par réception",      s_body), Paragraph("< 60 s",  s_body)],
    ]
    t_perf = Table(perf_rows, colWidths=[13*cm, 4*cm])
    t_perf.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), BLEU),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [BLEU_PALE, BLANC]),
        ("GRID",          (0,0), (-1,-1), 0.5, HexColor("#CCCCCC")),
        ("PADDING",       (0,0), (-1,-1), 6),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("ALIGN",         (1,1), (1,-1), "CENTER"),
        ("FONTNAME",      (1,1), (1,-1), "Helvetica-Bold"),
        ("TEXTCOLOR",     (1,1), (1,-1), VERT),
    ]))
    story.append(t_perf)

    # ── Pied de page ──────────────────────────────────────────
    story.append(Spacer(1, 0.6*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRIS))
    story.append(Paragraph(
        "LogiTrack  |  Feuille de route du projet  |  Module IA Générative Multimodale et Agentique",
        s_caption))

    doc.build(story)
    print(f"✅ PDF généré : {chemin}")


# ── Helper : bloc par étape ───────────────────────────────────
def _bloc_etape(numero, titre, periode, couleur, couleur_pale,
                objectif, travaux, livrables, critere, styles):
    s_h1, s_h2, s_body, s_bullet = styles
    story = []
    story.append(Spacer(1, 0.3*cm))

    # En-tête étape
    entete_data = [[
        Paragraph(f"<b>{numero}</b>", ParagraphStyle("EN", fontSize=13, fontName="Helvetica-Bold", textColor=couleur)),
        Paragraph(f"<b>{titre}</b>", ParagraphStyle("ET", fontSize=11, fontName="Helvetica-Bold", textColor=couleur)),
        Paragraph(periode, ParagraphStyle("EP", fontSize=9, fontName="Helvetica-Oblique",
                                          textColor=couleur, alignment=TA_CENTER)),
    ]]
    t_entete = Table(entete_data, colWidths=[2.5*cm, 11*cm, 3.5*cm])
    t_entete.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), couleur_pale),
        ("PADDING",    (0,0), (-1,-1), 8),
        ("GRID",       (0,0), (-1,-1), 0, colors.white),
        ("LINEBELOW",  (0,0), (-1,-1), 1.5, couleur),
    ]))
    story.append(t_entete)
    story.append(Spacer(1, 0.2*cm))

    # Objectif
    story.append(Paragraph("Objectif", s_h2))
    story.append(Paragraph(objectif, s_body))

    # Travaux
    story.append(Paragraph("Travaux à réaliser", s_h2))
    for t in travaux:
        story.append(Paragraph(f"• {t}", s_bullet))

    # Livrables
    story.append(Paragraph("Livrables", s_h2))
    liv_header = [
        Paragraph("<b>Référence</b>", ParagraphStyle("LH", fontSize=8, fontName="Helvetica-Bold", textColor=colors.white)),
        Paragraph("<b>Livrable attendu</b>", ParagraphStyle("LH2", fontSize=8, fontName="Helvetica-Bold", textColor=colors.white)),
    ]
    liv_rows = [liv_header]
    for ref, desc in livrables:
        liv_rows.append([
            Paragraph(ref, ParagraphStyle("LR", fontSize=8, fontName="Helvetica-Bold", textColor=couleur)),
            Paragraph(desc, ParagraphStyle("LD", fontSize=8, fontName="Helvetica")),
        ])
    t_liv = Table(liv_rows, colWidths=[2*cm, 15*cm])
    t_liv.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), couleur),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [couleur_pale, colors.white]),
        ("GRID",          (0,0), (-1,-1), 0.4, HexColor("#CCCCCC")),
        ("PADDING",       (0,0), (-1,-1), 5),
    ]))
    story.append(t_liv)

    # Critère de validation
    story.append(Spacer(1, 0.15*cm))
    critere_data = [[
        Paragraph(f"<b>Critère de validation.</b> {critere}",
                  ParagraphStyle("CV", fontSize=8.5, fontName="Helvetica",
                                 textColor=HexColor("#1A252F"), leading=13))
    ]]
    t_critere = Table(critere_data, colWidths=[17*cm])
    t_critere.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), couleur_pale),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
        ("RIGHTPADDING",(0,0), (-1,-1), 10),
        ("TOPPADDING",  (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LINERIGHT",  (0,0), (0,-1), 3, couleur),
    ]))
    story.append(t_critere)
    story.append(Spacer(1, 0.3*cm))
    return story


if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    chemin = "data/feuille_de_route_logitrack.pdf"
    build_pdf(chemin)
    # Ouvrir automatiquement le PDF
    os.startfile(os.path.abspath(chemin))
