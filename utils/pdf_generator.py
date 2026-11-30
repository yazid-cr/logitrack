import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from config import HISTORIQUE_DIR


# Couleurs
BLEU_PRINCIPAL = colors.HexColor("#1E3A5F")
BLEU_CLAIR = colors.HexColor("#E8F0FE")
ROUGE = colors.HexColor("#C0392B")
ORANGE = colors.HexColor("#E67E22")
VERT = colors.HexColor("#27AE60")
GRIS = colors.HexColor("#95A5A6")
GRIS_CLAIR = colors.HexColor("#F5F5F5")


COULEURS_GRAVITE = {
    "aucun": VERT,
    "mineur": ORANGE,
    "majeur": ORANGE,
    "critique": ROUGE
}

COULEURS_DECISION = {
    "accepter": VERT,
    "accepter_sous_reserve": ORANGE,
    "refuser": ROUGE
}


def generer_pdf_constat(rapport_data: dict) -> str:
    """
    Génère le constat de réception en PDF.

    Args:
        rapport_data: Données complètes du rapport

    Returns:
        str: Chemin vers le fichier PDF généré
    """
    os.makedirs(HISTORIQUE_DIR, exist_ok=True)

    id_reception = rapport_data.get("id_reception", datetime.now().strftime("%Y%m%d_%H%M%S"))
    chemin_pdf = os.path.join(HISTORIQUE_DIR, f"constat_{id_reception}.pdf")

    doc = SimpleDocTemplate(
        chemin_pdf,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # Styles personnalisés
    style_titre = ParagraphStyle(
        "Titre",
        parent=styles["Title"],
        fontSize=18,
        textColor=BLEU_PRINCIPAL,
        spaceAfter=6
    )
    style_sous_titre = ParagraphStyle(
        "SousTitre",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=BLEU_PRINCIPAL,
        spaceBefore=12,
        spaceAfter=6
    )
    style_normal = ParagraphStyle(
        "Normal",
        parent=styles["Normal"],
        fontSize=10,
        spaceAfter=4
    )
    style_centre = ParagraphStyle(
        "Centre",
        parent=styles["Normal"],
        fontSize=10,
        alignment=TA_CENTER
    )

    story = []

    # En-tête
    story.append(Paragraph("LOGITRACK", style_titre))
    story.append(Paragraph("Constat de Réception", ParagraphStyle(
        "Sous", parent=styles["Normal"], fontSize=14, textColor=GRIS, spaceAfter=4
    )))
    story.append(HRFlowable(width="100%", thickness=2, color=BLEU_PRINCIPAL))
    story.append(Spacer(1, 0.3*cm))

    # Informations générales
    date_traitement = rapport_data.get("date_traitement", datetime.now().isoformat())
    bl = rapport_data.get("bon_livraison", {})
    bc = rapport_data.get("bon_commande", {})

    info_data = [
        ["Réception N°", id_reception, "Date traitement", date_traitement[:10]],
        ["BL N°", bl.get("numero", "N/A"), "BC N°", bc.get("numero", "N/A")],
        ["Fournisseur", bl.get("fournisseur", "N/A"), "Transporteur", bl.get("transporteur", "N/A")],
        ["Date livraison", bl.get("date", "N/A"), "Nb colis", str(bl.get("nb_colis", "N/A"))],
    ]

    table_info = Table(info_data, colWidths=[4*cm, 7*cm, 4*cm, 7*cm])
    table_info.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), BLEU_CLAIR),
        ("BACKGROUND", (2, 0), (2, -1), BLEU_CLAIR),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, GRIS),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(table_info)
    story.append(Spacer(1, 0.4*cm))

    # Décision
    decision = rapport_data.get("decision", {})
    decision_val = decision.get("decision", "N/A")
    couleur_decision = COULEURS_DECISION.get(decision_val, GRIS)

    labels_decision = {
        "accepter": "✓ ACCEPTÉ",
        "accepter_sous_reserve": "⚠ ACCEPTÉ SOUS RÉSERVE",
        "refuser": "✗ REFUSÉ"
    }

    story.append(Paragraph("DÉCISION", style_sous_titre))

    decision_table = Table(
        [[labels_decision.get(decision_val, decision_val.upper())]],
        colWidths=[17*cm]
    )
    decision_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), couleur_decision),
        ("FONTNAME", (0, 0), (0, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (0, 0), 14),
        ("TEXTCOLOR", (0, 0), (0, 0), colors.white),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("PADDING", (0, 0), (0, 0), 8),
    ]))
    story.append(decision_table)
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(decision.get("justification", ""), style_normal))

    if decision.get("regles_citees"):
        story.append(Paragraph("<b>Règles appliquées :</b>", style_normal))
        for regle in decision["regles_citees"]:
            story.append(Paragraph(f"• {regle}", style_normal))

    if decision.get("reserves"):
        story.append(Paragraph("<b>Réserves à noter :</b>", style_normal))
        for reserve in decision["reserves"]:
            story.append(Paragraph(f"• {reserve}", style_normal))

    story.append(Spacer(1, 0.4*cm))

    # Écarts
    ecarts = rapport_data.get("ecarts", [])
    story.append(Paragraph(f"ÉCARTS CONSTATÉS ({len(ecarts)})", style_sous_titre))

    if ecarts:
        ecart_data = [["Référence", "Type d'écart", "Commandé", "Reçu", "Description"]]
        for e in ecarts:
            ecart_data.append([
                e.get("reference", "N/A"),
                e.get("type_ecart", "N/A").replace("_", " "),
                str(e.get("valeur_commande", "N/A")),
                str(e.get("valeur_recue", "N/A")),
                e.get("description", "")[:60]
            ])

        table_ecarts = Table(ecart_data, colWidths=[3*cm, 4*cm, 2.5*cm, 2.5*cm, 5*cm])
        table_ecarts.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BLEU_PRINCIPAL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, GRIS),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GRIS_CLAIR]),
        ]))
        story.append(table_ecarts)
    else:
        story.append(Paragraph("✓ Aucun écart constaté.", ParagraphStyle(
            "OK", parent=styles["Normal"], fontSize=10, textColor=VERT
        )))

    story.append(Spacer(1, 0.4*cm))

    # Dommages
    dommages = rapport_data.get("dommages", [])
    dommages_reels = [d for d in dommages if d.get("gravite") != "aucun"]
    story.append(Paragraph(f"ÉTAT DES COLIS ({len(dommages_reels)} dommage(s))", style_sous_titre))

    if dommages_reels:
        dom_data = [["Colis #", "Type de dommage", "Gravité", "Description"]]
        for d in dommages_reels:
            gravite = d.get("gravite", "N/A")
            dom_data.append([
                str(d.get("colis_id", "N/A")),
                d.get("type_dommage", "N/A").replace("_", " "),
                gravite.upper(),
                d.get("description", "")[:80]
            ])

        table_dom = Table(dom_data, colWidths=[2.5*cm, 4*cm, 3*cm, 7.5*cm])

        # Colorer les lignes selon la gravité
        style_dom = [
            ("BACKGROUND", (0, 0), (-1, 0), BLEU_PRINCIPAL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, GRIS),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]
        for i, d in enumerate(dommages_reels, start=1):
            couleur = COULEURS_GRAVITE.get(d.get("gravite", "aucun"), GRIS)
            style_dom.append(("TEXTCOLOR", (2, i), (2, i), couleur))
            style_dom.append(("FONTNAME", (2, i), (2, i), "Helvetica-Bold"))

        table_dom.setStyle(TableStyle(style_dom))
        story.append(table_dom)
    else:
        story.append(Paragraph("✓ Aucun dommage constaté.", ParagraphStyle(
            "OK", parent=styles["Normal"], fontSize=10, textColor=VERT
        )))

    story.append(Spacer(1, 0.4*cm))

    # Délai réclamation
    if decision.get("urgence_reclamation"):
        story.append(HRFlowable(width="100%", thickness=1, color=ROUGE))
        story.append(Paragraph(
            f"⚠ <b>RÉCLAMATION URGENTE</b> - Délai : {decision.get('delai_reclamation', '3 jours ouvrés')}",
            ParagraphStyle("Urgent", parent=styles["Normal"], fontSize=10, textColor=ROUGE, spaceBefore=4)
        ))

    # Pied de page
    story.append(Spacer(1, 1*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRIS))
    story.append(Paragraph(
        f"Document généré par LogiTrack le {datetime.now().strftime('%d/%m/%Y à %H:%M')} | Réf. {id_reception}",
        ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8, textColor=GRIS, alignment=TA_CENTER)
    ))

    doc.build(story)
    return chemin_pdf
