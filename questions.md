Contexte et objectifs

Quelle problématique métier ou scientifique adresse votre projet ?
Quel est l’objectif principal (KPIs) du projet ?
Pourquoi le semi‑supervisé est‑il adapté à ce cas plutôt qu’un pur supervisé ou non‑supervisé ?
Données et annotation

Quelles sources d’images avez‑vous utilisées ? (format, volume, diversité)
Comment avez‑vous défini les classes et la granularité des labels ?
Quelle proportion des données est labellisée vs non‑labellisée ?
Comment avez‑vous réalisé le labelling (panel d’experts, guidelines, outils) ?
Avez‑vous évalué la qualité/inter‑annotateur des labels ? Comment ?
Prétraitement et augmentation

Quels prétraitements appliqués aux images (redimension, normalisation, filtrage) ?
Quelles augmentations avez‑vous testées et pourquoi ?
Avez‑vous observé un impact des augmentations sur la généralisation ? Lequel ?
Extraction de caractéristiques / embeddings

Quel modèle pré‑entraîné (backbone) avez‑vous utilisé pour extraire des features ?
Pourquoi ce modèle précis ? Avez‑vous testé d’autres backbones ?
Quelle dimension d’embedding retenue et comment l’avez‑vous validée ?
Avez‑vous appliqué une réduction de dimension (PCA, UMAP, t‑SNE) ? Pour quel usage ?
Analyse non‑supervisée

Quelles méthodes de clustering avez‑vous testées (k‑means, DBSCAN, agglomératif) ?
Comment avez‑vous choisi le nombre de clusters ?
Quels insights avez‑vous tirés de l’exploration non‑supervisée ?
Avez‑vous détecté des outliers ou des groupes inattendus ? Comment les avez‑vous traités ?
Approches semi‑supervisées

Quelle(s) méthode(s) semi‑supervisée(s) avez‑vous implémentées (pseudo‑labeling, label propagation, consistency regularization, mean teacher, etc.) ?
Pourquoi avoir choisi ces approches et pas d’autres ?
Comment avez‑vous intégré les données non‑labellisées dans l’entraînement ?
Quels hyperparamètres critiques pour la méthode semi‑supervisée avez‑vous contrôlés ?
Avez‑vous combiné plusieurs approches (hybride) ? Avec quel bénéfice ?
Modélisation supervisée et comparaison

Quels modèles supervisés de référence avez‑vous utilisés pour comparaison ?
Sur quels jeux de données/partitions avez‑vous évalué (train/val/test, cross‑validation) ?
Quelle amélioration (chiffres) apporte la méthode semi‑supervisée par rapport au supervisé seul ?
Avez‑vous mené des tests statistiques pour vérifier la significativité des gains ?
Évaluation et métriques

Quelles métriques métier et techniques suivez‑vous (accuracy, F1, précision/rappel, AUC, IoU, etc.) ?
Pourquoi ces métriques sont‑elles pertinentes pour le cas d’usage ?
Avez‑vous évalué la robustesse aux variations (bruit, éclairage, rotation) ?
Comment mesurez‑vous la confiance des prédictions et le calibrage ?
Interprétabilité et diagnostic

Comment identifiez‑vous les features ou régions d’image importantes pour la décision (Grad‑CAM, saliency) ?
Avez‑vous analysé les erreurs types (faux positifs/négatifs) ? Exemples ?
Existe‑t‑il des biais (classe, origine, acquisition) et comment les corrigez‑vous ?
Déploiement et reproductibilité

Avez‑vous préparé des notebooks/scripts reproductibles ? Utilisez‑vous des environnements (conda, pyproject, Docker) ?
Comment packageriez‑vous le modèle pour production (API, batch, edge) ?
Quelles contraintes infra (GPU, latence, mémoire) avez‑vous prises en compte ?
Avez‑vous un plan de monitoring / recalage en production (drift, performances) ?
Aspects pratiques et organisationnels

Combien de temps et quelles ressources ont été nécessaires pour l’annotation et l’entraînement ?
Quels outils ou plateformes ont facilité votre travail (labeling tools, frameworks) ?
Avez‑vous documenté les choix et pipelines pour un futur collègue ?
Risques, limites et éthique

Quelles limites majeures identifiées pour votre solution ?
Quels risques liés à la qualité des labels, au coverage des données ou à l’éthique ?
Comment gérez‑vous les données sensibles (anonymisation, consentement) ?
Améliorations et perspectives

Que feriez‑vous en priorité si vous aviez plus de données ou de temps ?
Quelles extensions techniques envisagez‑vous (self‑supervised pretraining, active learning, few‑shot) ?
Comment scaleriez‑vous la solution à une production industrielle ?
Questions de synthèse et décisions

Si vous ne pouvez garder qu’un seul élément de votre pipeline, lequel et pourquoi ?
Quelle hypothèse, si fausse, remettrait le projet en question ?
Quel moteur de valeur (KPI) montrerez‑vous au dirigeant pour justifier la suite du projet ?
Questions pièges possibles

Les gains proviennent‑ils vraiment de la méthode semi‑supervisée ou d’un meilleur tuning/augmentation ?
Comment réagiriez‑vous si la performance chutait en production ?
Avez‑vous testé la sensibilité aux hyperparamètres essentiels ?