"""Textes affichés dans la langue de Home Assistant : noms de capteurs, conseils, classement.

Le texte français sert de clé, comme dans le panneau (frontend/localization.js). Les noms enregistrés et les
identifiants des capteurs ne changent jamais : seul l'affichage est traduit.
D'après la traduction allemande de fc2800.
"""
import re

LANGS = ("en", "de", "es", "it", "nl", "pt")

# français: (anglais, allemand, espagnol, italien, néerlandais, portugais)
APPLIANCES = {
    "Douche (chauffe-eau)": ("Shower (water heater)", "Dusche (Warmwasserbereiter)", "Ducha (calentador de agua)", "Doccia (scaldabagno)", "Douche (boiler)", "Duche (termoacumulador)"),
    "Four": ("Oven", "Backofen", "Horno", "Forno", "Oven", "Forno"),
    "Micro-ondes": ("Microwave", "Mikrowelle", "Microondas", "Microonde", "Magnetron", "Micro-ondas"),
    "Bouilloire": ("Kettle", "Wasserkocher", "Hervidor", "Bollitore", "Waterkoker", "Chaleira"),
    "Frigo": ("Fridge", "Kühlschrank", "Nevera", "Frigorifero", "Koelkast", "Frigorífico"),
    "Chauffage salle de bain": ("Bathroom heater", "Badheizung", "Calefactor del baño", "Stufa del bagno", "Badkamerkachel", "Aquecedor da casa de banho"),
    "Lave-linge": ("Washing machine", "Waschmaschine", "Lavadora", "Lavatrice", "Wasmachine", "Máquina de lavar roupa"),
    "Sèche-linge": ("Tumble dryer", "Wäschetrockner", "Secadora", "Asciugatrice", "Droger", "Máquina de secar roupa"),
    "Lave-vaisselle": ("Dishwasher", "Geschirrspüler", "Lavavajillas", "Lavastoviglie", "Vaatwasser", "Máquina de lavar louça"),
    "Plaques de cuisson": ("Hob", "Kochfeld", "Placa de cocina", "Piano cottura", "Kookplaat", "Placa de cozinha"),
    "Aspirateur": ("Vacuum cleaner", "Staubsauger", "Aspiradora", "Aspirapolvere", "Stofzuiger", "Aspirador"),
    "Fer à repasser": ("Iron", "Bügeleisen", "Plancha", "Ferro da stiro", "Strijkijzer", "Ferro de engomar"),
    "Sèche-cheveux": ("Hair dryer", "Haartrockner", "Secador de pelo", "Asciugacapelli", "Föhn", "Secador de cabelo"),
    "Grille-pain": ("Toaster", "Toaster", "Tostadora", "Tostapane", "Broodrooster", "Torradeira"),
    "Cafetière": ("Coffee maker", "Kaffeemaschine", "Cafetera", "Macchina del caffè", "Koffiezetapparaat", "Máquina de café"),
    "Climatisation": ("Air conditioner", "Klimaanlage", "Aire acondicionado", "Climatizzatore", "Airconditioning", "Ar condicionado"),
}
LABELS = {
    "Groupe {}": ("Group {}", "Gruppe {}", "Grupo {}", "Gruppo {}", "Groep {}", "Grupo {}"),
    " (niveau bas)": (" (low setting)", " (niedrige Stufe)", " (nivel bajo)", " (livello basso)", " (lage stand)", " (nível baixo)"),
    "Appareil reconnu": ("Recognised appliance", "Erkanntes Gerät", "Aparato reconocido", "Apparecchio riconosciuto", "Herkend apparaat", "Aparelho reconhecido"),
    "en marche": ("running", "in Betrieb", "en marcha", "in funzione", "aan", "em funcionamento"),
    "programme en cours": ("programme running", "Programm läuft", "programa en curso", "programma in corso", "programma bezig", "programa em curso"),
    "puissance": ("power", "Leistung", "potencia", "potenza", "vermogen", "potência"),
    "puissance du programme": ("programme power", "Programmleistung", "potencia del programa", "potenza del programma", "vermogen van het programma", "potência do programa"),
    "énergie": ("energy", "Energie", "energía", "energia", "energie", "energia"),
    "Catégorie": ("Category", "Kategorie", "Categoría", "Categoria", "Categorie", "Categoria"),
    "Électroménager": ("Household appliances", "Haushaltsgeräte", "Electrodomésticos", "Elettrodomestici", "Huishoudelijke apparaten", "Eletrodomésticos"),
    "Prise partagée": ("Shared plug", "Gemeinsam genutzte Steckdose", "Enchufe compartido", "Presa condivisa", "Gedeelde stekker", "Tomada partilhada"),
    "Bilan par jour": ("Daily summary", "Tagesbilanz", "Balance diario", "Bilancio giornaliero", "Dagoverzicht", "Balanço diário"),
    "Classement : repartir de zéro": ("Reset ranking", "Rangliste zurücksetzen", "Reiniciar la clasificación", "Azzera la classifica", "Ranglijst opnieuw beginnen", "Repor a classificação a zero"),
    "Non identifié": ("Unidentified", "Nicht zugeordnet", "Sin identificar", "Non identificato", "Niet geïdentificeerd", "Não identificado"),
    "Non identifié coût": (
        "Unidentified consumption cost",
        "Kosten für nicht zugeordneten Verbrauch",
        "Coste sin identificar",
        "Costo non identificato",
        "Kosten niet geïdentificeerd",
        "Custo não identificado",
    ),
    "coût": ("cost", "Kosten", "coste", "costo", "kosten", "custo"),
    "Classement du mois": ("Monthly ranking", "Monatsrangliste", "Clasificación del mes", "Classifica del mese", "Ranglijst van de maand", "Classificação do mês"),
    "Frigo (estimé)": ("Fridge (estimated)", "Kühlschrank (geschätzt)", "Nevera (estimada)", "Frigorifero (stimato)", "Koelkast (geschat)", "Frigorífico (estimado)"),
    "Frigo (estimé) coût": (
        "Fridge cost (estimated)",
        "Kühlschrankkosten (geschätzt)",
        "Coste de la nevera (estimado)",
        "Costo frigorifero (stimato)",
        "Kosten koelkast (geschat)",
        "Custo do frigorífico (estimado)",
    ),
    "Veilles permanentes": ("Continuous standby consumption", "Ständiger Standby-Verbrauch", "Consumo permanente", "Consumi sempre attivi", "Continu verbruik", "Consumo permanente"),
    "Veilles permanentes coût": ("Standby cost", "Standby-Kosten", "Coste del consumo permanente", "Costo dei consumi sempre attivi", "Kosten continu verbruik", "Custo do consumo permanente"),
    "Climatisation puissance moyenne": (
        "Average air conditioner power",
        "Mittlere Leistung der Klimaanlage",
        "Potencia media del aire acondicionado",
        "Potenza media del climatizzatore",
        "Gemiddeld vermogen airconditioning",
        "Potência média do ar condicionado",
    ),
    "Économies possibles par an": (
        "Potential annual savings",
        "Mögliche jährliche Einsparungen",
        "Ahorro posible al año",
        "Risparmio possibile all'anno",
        "Mogelijke besparing per jaar",
        "Poupança possível por ano",
    ),
    "Conseil n°": ("Saving tip ", "Spartipp ", "Consejo n.º ", "Consiglio n. ", "Tip ", "Conselho n.º"),
    "Ce mois-ci comparé au précédent": (
        "Change from last month",
        "Vergleich zum Vormonat",
        "Este mes comparado con el anterior",
        "Questo mese rispetto al precedente",
        "Deze maand vergeleken met de vorige",
        "Este mês comparado com o anterior",
    ),
    "PC allumé au repos": ("Idle PC", "PC im Leerlauf", "PC encendido en reposo", "PC acceso a riposo", "Pc aan zonder gebruik", "PC ligado em repouso"),
    "aujourd'hui": ("today", "heute", "hoy", "oggi", "vandaag", "hoje"),
    "hier": ("yesterday", "gestern", "ayer", "ieri", "gisteren", "ontem"),
    "le {0:%d/%m}": ("on {0:%d/%m}", "am {0:%d.%m.}", "el {0:%d/%m}", "il {0:%d/%m}", "op {0:%d-%m}", "a {0:%d/%m}"),
    "depuis le {0.day} {1} à {0.hour} h {0.minute:02d}": (
        "since {0.day} {1}, {0:%H:%M}",
        "seit {0.day}. {1}, {0:%H:%M} Uhr",
        "desde el {0.day} de {1} a las {0:%H:%M}",
        "dal {0.day} {1} alle {0:%H:%M}",
        "sinds {0.day} {1} om {0:%H:%M}",
        "desde {0.day} de {1} às {0:%H:%M}",
    ),
    "janvier": ("January", "Januar", "enero", "gennaio", "januari", "janeiro"),
    "février": ("February", "Februar", "febrero", "febbraio", "februari", "fevereiro"),
    "mars": ("March", "März", "marzo", "marzo", "maart", "março"),
    "avril": ("April", "April", "abril", "aprile", "april", "abril"),
    "mai": ("May", "Mai", "mayo", "maggio", "mei", "maio"),
    "juin": ("June", "Juni", "junio", "giugno", "juni", "junho"),
    "juillet": ("July", "Juli", "julio", "luglio", "juli", "julho"),
    "août": ("August", "August", "agosto", "agosto", "augustus", "agosto"),
    "septembre": ("September", "September", "septiembre", "settembre", "september", "setembro"),
    "octobre": ("October", "Oktober", "octubre", "ottobre", "oktober", "outubro"),
    "novembre": ("November", "November", "noviembre", "novembre", "november", "novembro"),
    "décembre": ("December", "Dezember", "diciembre", "dicembre", "december", "dezembro"),
    "Laver à 30 °C au lieu de 40 °C (le linge du quotidien sort aussi propre) : chauffer l'eau, c'est l'essentiel de sa consommation.": (
        "Wash everyday laundry at 30 °C instead of 40 °C. Heating the water accounts for most of the energy used.",
        "Für Alltagswäsche reichen oft 30 °C statt 40 °C. Das Aufheizen des Wassers verbraucht besonders viel Energie.",
        "Lavar a 30 °C en vez de 40 °C: la ropa de diario sale igual de limpia. Calentar el agua es la mayor parte del consumo.",
        "Lavare a 30 °C invece che a 40 °C: la biancheria di tutti i giorni esce altrettanto pulita. Scaldare l'acqua è la parte principale del consumo.",
        "Was op 30 °C in plaats van 40 °C: dagelijkse was wordt even schoon. Het water verwarmen kost de meeste energie.",
        "Lavar a 30 °C em vez de 40 °C: a roupa do dia a dia sai igualmente limpa. Aquecer a água é a maior parte do consumo.",
    ),
    "un tiers de moins en lavant à 30 °C": (
        "one third less energy at 30 °C",
        "ein Drittel weniger Verbrauch bei 30 °C",
        "un tercio menos lavando a 30 °C",
        "un terzo in meno lavando a 30 °C",
        "een derde minder bij wassen op 30 °C",
        "um terço a menos lavando a 30 °C",
    ),
    "Le programme Éco : plus long, mais il chauffe moins l'eau. Et toujours bien plein.": (
        "Run a full load on the eco programme. It takes longer and heats the water to a lower temperature.",
        "Belade den Geschirrspüler vollständig und wähle das Eco-Programm. Es läuft länger und erwärmt das Wasser weniger stark.",
        "El programa Eco: dura más, pero calienta menos el agua. Y siempre bien lleno.",
        "Il programma Eco: dura di più, ma scalda meno l'acqua. E sempre a pieno carico.",
        "Het Eco-programma: duurt langer, maar verwarmt het water minder. En altijd goed vol.",
        "O programa Eco: demora mais, mas aquece menos a água. E sempre bem cheia.",
    ),
    "30 % de moins en programme Éco": (
        "30% less energy on the eco programme",
        "30 % weniger Verbrauch im Eco-Programm",
        "30 % menos con el programa Eco",
        "30 % in meno con il programma Eco",
        "30 % minder met het Eco-programma",
        "30 % a menos com o programa Eco",
    ),
    "L'éteindre 5 à 10 min avant la fin (il reste chaud), et éviter d'ouvrir la porte pendant la cuisson.": (
        "Switch the oven off 5 to 10 minutes early to use the residual heat. Keep the door closed while cooking.",
        "Nutze die Restwärme und schalte den Backofen 5 bis 10 Minuten früher aus. Halte die Tür möglichst geschlossen.",
        "Apagarlo de 5 a 10 min antes del final (sigue caliente) y evitar abrir la puerta durante la cocción.",
        "Spegnerlo 5-10 min prima della fine (resta caldo) ed evitare di aprire lo sportello durante la cottura.",
        "Zet hem 5 tot 10 min eerder uit (hij blijft warm) en open de deur zo min mogelijk tijdens het bakken.",
        "Desligá-lo 5 a 10 min antes do fim (continua quente) e evitar abrir a porta durante a cozedura.",
    ),
    "10 % de moins par cuisson": (
        "10% less energy per use",
        "10 % weniger Verbrauch pro Backvorgang",
        "10 % menos por cocción",
        "10 % in meno per cottura",
        "10 % minder per keer",
        "10 % a menos por cozedura",
    ),
    "Ne faire chauffer que l'eau dont tu as besoin (une tasse = 25 cl).": (
        "Boil only as much water as you need. A cup holds about 250 ml.",
        "Erhitze nur so viel Wasser, wie du brauchst. Eine Tasse fasst etwa 250 ml.",
        "Calentar solo el agua que necesitas (una taza = 25 cl).",
        "Scaldare solo l'acqua che serve (una tazza = 25 cl).",
        "Kook alleen het water dat je nodig hebt (een kop = 25 cl).",
        "Aquecer só a água de que precisas (uma chávena = 25 cl).",
    ),
    "un quart d'eau chauffée en moins": (
        "boil a quarter less water",
        "ein Viertel weniger Wasser erhitzen",
        "una cuarta parte menos de agua calentada",
        "un quarto d'acqua scaldata in meno",
        "een kwart minder water koken",
        "um quarto a menos de água aquecida",
    ),
    "{} W jour et nuit, soit {} € par an": (
        "{} W around the clock, costing €{} per year",
        "{} W rund um die Uhr, das sind {} € pro Jahr",
        "{} W día y noche, es decir, {} € al año",
        "{} W giorno e notte, cioè {} € all'anno",
        "{} W dag en nacht, dus {} € per jaar",
        "{} W dia e noite, ou seja, {} € por ano",
    ),
    "Une multiprise à interrupteur (ou une prise connectée) derrière la télé et sa box : chaque 10 W coupés la nuit et en journée font gagner {} € par an. Elle coûte 10 à 15 € : rentabilisée en moins d'un an.": (
        "Use a switched power strip for the TV and set-top box. Every 10 W saved continuously cuts annual costs by €{}. A power strip costs about €10 to €15.",
        "Schalte Fernseher und Receiver über eine schaltbare Steckdosenleiste aus. Je 10 W dauerhaft eingesparter Leistung sparst du {} € im Jahr. Eine Leiste kostet etwa 10 bis 15 €.",
        "Una regleta con interruptor (o un enchufe inteligente) detrás de la tele y su decodificador: cada 10 W menos día y noche ahorran {} € al año. Cuesta de 10 a 15 €.",
        "Una ciabatta con interruttore (o una presa smart) dietro TV e decoder: ogni 10 W tolti giorno e notte fanno risparmiare {} € all'anno. Costa 10-15 €.",
        "Een stekkerdoos met schakelaar (of slimme stekker) achter de tv en de mediabox: elke 10 W die dag en nacht wegvalt, bespaart {} € per jaar. Kost 10 tot 15 €.",
        "Uma extensão com interruptor (ou uma tomada inteligente) atrás da TV e da box: cada 10 W cortados dia e noite poupam {} € por ano. Custa 10 a 15 €.",
    ),
    "si la moitié de ces veilles peut être coupée": (
        "if half the standby consumption can be avoided",
        "wenn die Hälfte des Standby-Verbrauchs entfällt",
        "si se puede cortar la mitad de este consumo",
        "se si può eliminare metà di questi consumi",
        "als de helft van dit verbruik weg kan",
        "se metade deste consumo puder ser cortada",
    ),
    "{:.1f} h par jour vers 80 W sans jeu, soit {} € par an": (
        "{:.1f} hours a day at about 80 W when idle, costing €{} per year",
        "{:.1f} Std. täglich bei etwa 80 W im Leerlauf, das sind {} € pro Jahr",
        "{:.1f} h al día a unos 80 W sin jugar, es decir, {} € al año",
        "{:.1f} h al giorno a circa 80 W senza giocare, cioè {} € all'anno",
        "{:.1f} u per dag rond 80 W zonder te gamen, dus {} € per jaar",
        "{:.1f} h por dia a cerca de 80 W sem jogar, ou seja, {} € por ano",
    ),
    "Régler la mise en veille automatique après 15 min sans utilisation (Windows : Paramètres → Système → Alimentation).": (
        "Set the PC to sleep after 15 minutes of inactivity. In Windows, open Settings → System → Power.",
        "Aktiviere den Energiesparmodus nach 15 Minuten Inaktivität. Unter Windows findest du ihn unter Einstellungen → System → Stromversorgung.",
        "Activar la suspensión automática tras 15 min sin uso (Windows: Configuración → Sistema → Inicio/apagado).",
        "Impostare la sospensione automatica dopo 15 min di inattività (Windows: Impostazioni → Sistema → Alimentazione).",
        "Stel de slaapstand in na 15 min zonder gebruik (Windows: Instellingen → Systeem → Energie).",
        "Ativar a suspensão automática após 15 min sem utilização (Windows: Definições → Sistema → Energia).",
    ),
    "si la moitié de ces heures était sans toi devant": (
        "if the PC is unused for half that time",
        "wenn der PC die Hälfte der Zeit ungenutzt ist",
        "si la mitad de esas horas no estabas delante",
        "se per metà di queste ore non eri davanti al PC",
        "als je de helft van die uren er niet achter zat",
        "se em metade dessas horas não estavas à frente do PC",
    ),
    "≈ {:.0f} kWh par mois de chauffe, soit {} € par mois": (
        "About {:.0f} kWh per heating month, costing €{} a month",
        "Ca. {:.0f} kWh pro Heizmonat, das sind {} € im Monat",
        "≈ {:.0f} kWh al mes de calefacción, es decir, {} € al mes",
        "≈ {:.0f} kWh al mese di riscaldamento, cioè {} € al mese",
        "≈ {:.0f} kWh per maand aan verwarming, dus {} € per maand",
        "≈ {:.0f} kWh por mês de aquecimento, ou seja, {} € por mês",
    ),
    " ({:g} °C au lieu de {:g} °C)": (
        " ({:g} °C instead of {:g} °C)",
        " ({:g} °C statt {:g} °C)",
        " ({:g} °C en vez de {:g} °C)",
        " ({:g} °C invece di {:g} °C)",
        " ({:g} °C in plaats van {:g} °C)",
        " ({:g} °C em vez de {:g} °C)",
    ),
    "Régler 1 °C plus bas{} : environ 7 % de chauffage en moins (ADEME). La nuit ou en ton absence, 16-17 °C suffisent.": (
        "Lowering the setpoint by 1 °C{} saves about 7% in heating energy according to ADEME. Consider 16 to 17 °C at night or when away.",
        "Eine um 1 °C niedrigere Solltemperatur{} spart laut ADEME etwa 7 % Heizenergie. Prüfe, ob nachts oder bei Abwesenheit 16 bis 17 °C genügen.",
        "Ajustar 1 °C menos{}: alrededor de un 7 % menos de calefacción (ADEME). De noche o cuando no estás, bastan 16-17 °C.",
        "Impostare 1 °C in meno{}: circa il 7 % di riscaldamento in meno (ADEME). Di notte o quando sei fuori bastano 16-17 °C.",
        "Zet 1 °C lager{}: ongeveer 7 % minder verwarming (ADEME). 's Nachts of als je weg bent is 16-17 °C genoeg.",
        "Regular 1 °C a menos{}: cerca de 7 % menos de aquecimento (ADEME). À noite ou na tua ausência, bastam 16-17 °C.",
    ),
    "1 °C de moins, sur 5 mois de chauffe": (
        "1 °C lower over five heating months",
        "1 °C weniger in fünf Heizmonaten",
        "1 °C menos, en 5 meses de calefacción",
        "1 °C in meno, su 5 mesi di riscaldamento",
        "1 °C lager, over 5 stookmaanden",
        "1 °C a menos, em 5 meses de aquecimento",
    ),
    "{:.1f} fois par jour, {} min à {} W, soit {} € par an": (
        "{:.1f} times a day for {} minutes at {} W, costing €{} per year",
        "{:.1f} Mal täglich für {} Minuten bei {} W, das sind {} € im Jahr",
        "{:.1f} veces al día, {} min a {} W, es decir, {} € al año",
        "{:.1f} volte al giorno, {} min a {} W, cioè {} € all'anno",
        "{:.1f} keer per dag, {} min op {} W, dus {} € per jaar",
        "{:.1f} vezes por dia, {} min a {} W, ou seja, {} € por ano",
    ),
    "5 minutes de moins à chaque fois (l'allumer juste avant la douche, l'éteindre en sortant).": (
        "Switch the heater on just before showering and off when leaving the bathroom to save five minutes per use.",
        "Schalte die Heizung erst kurz vor dem Duschen ein und beim Verlassen des Bads aus. So kannst du je Nutzung fünf Minuten sparen.",
        "5 minutos menos cada vez (encenderlo justo antes de la ducha, apagarlo al salir).",
        "5 minuti in meno ogni volta (accenderla appena prima della doccia, spegnerla uscendo).",
        "Elke keer 5 minuten korter (pas vlak voor het douchen aan, uit als je weggaat).",
        "5 minutos a menos de cada vez (ligá-lo mesmo antes do duche, desligá-lo ao sair).",
    ),
    "5 min de moins par utilisation": ("five minutes less per use", "fünf Minuten weniger pro Nutzung", "5 min menos por uso", "5 min in meno per utilizzo", "5 min minder per keer", "5 min a menos por uso"),
    "{:.1f} fois par semaine, {:.2f} € à chaque fois, soit {} € par an": (
        "{:.1f} times a week, €{:.2f} per use and €{} per year",
        "{:.1f} Mal pro Woche, {:.2f} € je Nutzung und {} € pro Jahr",
        "{:.1f} veces por semana, {:.2f} € cada vez, es decir, {} € al año",
        "{:.1f} volte alla settimana, {:.2f} € ogni volta, cioè {} € all'anno",
        "{:.1f} keer per week, {:.2f} € per keer, dus {} € per jaar",
        "{:.1f} vezes por semana, {:.2f} € de cada vez, ou seja, {} € por ano",
    ),
}
LABELS.update(APPLIANCES)
# Un appareil tapé à la main dans une autre langue est le même que son nom français (conseils, suivi, catégories).
CANONICAL = {v.casefold(): fr for fr, names in APPLIANCES.items() for v in (fr, *names)}
CANONICAL.update({
    "washer": "Lave-linge", "dryer": "Sèche-linge", "hob": "Plaques de cuisson", "cooktop": "Plaques de cuisson",
    "geschirrspülmaschine": "Lave-vaisselle", "spülmaschine": "Lave-vaisselle", "trockner": "Sèche-linge",
    "lavaplatos": "Lave-vaisselle", "vitrocerámica": "Plaques de cuisson", "afwasmachine": "Lave-vaisselle",
    "wasdroger": "Sèche-linge", "máquina de lavar": "Lave-linge",
})


def language(coord) -> str:
    """« fr », l'une des langues de LANGS, sinon l'anglais."""
    config = getattr(getattr(coord, "hass", None), "config", None)
    lang = str(getattr(config, "language", None) or "fr").lower().replace("_", "-").split("-")[0]
    return lang if lang == "fr" or lang in LANGS else "en"


def currency(coord) -> str:
    """La monnaie réglée dans Home Assistant (Paramètres → Système → Général)."""
    return getattr(getattr(getattr(coord, "hass", None), "config", None), "currency", None) or "EUR"


def _money(coord, key: str) -> str:
    """Les montants calculés (« {} € » ou « €{} ») dans la monnaie de la maison."""
    code = currency(coord)
    if code == "EUR":
        return key
    sign = {"USD": "$", "CAD": "$", "AUD": "$", "NZD": "$", "GBP": "£", "BRL": "R$"}.get(code, code)
    before = sign + " " if sign == code else sign
    key = re.sub(r"€(\{[^}]*\})", lambda m: before + m[1], key)
    return re.sub(r"(\{[^}]*\}) €", lambda m: f"{m[1]} {sign}", key)


def canonical(name):
    """Le nom français d'un appareil connu, écrit dans n'importe quelle langue ; un autre nom reste tel quel."""
    return CANONICAL.get((name or "").casefold(), name)


def text(coord, key: str, *args) -> str:
    lang = language(coord)
    if lang != "fr" and key in LABELS:
        key = LABELS[key][LANGS.index(lang)]
    if not args:
        return key
    value = _money(coord, key).format(*args)
    # virgule décimale, sauf en anglais (et sauf dans une date)
    return value if lang == "en" or ":%" in key else re.sub(r"(?<=\d)\.(?=\d)", ",", value)


def appliance_name(coord, name):
    """Le nom affiché : traduit si c'est un des appareils proposés par Empreinte, sinon celui de l'utilisateur."""
    return text(coord, name) if name in APPLIANCES else name


def display_name(coord, group):
    return appliance_name(coord, group["name"])


def category_name(coord, category):
    return text(coord, "Électroménager") if category["name"] == "Électroménager" else category["name"]
