# Conditions Générales de Transport et Politique de Réclamation

## Préambule
Ces conditions générales s'appliquent à toutes les livraisons effectuées par nos transporteurs partenaires. Elles définissent les droits et obligations des parties lors de la réception des marchandises.

## Article 1 – Obligation de vérification à la réception

### 1.1 Vérification immédiate
Le réceptionnaire est tenu de procéder à une vérification minutieuse de la livraison en présence du livreur :
- Concordance entre le bon de livraison et le bon de commande (références, quantités)
- État extérieur des colis (emballage, signes de dommage)
- Poids apparent des colis

### 1.2 Vérification différée
Pour les livraisons volumineuses, une vérification du contenu peut être effectuée dans un délai maximum de 24 heures après réception.

## Article 2 – Émission de réserves

### 2.1 Réserves obligatoires
Toute anomalie constatée (dommage, manquant, surabondance) doit faire l'objet de réserves :
- **Forme** : réserves précises, motivées, manuscrites sur le bon de livraison
- **Moment** : en présence du livreur, avant signature du bon
- **Exemple de formulation correcte** : "1 colis endommagé (carton écrasé, art. REF-001), quantité reçue 45 au lieu de 50"

### 2.2 Réserves insuffisantes
Sont considérées comme insuffisantes :
- Réserves générales : "sous réserve d'usage" ou "sous réserve de déballage"
- Réserves non motivées : "colis endommagé" sans précision
- Réserves portant sur une autre livraison

## Article 3 – Délais de réclamation

### 3.1 Dommages apparents
- **Délai** : réclamation dans les **3 jours ouvrés** suivant la livraison
- **Forme** : lettre recommandée avec accusé de réception (LRAR)
- **Contenu** : description précise, références du BL, photos à joindre

### 3.2 Avaries non apparentes
- **Délai** : réclamation dans les **10 jours** suivant la livraison
- **Preuve** : expertise contradictoire recommandée

### 3.3 Manquants
- **Délai** : réclamation dans les **10 jours ouvrés** suivant la livraison
- **Justification** : bon de commande, BL signé avec réserves

### 3.4 Délai dépassé
Toute réclamation hors délai sera rejetée. L'absence de réserves et de réclamation dans les délais vaut acceptation définitive de la livraison.

## Article 4 – Barème de gravité des dommages

### 4.1 Dommage mineur
- **Définition** : dégradation superficielle de l'emballage sans impact sur le contenu
- **Exemples** : légère déformation du carton, petit accroc sur l'emballage plastique
- **Action** : accepter la livraison, noter réserves sur le BL, surveillance
- **Décision** : `accepter_sous_reserve`

### 4.2 Dommage majeur
- **Définition** : dégradation importante de l'emballage pouvant affecter le contenu
- **Exemples** : carton fortement écrasé, déchirure traversant l'emballage, traces d'humidité importantes
- **Action** : accepter sous réserves EXPRESSES et PRÉCISES, ouvrir et contrôler le contenu, photographier
- **Décision** : `accepter_sous_reserve` avec réclamation obligatoire sous 3 jours ouvrés

### 4.3 Dommage critique
- **Définition** : dégradation grave rendant la marchandise inutilisable ou dangereuse
- **Exemples** : colis ouvert, contenu visible endommagé, liquide répandu, structure détruite
- **Action** : refus de la livraison ou acceptation sous réserve écrite forte avec expertise immédiate
- **Décision** : `refuser` ou `accepter_sous_reserve` avec expertise

## Article 5 – Écarts de quantité

### 5.1 Manquants
- Quantité reçue inférieure à la quantité commandée
- **Action immédiate** : noter le manquant précis sur le BL
- **Suivi** : réclamation sous 10 jours ouvrés avec bon de commande et BL

### 5.2 Surplus
- Quantité reçue supérieure à la quantité commandée
- **Action** : signaler au fournisseur dans les 48h, ne pas utiliser le surplus
- **Décision** : `accepter_sous_reserve` pour régularisation

### 5.3 Référence inconnue ou absente
- Article livré non commandé ou article commandé non livré
- **Action** : noter sur le BL, contacter le fournisseur
- **Décision** : `accepter_sous_reserve` ou refus partiel

## Article 6 – Responsabilité du transporteur

### 6.1 Principe de responsabilité
Le transporteur est présumé responsable de tout dommage ou perte survenant pendant le transport, sauf s'il prouve :
- Un cas de force majeure
- Le vice propre de la marchandise
- La faute de l'expéditeur ou du destinataire

### 6.2 Plafond d'indemnisation
L'indemnisation est plafonnée selon le barème légal :
- **Route nationale** : 23 € par kg de poids brut manquant ou avarié
- **Route internationale (CMR)** : 8,33 DTS par kg

### 6.3 Assurance complémentaire
En cas de valeur supérieure au plafond légal, une déclaration de valeur ou une assurance ad valorem doit avoir été souscrite.

## Article 7 – Procédure de réclamation

### 7.1 Étapes
1. Émettre des réserves précises sur le BL lors de la réception
2. Photographier les dommages et conserver les emballages
3. Contacter le service réclamations du transporteur sous 3 jours ouvrés
4. Envoyer une LRAR avec : copie BL signé, bon de commande, photos, facture
5. En l'absence de réponse sous 30 jours : relance puis recours

### 7.2 Dossier de réclamation
Le dossier doit contenir :
- Original du bon de livraison avec réserves manuscrites
- Bon de commande correspondant
- Photos des dommages (horodatées si possible)
- Facture commerciale ou proforma
- Tout autre document justificatif

## Article 8 – Cas particuliers

### 8.1 Livraison sans présence du réceptionnaire
Si la livraison est effectuée en l'absence du réceptionnaire (zone de dépôt), les réserves doivent être émises dès la découverte des dommages et au plus tard 24h après.

### 8.2 Marchandises sous température dirigée
En cas de rupture de la chaîne du froid constatée, refus immédiat de la livraison avec consignation sur le BL et alerte du responsable qualité.

### 8.3 Matières dangereuses
Pour les envois de matières dangereuses (ADR), appliquer le protocole de sécurité spécifique et contacter immédiatement le responsable HSE.
