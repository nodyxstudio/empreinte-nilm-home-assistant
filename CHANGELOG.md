# Nouveautés

## 1.5.1

- **Votre prix du kWh** : le panneau affichait un prix fixe (0,22 €) chez tout le monde. Il suit maintenant celui de votre tableau Énergie, ou celui que vous saisissez dans **Rapport → Prix et abonnement** (ou dans **Configurer → Réglages**). Sans prix connu, aucun coût n'est affiché.
- **Votre abonnement** : « 6 kVA » était écrit chez tout le monde. Réglez votre puissance maximale au même endroit, en kVA, kW ou ampères ; sinon, rien n'est affiché.
- **Votre monnaie** : les coûts (panneau, capteurs, conseils) sont dans la monnaie réglée dans Home Assistant. Si ce n'est pas l'euro, Home Assistant peut signaler que l'unité des capteurs de coût a changé : les anciennes valeurs, elles, portaient déjà sur votre prix.
- Prix du kWh donné par un capteur : les prix en MWh sont convertis, et une courte absence du capteur ne compte plus l'énergie à 0.
- Le tableau Énergie des anciennes versions de Home Assistant est lu correctement.

## 1.5.0

- **Empreinte parle votre langue** : anglais, allemand, espagnol, italien, néerlandais et portugais, en plus du français. Le panneau suit la langue de votre profil Home Assistant ; les noms de capteurs, les conseils, le classement et les écrans de réglage aussi. Une langue pas encore traduite s'affiche en anglais.
- Les appareils sont compris dans toutes ces langues : « Waschmaschine », « Dishwasher » ou « Lavavajillas » ont les mêmes réglages de départ que « Lave-linge » ou « Lave-vaisselle », et rejoignent l'appareil déjà connu au lieu d'en créer un deuxième.
- Rien ne change en français. Les identifiants des capteurs et les noms que vous avez choisis ne bougent pas.
- Empreinte est proposé dans HACS dans tous les pays.
- Merci à **@rikbootsman** (traduction anglaise du panneau, et la méthode qui sert à toutes les langues) et à **@fc2800** (traduction allemande et noms de capteurs traduits).

## 1.4.0

- **Programme en cours** (lave-vaisselle, four, plaques… reconnus sur le compteur) : `binary_sensor.empreinte_programme_<appareil>` reste allumé du démarrage à la fin du programme, **pauses entre deux chauffes comprises** (« en marche » s'éteint dès que la résistance se coupe). Il donne l'heure de début, la durée, les kWh, le prix et la fin prévue ; `sensor.empreinte_programme_<appareil>_puissance` donne la puissance de la chauffe (0 pendant les pauses).
- Lave-vaisselle : la longue pause entre le lavage et le rinçage chaud (jusqu'à environ 1 h 30) ne coupe plus le programme en deux ; une fois ses deux chauffes faites, il est fini après 20 min sans rien (séchage).
- Prises partagées : la **fin prévue** du programme (`fin_prevue`), d'après la durée habituelle des derniers programmes de cet appareil.
- **La nuit** : ce qui consommait la nuit dernière entre 1 h et 5 h (attribut `nuit` du classement).
- **La semaine** : ces 7 derniers jours contre les 7 d'avant, pour chaque ligne et pour la maison, et ce qui a le plus augmenté (attribut `semaine`).
- **Simulateur de contrat** : ce que coûterait la même consommation en Heures creuses ou en Tempo, sur un an (attribut `tarifs`).
- **Panneaux solaires** (réglages, installés ou en projet) : puissance en kWc, inclinaison, orientation et prix de revente. Empreinte estime la production sur un an, ce que la maison en consommerait directement, le surplus et l'économie (attribut `solaire`). Option **PVGIS** : production heure par heure sur plusieurs années d'ensoleillement mesuré, confrontée à la vraie consommation de la maison (envoie une seule fois la position, arrondie à environ 1 km, à la Commission européenne).
- Plaques de cuisson : une cuisson qui monte, baisse, coupe et relance reste **une seule séance** (les morceaux sans nom au milieu la rejoignent). La règle « pas deux fois à la fois » ne s'applique plus qu'aux longs chevauchements.
- Prises et compteur recalés aussi pendant le suivi d'un appareil : une prise qui signale l'arrêt de sa résistance quelques secondes après le compteur ne fait plus « rallumer » l'appareil suivi.

## 1.3.0

- **Prises partagées, en direct** : dès que la prise démarre, Empreinte la relit tout de suite et donne une première idée (« Lave-linge ? »), puis devient sûr dès qu'il voit la chauffe (un sèche-linge chauffe tout de suite, un lave-linge tourne d'abord sans chauffer). Le capteur « en marche » donne la certitude, l'heure de début, les kWh et le **prix depuis le début** du programme.
- Prises partagées : à la fin, le début du programme décide quand il est clair ; les prises qui envoient des 0 en pleine chauffe ne trompent plus la reconnaissance. Chaque programme rangé est **remis à ses vraies heures** dans les statistiques (plus d'énergie d'un bloc à sa fin), même juste après un redémarrage, et le classement et les coûts sont recalculés aussitôt.
- Les **derniers programmes** (7 jours) avec leur durée, leurs kWh et leur prix : attribut `utilisations` du classement.
- **Heure par heure** : la consommation moyenne de chaque heure de la journée, ce mois-ci (attribut `heures` du classement), pour voir quand la maison consomme le plus.
- Bouton **Mesuré par une prise** (fiche d'un appareil) : un appareil désormais branché sur une prise mesurée (le micro-ondes…) n'est plus cherché ni proposé sur la courbe. Les appareils d'une prise partagée le sont d'office.
- Un appareil ne tourne pas deux fois à la fois : deux utilisations rangées sous le même nom qui se chevauchent alors que le compteur montre bien deux consommations, celle qui n'est pas confirmée redevient « à trier ».
- Prises mesurées et compteur recalés quand ils signalent un même changement à quelques secondes d'écart (plus de faux appareil au démarrage d'un appareil sur prise) ; un appareil qui monte en puissance cran par cran est suivi.

## 1.2.0

- **Ce que coûte chaque appareil** : le classement du mois (`sensor.empreinte_bilan_classement`) donne aussi, pour chaque appareil connu, son coût sur la dernière heure, aujourd'hui, ce mois-ci et cette année (attribut `couts`), et le prix de chaque programme du jour sur une prise partagée (attribut `utilisations`).
- Bouton **Classement : repartir de zéro** (appareil « Bilan par jour ») : après un changement (nouvelles prises, nouveaux appareils…), « Qui consomme le plus » compte à partir de ce moment-là, parts comprises. Le mois suivant, il reprend depuis le 1er.
- Prises partagées : un lave-linge s'arrête sans cesse (le tambour tourne, s'arrête, repart), un sèche-linge tourne sans arrêt. Cet indice rend la reconnaissance sûre pour tous les programmes testés : lavages chauds, froids, éco, rapides, avec prélavage ; sèche-linge à résistance ou à pompe à chaleur.
- Prises partagées : les noms anglais (« Washing machine », « Washer », « Dryer », « Dishwasher ») sont reconnus comme les noms français.
- **Veilles permanentes** : après un changement des prises mesurées, elles se remesurent sur les nuits suivantes (une seule suffit), au lieu de garder les nuits d'avant.
- Les capteurs des lignes du bilan qui n'existent plus (estimation retirée des réglages, ligne sortie du tableau Énergie) disparaissent de Home Assistant au lieu de rester « indisponibles ». Leur historique reste.
- Corrections : classement remis à zéro en cours d'heure (valeurs fausses de HA tant que l'heure n'est pas compilée) ; une année ne peut plus être plus petite que son mois.

## 1.1.1

- Correction : après un changement des prises mesurées (ou de la façon de mesurer), Empreinte refait toute l'analyse. Les utilisations déjà envoyées au tableau Énergie (catégories, appareils validés) étaient alors comptées une seconde fois. Elles gardent maintenant ce qui avait été compté.

## 1.1.0

- **Prises partagées** : une prise connectée pour plusieurs appareils jamais allumés ensemble (lave-linge et sèche-linge…). Empreinte découpe chaque programme sur la courbe de la prise et reconnaît lequel a tourné ; chacun a ses capteurs (en marche, puissance, énergie) et sa ligne possible dans le tableau Énergie. Un clic corrige, et il apprend.
- Le bouton **Configurer** ouvre un menu : Réglages, ou Prises partagées.
- Le panneau ne lit plus la base de données sur le fil principal de Home Assistant : son actualisation ne peut plus ralentir HA (surtout sur carte SD).
- Installation : chercher Empreinte directement dans HACS.

## 1.0.1

- Icône d'Empreinte dans Home Assistant (dossier `brand`), pour la liste par défaut de HACS.

## 1.0.0

Première version publique.

- Reconnaissance des gros appareils (plus de 350 W) à partir de la seule puissance de la maison : découvertes, nommage, suivi de bout en bout, modèle qui apprend des réponses.
- Accueil au premier lancement, et à tout moment avec le bouton ?.
- Appareils personnalisés : n'importe quel nom crée un nouvel appareil, en plus des suggestions (four, sèche-linge…).
- Catégories (Électroménager…) : un total juste même quand deux appareils se ressemblent.
- Capteurs de puissance, d'énergie et « en marche » pour chaque appareil validé, ajoutés au tableau Énergie d'un clic.
- Bilan par jour : « non identifié », veilles permanentes mesurées la nuit, frigo estimé, coût de chaque ligne, sans heure négative.
- Économies possibles en € par an, calculées sur la vraie consommation, et mois comparé au précédent.
- Réglages dans Home Assistant : prises déjà mesurées, clim / pompe à chaleur et son compteur, frigo, compteurs estimés.
- Tout se corrige : renommer, supprimer, fusionner, séparer, retirer du tableau Énergie, annuler.
- Désinstallation propre : supprimer l'intégration efface ses capteurs, ses lignes du tableau Énergie, leurs statistiques et sa base de données.
- 100 % local : aucun compte, aucun serveur, aucune donnée envoyée.
