"""
Base de connaissances RAG pour les règles de transport.
Utilise ChromaDB avec embeddings locaux intégrés (pas de téléchargement requis).
"""
import os
import glob
from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHROMA_PERSIST_DIR, RULES_DIR


class KnowledgeBase:
    def __init__(self):
        self.chunks: List[Document] = []
        self._charger_regles()

    def _charger_regles(self):
        """Charge tous les fichiers de règles en mémoire."""
        documents = []
        fichiers = glob.glob(os.path.join(RULES_DIR, "*.md"))

        for fichier in fichiers:
            with open(fichier, "r", encoding="utf-8") as f:
                contenu = f.read()
            documents.append(Document(
                page_content=contenu,
                metadata={"source": os.path.basename(fichier)}
            ))

        if not documents:
            documents = [Document(
                page_content=self._regles_defaut(),
                metadata={"source": "regles_defaut"}
            )]

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=600,
            chunk_overlap=80,
            separators=["\n## ", "\n### ", "\n\n", "\n", " "]
        )
        self.chunks = splitter.split_documents(documents)

    def rechercher(self, query: str, k: int = 5) -> List[str]:
        """
        Recherche par mots-clés (sans embeddings vectoriels).
        Retourne les k chunks les plus pertinents selon le score TF simple.
        """
        if not self.chunks:
            return [self._regles_defaut()]

        query_mots = set(query.lower().split())

        scores = []
        for chunk in self.chunks:
            texte = chunk.page_content.lower()
            score = sum(1 for mot in query_mots if mot in texte)
            scores.append((score, chunk.page_content))

        scores.sort(key=lambda x: x[0], reverse=True)
        resultats = [texte for _, texte in scores[:k] if texte]

        # Toujours inclure au moins les règles par défaut si rien de pertinent
        if not resultats or scores[0][0] == 0:
            return [self._regles_defaut()]

        return resultats

    def reindexer(self):
        """Recharge les règles depuis les fichiers."""
        self._charger_regles()

    def _regles_defaut(self) -> str:
        return """# Conditions Générales de Transport

## Article 1 - Vérification à la réception
Le destinataire doit vérifier l'état et la quantité des marchandises à la réception.
Toute anomalie doit être signalée immédiatement au transporteur.

## Article 2 - Réserves
Les réserves doivent être notées sur le bon de livraison en présence du livreur.
Les réserves doivent être précises, motivées et non équivoques.
Les réserves générales "sous réserve d'usage" sont insuffisantes et sans valeur juridique.

## Article 3 - Délais de réclamation
Toute réclamation doit être adressée au transporteur dans un délai de 3 jours ouvrés
suivant la réception, par lettre recommandée avec accusé de réception.
Pour les manquants : délai de 10 jours ouvrés à compter de la livraison.

## Article 4 - Dommages apparents
Pour les dommages apparents, les réserves sont obligatoires au moment de la livraison.
L'absence de réserve vaut acceptation de la marchandise en bon état apparent.

## Article 5 - Manquants
Pour les manquants, le délai de réclamation est de 10 jours ouvrés après livraison.
La preuve de l'envoi incombe à l'expéditeur.

## Article 6 - Niveaux de gravité et décisions
- Dommage mineur : accepter_sous_reserve, noter sur le BL
- Dommage majeur : accepter_sous_reserve avec réclamation obligatoire sous 3 jours ouvrés
- Dommage critique : refuser la livraison ou accepter_sous_reserve avec expertise immédiate
- Écart de quantité : accepter_sous_reserve, réclamer le manquant sous 10 jours ouvrés
- Référence absente : accepter_sous_reserve, contacter fournisseur sous 48h

## Article 7 - Responsabilité du transporteur
Le transporteur est responsable des dommages survenus pendant le transport,
sauf cas de force majeure ou vice propre de la marchandise.
Indemnisation plafonnée à 23€/kg (route nationale) ou 8,33 DTS/kg (CMR international).

## Article 8 - Conservation des preuves
En cas de litige, conserver les emballages endommagés, photos et tous les documents
pendant au moins 6 mois. Ne pas ouvrir les colis suspects avant expertise contradictoire.
"""
