"""Original comprehension exercises for the full-length practice route."""
from random import Random

# Updated formats in the FEI specification, with individual items per exercise.
FORMATS = {
    "A1": ((4, 4, 4, 4, 5), (5, 5, 5, 5), (20, 30, 30, 7), 10),
    "A2": ((6, 6, 4, 6), (6, 6, 6, 5), (25, 30, 45, 8), 10),
    "B1": ((6, 7, 7), (18, 6, 6), (25, 45, 45, 15), 10),
    "B2": ((6, 6, 8), (7, 7, 6), (30, 60, 60, 20), 30),
    "C1": ((11, 6), (15,), (40, 50, 150, 30), 60),
    "C2": ((), (), (30, 210), 60),
}

ADDITIONAL = [
    "bibliobus", "Médiathèque Itinérante", "vendredi à 15 h", "le parvis de la mairie",
    "11 euros", "le formulaire signé", "le service culturel", "une inscription sur place",
    "le véhicule est en réparation", "service culturel en milieu rural", "bibliobus intercommunal",
    "les habitants éloignés des centres", "les arrêts sont encore trop espacés",
    "ajouter un passage en fin de journée", "relever les emprunts à chaque arrêt",
    "les visites augmentent dans les communes sans bibliothèque",
    "les horaires sont difficiles pour les personnes qui travaillent loin",
    "un arrêt tardif permettrait de comparer les usages",
]

BASIC = (
    (2, "Quand a lieu le rendez-vous ?"), (3, "À quel endroit faut-il aller ?"),
    (4, "Quel tarif est indiqué ?"), (5, "Que faut-il apporter ?"),
    (6, "Où s’inscrire ?"), (7, "Quelle autre solution est proposée ?"),
    (8, "Quelle est la raison du changement ?"),
)
ADVANCED = (
    (10, "Quelle mesure est examinée ?"), (11, "Quel public est visé en priorité ?"),
    (15, "Quelle observation appuie la mise en place de la mesure ?"),
    (16, "Quel constat amène à nuancer le bilan ?"),
    (12, "Quel risque doit être surveillé ?"), (13, "Quel ajustement est envisagé ?"),
    (14, "Que faudrait-il faire pour évaluer la mesure ?"),
    (17, "Quelle piste supplémentaire est annoncée ?"), (9, "Sur quel thème porte le projet ?"),
)
C1_ANALYSIS = (
    ("À quoi faut-il comparer le résultat initial ?", "À une situation de départ décrite selon la même méthode.", "À une prévision calculée après l’essai.", "À la seule opinion des responsables."),
    ("Pourquoi deux observations apparemment opposées peuvent-elles être compatibles ?", "Elles peuvent concerner des publics différents.", "Elles utilisent nécessairement la même unité.", "Elles ont été faites par la même personne."),
    ("Pourquoi combiner chiffres et entretiens ?", "Ils éclairent respectivement les tendances et les raisons individuelles.", "Ils rendent le désaccord impossible.", "Ils permettent d’éviter de décrire la méthode."),
    ("Que signifie le silence de certaines personnes ?", "Il ne permet pas d’inférer leur accord.", "Il prouve qu’elles approuvent la mesure.", "Il montre qu’elles n’en ont pas entendu parler."),
    ("Que permet une date de réexamen ?", "Adapter le dispositif à la lumière des faits.", "Reporter la collecte des données à la fin.", "Garantir que la mesure restera en vigueur."),
    ("Quel principe traverse l’analyse ?", "Un bénéfice moyen doit être confronté aux conditions réelles d’accès.", "Une mesure doit être adoptée dès le premier résultat favorable.", "Les difficultés individuelles rendent toute mesure inutile."),
)


def short_source(s, listening, genre, basic):
    if basic:
        if listening and genre == 1:
            lead = f"— Bonjour, c’est bien {s[1]} ? — Oui, je vous écoute. — Est-ce que le rendez-vous a changé ? — Oui."
        elif listening:
            lead = f"Bonjour, ici {s[1]}. Voici votre annonce."
        elif genre == 1:
            lead = f"Courriel de {s[1]} — Votre réservation est confirmée."
        else:
            lead = f"{s[1]} — Informations pratiques"
        return (f"{lead} Le rendez-vous est {s[2]}. Le lieu est le suivant : {s[3]}. "
                f"Le tarif est de {s[4]}. Apportez {s[5]}. Pour l’inscription, contactez ce service : {s[6]}. "
                f"Autre possibilité : {s[7]}. Le programme a changé pour cette raison : {s[8]}.")
    lead = (f"— Pourquoi ce débat sur « {s[9]} » ? — Nous examinons « {s[10]} »."
            if listening else f"Le débat sur « {s[9]} » porte sur une mesure précise : « {s[10]} ».")
    return (f"{lead} Le dispositif vise en priorité {s[11]}. Un premier résultat est encourageant : {s[15]}. "
            f"Un constat en limite la portée : {s[16]}. Un risque demeure : {s[12]}. "
            f"Le comité propose de {s[13]} et recommande de {s[14]}. Il avance enfin une autre piste : {s[17]}.")


def analysis(s):
    return (
        f"Le projet « {s[10]} » répond au problème de « {s[9]} ». Il vise en priorité {s[11]}. Définir le public est une décision substantielle : le service doit savoir quel obstacle il cherche à lever, dans quelles circonstances il survient et qui peut en témoigner. Un objectif tel que « mieux accueillir le public » ne suffit donc pas à orienter l’action. Il faut expliciter les situations auxquelles la mesure doit répondre et celles qui nécessitent d’autres moyens.",
        f"Les responsables invoquent une observation : {s[15]}. Cette évolution justifie l’examen du projet, mais son origine n’est pas établie pour autant. Une campagne d’information peut expliquer une partie du résultat. Le calendrier, la disponibilité du personnel ou une modification du prix peuvent aussi changer les usages. Il faut comparer le résultat à une situation de départ décrite selon la même méthode, sous peine de confondre l’effet de l’action et celui du contexte.",
        f"Un second constat nuance l’analyse : {s[16]}. Les deux observations peuvent être compatibles si elles concernent des publics différents. Une moyenne favorable ne garantit pas que l’accès s’améliore pour les personnes initialement visées. Il faut examiner la répartition du bénéfice, mais aussi le cas de ceux qui renoncent avant d’apparaître dans les chiffres. Leur absence constitue un problème d’observation et ne prouve pas qu’ils n’ont pas besoin du service.",
        f"La décision doit aussi anticiper une difficulté pratique : {s[12]}. Un dispositif vit dans les tâches ordinaires que l’on confie aux équipes, comme répondre aux demandes, expliquer les conditions et signaler les incidents. Si personne ne sait qui doit accomplir ces tâches, quelques volontaires peuvent provisoirement compenser le défaut d’organisation. Le résultat dépend alors de personnes particulières et risque de disparaître lorsqu’elles changent d’affectation.",
        f"Une première réponse serait de {s[13]}. Un essai limité permet de moduler l’engagement. Encore faut-il en définir la durée et les conditions d’accès. Un essai très court attire principalement les plus informés ; un essai très long risque de devenir permanent sans discussion. Le calendrier de l’expérience fait donc partie de la décision et devrait être annoncé avec autant de clarté que l’objectif initial.",
        f"Le comité propose de {s[14]}. Cet indicateur offre une base commune, à condition que la méthode de collecte soit stable et connue. Une variation apparente peut venir d’une modification de la manière de compter. Avant de comparer des périodes, l’équipe doit décrire les demandes exclues du calcul, les changements d’organisation et les situations où le service a dû fonctionner autrement que prévu. La comparabilité est une condition du jugement.",
        f"Une autre piste est avancée : {s[17]}. Si elle est appliquée en même temps que toutes les autres modifications, elle peut rendre leur effet impossible à distinguer. Les étapes doivent être assez longues pour laisser apparaître un résultat, mais assez distinctes pour permettre une comparaison. Ce choix oblige à accepter une progression moins spectaculaire. Il rend en échange les décisions plus faciles à expliquer et à réviser.",
        "Les observations chiffrées et les entretiens ont des fonctions distinctes. Les chiffres identifient une tendance ; la parole d’un usager aide à comprendre les raisons d’un choix individuel. Un exemple marquant ne renseigne pas sur la fréquence d’un obstacle. Une moyenne, à son tour, ne dit pas pourquoi certaines personnes hésitent. Le bilan doit donc préciser quelles informations ont été vérifiées et lesquelles restent des hypothèses.",
        "La consultation sélectionne ses participants. Les personnes qui disposent de temps ou connaissent déjà les services prennent plus facilement la parole. Le silence d’autres personnes ne permet pas d’inférer leur accord. Diversifier les horaires et les moyens de s’exprimer peut corriger une partie du biais, à condition de reconnaître les cas qui demeurent difficiles à atteindre. Une consultation honnête indique où elle éclaire la décision et où elle ne suffit pas.",
        "L’évaluation doit également considérer le coût au-delà de l’achat initial. Le suivi exige du temps, des outils et des interlocuteurs que les équipes puissent joindre. Ces dépenses ne sont pas accessoires si elles conditionnent l’accès promis. Il revient aux responsables d’expliquer quels moyens sont dédiés au dispositif et ce qui s’arrêtera si ces moyens ne peuvent pas être maintenus.",
        "Dans plusieurs quartiers, une règle commune facilite la compréhension de l’offre. Les difficultés peuvent cependant varier selon les horaires, la distance et la disponibilité des équipes. Une règle identique peut ainsi produire des effets différents. Il faut conserver des objectifs comparables tout en permettant des adaptations justifiées. Ces différences, si elles sont documentées, constituent une occasion d’apprendre plutôt qu’un motif de nier les résultats.",
        "L’accès à une information claire ne dispense pas de prévoir un interlocuteur. Une personne qui reçoit une réponse inattendue doit savoir comment obtenir une explication et comment demander un réexamen. Un service sans voie de recours oblige à recommencer la démarche ou à abandonner. L’expérience doit donc renseigner sur la qualité des réponses aussi bien que sur le volume des demandes traitées.",
        "Les acteurs du débat définissent rarement la réussite de la même manière. L’un privilégie le nombre d’usagers, un autre la simplicité, un troisième la continuité du service. Il vaut mieux publier ces divergences que les fondre dans un score unique. Un objectif explicite entraîne une conséquence pratique : il permet d’annoncer à l’avance ce qui conduira à poursuivre, à modifier ou à arrêter l’expérience.",
        "La date de réexamen doit être fixée avant le lancement. Sinon, une mesure provisoire peut s’installer par habitude. À cette date, les responsables devraient publier un bilan compréhensible, laisser aux usagers le temps de réagir et indiquer quelles modifications sont envisageables. Le réexamen réduit l’incertitude pour les bénéficiaires et préserve la possibilité d’adapter la décision à la lumière des faits.",
        "Au terme de l’essai, il faut distinguer les changements réversibles de ceux qui engagent durablement le service. Une organisation provisoire des horaires peut être modifiée assez facilement. Un équipement coûteux ou un contrat pluriannuel doit être apprécié à une autre échelle. Cette distinction n’empêche pas l’action : elle aide à choisir les décisions que l’on peut prendre avec les éléments disponibles et celles qui doivent être documentées davantage.",
        "Un autre service pourrait refaire l’expérience en appliquant la même procédure à son propre public. Cette démarche a plus de valeur qu’une comparaison brute des résultats, car elle oblige à décrire les conditions de départ. Si les effets divergent, les équipes peuvent rechercher ce qui a changé. Si les obstacles se ressemblent, elles peuvent mutualiser une partie de la réponse. Ce travail transforme l’évaluation locale en connaissance transmissible.",
        "Un projet peut enfin produire des enseignements utiles même si la mesure principale est abandonnée. Une meilleure information peut rester en place, des équipes peuvent conserver une manière plus fiable de recueillir les demandes et des usagers peuvent avoir identifié un interlocuteur qu’ils ne connaissaient pas. Ces acquis indirects doivent être explicités sans servir à masquer un échec. Ils révèlent parfois une solution plus ajustée que le projet de départ.",
        "La conclusion doit rester proportionnée aux preuves. Un bénéfice moyen doit être confronté aux conditions réelles d’accès, aux efforts consentis et aux effets pour les personnes visées. L’action n’exige pas de certitude absolue, mais elle exige de distinguer les résultats établis des promesses. La valeur d’un projet tient autant à ce qu’il accomplit qu’à la manière dont il permet de corriger lucidement ses limites.",
        f"Pour le prochain bilan sur « {s[9]} », le comité a donc intérêt à consigner les observations, à publier les hypothèses et à préciser les conditions de comparaison. Expliquer la méthode ne rendra pas les choix incontestables, mais rendra le désaccord plus précis. Les représentants des usagers pourront alors discuter les priorités, et les équipes pourront signaler les contraintes qu’une analyse trop générale risque de négliger.",
        "La décision finale gagne à énoncer les différentes options en termes concrets : ce qui serait maintenu, ce qui serait changé, qui en serait chargé et à quelle date l’effet attendu serait vérifié. Sans ce niveau de détail, les conclusions restent faciles à approuver mais difficiles à appliquer. Une décision publique peut être prudente et ambitieuse à la fois si elle expose les éléments qui permettront aux intéressés d’en demander la révision.",
        "Cette procédure laisse place à une appréciation qualitative. Il peut être légitime de maintenir un service utilisé par peu de personnes s’il répond à un besoin important qu’aucune autre solution ne couvre. Un décideur doit alors expliquer le poids accordé à ce besoin et la manière dont il compte en mesurer l’évolution. Le débat porte sur des raisons qui peuvent être discutées, plutôt que sur une opposition abstraite entre rendement et égalité.",
        "Par ailleurs, les équipes doivent pouvoir indiquer quelles tâches demandent de nouvelles compétences. Décrire le rôle du personnel dans une note de service est un premier pas, mais l’expérimentation doit vérifier si le temps et la formation prévus suffisent. Une mesure soutenue en principe peut échouer parce que ses conditions de fonctionnement n’ont pas été prévues. Le bilan doit distinguer cette difficulté d’un éventuel défaut de la mesure elle-même.",
        "Un retour public sur les décisions prises aide enfin à maintenir la confiance. Les participants devraient comprendre quelles observations ont pesé sur le résultat, lesquelles appellent une enquête complémentaire et lesquelles signalent des différences de valeur plutôt que de fait. La publication ne remplace pas la discussion, mais elle en prolonge les effets en permettant à de nouveaux interlocuteurs d’entrer dans le débat sans devoir reconstituer tout l’historique du projet.",
    )


def shuffled_question(prompt, answer, wrong, rng):
    choices = [answer, *wrong]
    rng.shuffle(choices)
    return prompt, choices, choices.index(answer)


def from_context(prompt, key, context, bank, rng):
    answer = context[key]
    wrong = sorted({other[key] for other in bank} - {answer})
    return shuffled_question(prompt, answer, rng.sample(wrong, 2), rng)


def groups(level, counts, bank, number, listening):
    for group, count in enumerate(counts):
        start = (number - 1 + group + 3 * int(listening)) % len(bank)
        pool = [bank[(start + offset * 5) % len(bank)] for offset in range(len(bank))]
        rng = Random(f"{level}-{number}-{listening}-{group}")
        basic = level in ("A1", "A2")
        if level == "C1" and (not listening or group == 0):
            source = analysis(pool[0])
            document = "\n\n".join(source[:14] if listening else source)
            questions = [from_context(prompt, key, pool[0], bank, rng) for key, prompt in ADVANCED]
            indices = (0, 1) if listening else range(6)
            questions.extend(shuffled_question(prompt, answer, (wrong1, wrong2), rng)
                             for prompt, answer, wrong1, wrong2 in (C1_ANALYSIS[i] for i in indices))
            assert len(questions) == count
            yield [(document, questions)]
            continue
        if (level == "A2" and listening and group == 0):
            widths = (1,) * count
        elif level == "A2":
            widths = (2, 2, count - 4) if count > 4 else (2, 2)
        elif level == "B1" and not listening and group == 0:
            widths = (4, 4, 5, 5)
        elif level in ("B2", "C1") and group == len(counts) - 1:
            widths = (2, 3, 3) if count == 8 else (2, 2, 2)
        else:
            widths = (count,)
        documents = []
        for index, width in enumerate(widths):
            context = pool[index]
            genre = (group + index) % 3
            specs = BASIC if basic else ADVANCED
            offset = (number + index + group) % len(specs)
            selected = (specs + specs)[offset:offset + width]
            questions = [from_context(prompt, key, context, bank, rng) for key, prompt in selected]
            documents.append((short_source(context, listening, genre, basic), questions))
        assert sum(len(questions) for _, questions in documents) == count
        yield documents
