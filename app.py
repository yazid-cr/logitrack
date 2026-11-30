import streamlit as st
import os
import json
import uuid
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from utils.image_utils import image_bytes_to_base64, preprocesser_image, extraire_texte_pdf
from graph.workflow import executer_workflow

# ── Configuration ─────────────────────────────────────────────
st.set_page_config(
    page_title="LogiTrack",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1E3A5F, #2E86AB);
        color: white; padding: 1.2rem 1.5rem;
        border-radius: 10px; margin-bottom: 1.5rem;
    }
    .main-header h1 { margin: 0; font-size: 2rem; }
    .main-header p  { margin: 0.2rem 0 0; opacity: 0.85; }
    .dec-accepter { color:#27AE60; font-weight:bold; font-size:1.4rem; }
    .dec-reserve  { color:#E67E22; font-weight:bold; font-size:1.4rem; }
    .dec-refuser  { color:#C0392B; font-weight:bold; font-size:1.4rem; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────
def aller_a(page):
    st.session_state["page"] = page
    st.rerun()


def entete():
    st.markdown("""
    <div class="main-header">
        <h1>📦 LogiTrack</h1>
        <p>Vérification des bons de livraison · Détection des colis endommagés</p>
    </div>""", unsafe_allow_html=True)


def afficher_resultats(etat: dict):
    """Affiche les résultats d'une analyse — réutilisable partout."""
    id_rec   = etat.get("id_reception", "N/A")
    ecarts   = etat.get("ecarts", [])
    dommages = etat.get("dommages", [])
    domreels = [d for d in dommages if d.get("gravite") != "aucun"]
    decision = etat.get("decision", {})
    dec_val  = decision.get("decision", "N/A")

    st.subheader(f"📊 Résultats — {id_rec}")

    # Métriques
    c1, c2, c3, c4 = st.columns(4)
    icones = {"accepter": "✅", "accepter_sous_reserve": "⚠️", "refuser": "❌"}
    c1.metric("Écarts détectés",  len(ecarts))
    c2.metric("Colis endommagés", len(domreels))
    c3.metric("Photos analysées", len(etat.get("noms_photos", [])))
    c4.metric(f"{icones.get(dec_val,'❓')} Décision", dec_val.replace("_", " ").title())
    st.markdown("---")

    # Onglets
    t1, t2, t3, t4, t5 = st.tabs([
        "🎯 Décision", "📋 Documents", "⚠️ Écarts", "📸 Dommages", "📧 Email"
    ])

    with t1:
        configs = {
            "accepter":             ("✅ LIVRAISON ACCEPTÉE",       "dec-accepter"),
            "accepter_sous_reserve":("⚠️ ACCEPTÉE SOUS RÉSERVE",   "dec-reserve"),
            "refuser":              ("❌ LIVRAISON REFUSÉE",        "dec-refuser"),
        }
        label, css = configs.get(dec_val, (dec_val, ""))
        st.markdown(f'<div class="{css}">{label}</div>', unsafe_allow_html=True)
        st.markdown("---")
        st.write("**Justification :**", decision.get("justification", "—"))
        if decision.get("regles_citees"):
            st.write("**Règles appliquées :**")
            for r in decision["regles_citees"]:
                st.write(f"• {r}")
        if decision.get("reserves"):
            st.warning("**Réserves à noter sur le bon de livraison :**")
            for r in decision["reserves"]:
                st.write(f"• {r}")
        if decision.get("urgence_reclamation"):
            st.error(f"⏰ **Réclamation urgente** — délai : {decision.get('delai_reclamation', '3 jours ouvrés')}")

    with t2:
        ca, cb = st.columns(2)
        with ca:
            st.subheader("Bon de Livraison")
            bl = etat.get("bon_livraison", {})
            if bl:
                st.json(bl)
            else:
                st.info("Non disponible")
        with cb:
            st.subheader("Bon de Commande")
            bc = etat.get("bon_commande", {})
            if bc:
                st.json(bc)
            else:
                st.info("Non disponible")

    with t3:
        if ecarts:
            st.subheader(f"⚠️ {len(ecarts)} écart(s)")
            for e in ecarts:
                ref   = e.get("reference", "N/A")
                type_e = e.get("type_ecart", "").replace("_", " ")
                with st.expander(f"🔸 {ref} — {type_e}"):
                    ca, cb, cc = st.columns(3)
                    ca.metric("Commandé", e.get("valeur_commande", "N/A"))
                    cb.metric("Reçu",     e.get("valeur_recue",    "N/A"))
                    cc.metric("Type",     type_e)
                    st.write(e.get("description", ""))
        else:
            st.success("✅ Aucun écart — livraison conforme.")

    with t4:
        if domreels:
            st.subheader(f"⚠️ {len(domreels)} colis endommagé(s)")
            for d in domreels:
                g   = d.get("gravite", "aucun")
                ico = {"mineur":"🟡","majeur":"🟠","critique":"🔴"}.get(g, "⚪")
                lbl = d.get("type_dommage","").replace("_"," ")
                with st.expander(f"{ico} Colis #{d.get('colis_id')} — {lbl} ({g.upper()})"):
                    st.write(f"**Description :** {d.get('description','—')}")
                    st.write(f"**Photo :** {d.get('photo_reference','N/A')}")
        else:
            st.success("✅ Aucun dommage constaté.")

    with t5:
        email = etat.get("email_reclamation")
        if email:
            st.subheader("📧 Brouillon d'email de réclamation")
            st.text_area("Email (modifiable)", value=email, height=350, key=f"email_{id_rec}")
            st.caption("Copiez ce texte dans votre client email.")
        else:
            st.success("✅ Aucune réclamation nécessaire.")

    # PDF
    st.markdown("---")
    chemin_pdf = etat.get("chemin_pdf")
    if chemin_pdf and os.path.exists(chemin_pdf):
        with open(chemin_pdf, "rb") as f:
            st.download_button(
                "📄 Télécharger le constat PDF",
                data=f.read(),
                file_name=f"constat_{id_rec}.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )


def lancer_analyse(contenu_bl, contenu_bc, photos_b64, noms_photos, id_reception, cle="analyse"):
    """Lance le workflow et stocke le résultat — retourne l'état ou None."""
    with st.spinner("🔄 Analyse en cours… (20–40 secondes)"):
        try:
            etat = executer_workflow(
                contenu_bl=contenu_bl,
                contenu_bc=contenu_bc,
                photos_base64=photos_b64,
                noms_photos=noms_photos,
                id_reception=id_reception
            )
            st.session_state["dernier_resultat"] = etat
            return etat
        except Exception as e:
            st.error(f"❌ Erreur lors de l'analyse : {str(e)}")
            st.exception(e)
            return None


# ── PAGES ─────────────────────────────────────────────────────

def page_nouvelle_reception():
    st.header("🆕 Nouvelle réception")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📄 Bon de livraison (BL)")
        fichier_bl = st.file_uploader("Déposer le BL (PDF/image)",
            type=["pdf","png","jpg","jpeg","tiff"], key="bl_up")
        texte_bl = st.text_area("Ou coller le texte ici", height=180,
            placeholder="Collez le contenu du bon de livraison…", key="bl_txt")

    with c2:
        st.subheader("📋 Bon de commande (BC)")
        fichier_bc = st.file_uploader("Déposer le BC (PDF/image)",
            type=["pdf","png","jpg","jpeg","tiff"], key="bc_up")
        texte_bc = st.text_area("Ou coller le texte ici", height=180,
            placeholder="Collez le contenu du bon de commande…", key="bc_txt")

    st.subheader("📸 Photos des colis (optionnel)")
    photos = st.file_uploader("Déposer les photos",
        type=["png","jpg","jpeg","webp"], accept_multiple_files=True, key="ph_up")
    if photos:
        cols = st.columns(min(len(photos), 4))
        for col, p in zip(cols, photos[:4]):
            col.image(p, caption=p.name, width=160)

    st.markdown("---")

    if st.button("🚀 Lancer l'analyse", type="primary", use_container_width=True):

        # Préparer BL
        contenu_bl = ""
        if fichier_bl:
            if fichier_bl.type == "application/pdf":
                os.makedirs("./data", exist_ok=True)
                tmp = f"./data/tmp_bl.pdf"
                with open(tmp, "wb") as f:
                    f.write(fichier_bl.read())
                contenu_bl = extraire_texte_pdf(tmp)
                os.remove(tmp)
            else:
                contenu_bl = "[Image BL — utilisez la zone texte]"
        elif texte_bl:
            contenu_bl = texte_bl

        # Préparer BC
        contenu_bc = ""
        if fichier_bc:
            if fichier_bc.type == "application/pdf":
                os.makedirs("./data", exist_ok=True)
                tmp = f"./data/tmp_bc.pdf"
                with open(tmp, "wb") as f:
                    f.write(fichier_bc.read())
                contenu_bc = extraire_texte_pdf(tmp)
                os.remove(tmp)
            else:
                contenu_bc = "[Image BC — utilisez la zone texte]"
        elif texte_bc:
            contenu_bc = texte_bc

        if not contenu_bl and not contenu_bc:
            st.error("⚠️ Veuillez fournir au moins un document (BL ou BC).")
            return

        # Photos
        photos_b64, noms_photos = [], []
        for p in (photos or []):
            raw = p.read()
            photos_b64.append(image_bytes_to_base64(preprocesser_image(raw)))
            noms_photos.append(p.name)

        id_rec = f"REC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        etat = lancer_analyse(contenu_bl, contenu_bc, photos_b64, noms_photos, id_rec)

        if etat:
            st.success(f"✅ Analyse terminée — {id_rec}")
            st.markdown("---")
            afficher_resultats(etat)


def page_resultats():
    if "dernier_resultat" not in st.session_state:
        st.info("💡 Lancez d'abord une analyse depuis **🆕 Nouvelle réception** ou **🧪 Démo**.")
        if st.button("→ Nouvelle réception"):
            aller_a("nouvelle_reception")
        return
    afficher_resultats(st.session_state["dernier_resultat"])
    st.markdown("---")
    if st.button("🔙 Nouvelle analyse"):
        st.session_state.pop("dernier_resultat", None)
        aller_a("nouvelle_reception")


def page_historique():
    st.header("📚 Historique des réceptions")
    historique_dir = "./data/historique"
    os.makedirs(historique_dir, exist_ok=True)

    fichiers = sorted(
        [f for f in os.listdir(historique_dir) if f.endswith(".json")],
        reverse=True
    )

    if not fichiers:
        st.info("📭 Aucune réception enregistrée. Lancez une analyse pour commencer.")
        if st.button("→ Nouvelle réception"):
            aller_a("nouvelle_reception")
        return

    st.caption(f"{len(fichiers)} réception(s)")
    st.markdown("---")

    for fichier in fichiers[:30]:
        try:
            with open(os.path.join(historique_dir, fichier), "r", encoding="utf-8") as f:
                data = json.load(f)

            id_rec    = data.get("id_reception", fichier.replace(".json",""))
            date_t    = data.get("date_traitement","N/A")[:10]
            dec       = data.get("decision",{}).get("decision","N/A")
            nb_e      = len(data.get("ecarts",[]))
            nb_d      = len([d for d in data.get("dommages",[]) if d.get("gravite")!="aucun"])
            bl_num    = data.get("bon_livraison",{}).get("numero","N/A")
            fourn     = data.get("bon_livraison",{}).get("fournisseur","N/A")
            icone     = {"accepter":"✅","accepter_sous_reserve":"⚠️","refuser":"❌"}.get(dec,"❓")

            with st.expander(f"{icone}  {id_rec}  |  {date_t}  |  BL: {bl_num}  |  {nb_e} écart(s) · {nb_d} dommage(s)"):
                ca, cb, cc = st.columns(3)
                ca.write(f"**Décision :** {dec.replace('_',' ').title()}")
                cb.write(f"**Fournisseur :** {fourn}")
                cc.write(f"**Date :** {date_t}")

                ecarts = data.get("ecarts",[])
                if ecarts:
                    st.write("**Écarts :**")
                    for e in ecarts:
                        st.write(f"• {e.get('reference')} — {e.get('type_ecart','').replace('_',' ')} : {e.get('description','')}")

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📊 Voir résultats", key=f"v_{id_rec}"):
                        st.session_state["dernier_resultat"] = data
                        aller_a("resultats")
                with col2:
                    cpdf = data.get("chemin_pdf")
                    if cpdf and os.path.exists(cpdf):
                        with open(cpdf,"rb") as fp:
                            st.download_button("📄 PDF", fp.read(),
                                file_name=os.path.basename(cpdf),
                                mime="application/pdf", key=f"d_{id_rec}")
        except Exception as e:
            st.error(f"Erreur {fichier}: {e}")


def page_demo():
    st.header("🧪 Démonstration")
    st.info("BL et BC de test avec 4 écarts volontaires. Aucune configuration supplémentaire.")

    BL = """BON DE LIVRAISON : BL-2026-0412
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
Observations : Livraison partielle"""

    BC = """BON DE COMMANDE : BC-2026-1105
Date : 2026-11-10
Fournisseur : ACME Fournitures SA
Destinataire : Entrepôt Central Lyon

Référence    Désignation              Qté    Unité
A-1032       Carton d'emballage XL    50     pièce
B-2051       Ruban adhésif 50mm       100    rouleau
C-3002       Film étirable 500m       20     bobine
D-4010       Palettes bois 120x80     10     pièce
E-5021       Mousse de calage 2cm     30     feuille"""

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("BL de test")
        st.code(BL, language=None)
    with c2:
        st.subheader("BC de test")
        st.code(BC, language=None)

    st.markdown("**Écarts attendus :** A-1032 manquant · D-4010 absent · E-5021 absent · F-9999 non commandé")
    st.markdown("---")

    if st.button("🚀 Lancer la démo", type="primary", use_container_width=True):
        id_rec = f"DEMO-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:6].upper()}"
        etat = lancer_analyse(BL, BC, [], [], id_rec, cle="demo")
        if etat:
            st.success(f"✅ Démo terminée — {id_rec}")
            st.markdown("---")
            afficher_resultats(etat)


# ── MAIN ──────────────────────────────────────────────────────

def main():
    entete()

    if "page" not in st.session_state:
        st.session_state["page"] = "nouvelle_reception"

    pages  = ["nouvelle_reception", "resultats", "historique", "demo"]
    labels = {
        "nouvelle_reception": "🆕 Nouvelle réception",
        "resultats":          "📊 Résultats",
        "historique":         "📚 Historique",
        "demo":               "🧪 Démo",
    }

    with st.sidebar:
        st.markdown("### 📦 LogiTrack v1.0")
        st.markdown("---")

        idx   = pages.index(st.session_state["page"]) if st.session_state["page"] in pages else 0
        choix = st.radio("Navigation", pages, format_func=lambda x: labels[x],
                         index=idx, key="nav")

        if choix != st.session_state["page"]:
            st.session_state["page"] = choix
            st.rerun()

        st.markdown("---")
        if "dernier_resultat" in st.session_state:
            dec = st.session_state["dernier_resultat"].get("decision",{}).get("decision","")
            ic  = {"accepter":"✅","accepter_sous_reserve":"⚠️","refuser":"❌"}.get(dec,"📊")
            st.success(f"{ic} Résultats disponibles")

        st.markdown("""
**Agents :**
- 📄 Extraction LLM
- 🔍 Rapprochement BL/BC
- 👁️ Inspection visuelle
- 📚 Conformité RAG
- 📋 PDF + Email
        """)

    page = st.session_state["page"]
    if page == "nouvelle_reception":
        page_nouvelle_reception()
    elif page == "resultats":
        page_resultats()
    elif page == "historique":
        page_historique()
    elif page == "demo":
        page_demo()


if __name__ == "__main__":
    main()
