# Contribuer à Empreinte

Merci ! Toute aide est la bienvenue : un retour sur un appareil mal reconnu, un nouveau type de compteur testé, une traduction ou du code.

## Signaler un problème

Ouvrez une [issue](https://github.com/nodyxstudio/empreinte-nilm-home-assistant/issues/new/choose) avec la version d'Empreinte, celle de Home Assistant, votre capteur de puissance et les lignes du journal qui mentionnent « empreinte ». Ne collez jamais de jeton, de mot de passe ou l'adresse de votre Home Assistant.

## Modifier le code

L'intégration est en Python pur, sans dépendance. L'interface est un module JavaScript sans étape de compilation.

```bash
git clone https://github.com/nodyxstudio/empreinte-nilm-home-assistant.git
cd empreinte-nilm-home-assistant
```

Les tests n'ont pas besoin de Home Assistant (il est imité par `tests/ha_stub.py`) :

```bash
python tests/test_scenarios.py
```

La liste complète est dans les [notes techniques](docs/TECHNIQUE.md#vérifier-lalgorithme). **Règle d'or : aucun score ne doit baisser.** Plusieurs tests rejouent des journées simulées et comparent à des références ; une modification qui en dégrade une n'est pas acceptée, même si elle améliore un cas particulier.

Pour voir l'interface sans Home Assistant : servez le dépôt en local (`python -m http.server`) et ouvrez `dev/mock.html?demo` (maison imaginaire générée par `dev/make_demo.py`).

## Proposer une modification

1. Une branche par sujet.
2. Les tests passent (ils tournent aussi tout seuls sur GitHub).
3. Une description claire de ce qui change pour l'utilisateur.

## Traduire

Le texte français sert de clé et de texte de secours. Trois endroits, avec les mêmes clés dans toutes les langues :

- `custom_components/empreinte/frontend/<langue>.js` : le panneau ;
- `custom_components/empreinte/labels.py` : les noms de capteurs, les appareils et les conseils ;
- `custom_components/empreinte/translations/<langue>.json` : les écrans de réglage.

Gardez les paramètres `{0}`, `{1}`… Un pluriel s'écrit `{0|jour|jours}` : le premier mot si la valeur vaut 1, sinon le second. Ne traduisez pas les identifiants internes.

**Corriger une traduction** : modifiez la phrase et ouvrez une demande de fusion, ou une simple issue avec la phrase et votre proposition. Les relectures par des personnes dont c'est la langue sont les bienvenues.

**Ajouter une langue** : créez les fichiers ci-dessus, ajoutez la langue dans `frontend/localization.js` (`LOCALES`) et `labels.py` (`LANGS`). Les tests signalent chaque phrase oubliée. Pour voir le résultat : `dev/mock.html?demo&lang=de`.

## Contact

Une question qui ne rentre pas dans une issue ? Écrivez à **nodyxstudio@gmail.com**.
