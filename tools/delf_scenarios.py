"""Adapt authored scenario facts to the tasks of each diploma level."""

def develop(level, row):
    (theme, venue, time, place, price, bring, booking, alternative, constraint,
     issue, measure, audience, risk, proposal, metric, a, b, c) = row

    def question(prompt, answer, clue):
        return "|".join((prompt, answer, clue))

    def task(prompt, model, *criteria):
        return [prompt, model, "|".join(criteria)]

    dossier = (f"Document A — Le service relève un bénéfice : {a}. Il envisage une extension.\n\n"
               f"Document B — Une association nuance ce bilan : {b}. Elle attire l’attention sur un risque : {risk}.\n\n"
               f"Document C — Le comité propose une piste : {c}. Il recommande de {metric}.")
    if level == "C2":
        speech = (f"Dans le débat sur « {issue} », on oppose souvent action et inaction. Or, la question porte aussi sur les modalités. "
                  f"Un premier constat plaide pour le projet : {a}. Un autre en limite la portée : {b}. "
                  f"La mesure peut donc produire un bénéfice tout en laissant de côté le public auquel elle était destinée, notamment {audience}. "
                  f"Avant de trancher, le comité propose de {metric}. Une mesure statistique n’abolira pas le désaccord, mais permettra d’expliciter les priorités.")
        return {
            "oral": task(speech + f"|Restituez la thèse du document et le rôle des deux constats. Prenez position sur « {measure} ». "
                         "En débat, répondez à un jury qui juge les indicateurs proposés insuffisants.",
                         f"Restitution — L’intervention oppose le bénéfice global à sa répartition : {a}, mais il faut aussi tenir compte de ce constat : {b}.\n\n"
                         f"Position — Je préconise de {proposal}. Pour le débat, je distinguerais les résultats moyens de ceux des publics visés et demanderais de {metric}.",
                         "자료의 논지를 자기 의견과 구분했는가?", "두 근거의 역할을 설명했는가?", "지표의 한계에 구체적으로 답했는가?"),
            "written": task(dossier + f"|Rédigez un rapport pour le conseil municipal sur « {measure} ». Mobilisez les trois sources et recommandez une décision révisable.",
                            f"Objet — Conditions de déploiement. Le bénéfice relevé par le service ne règle pas la difficulté soulevée par les usagers. "
                            f"Je propose de {proposal}, dans le cadre d’un essai limité. Le comité devra {metric}. "
                            f"Une extension devra répondre à cette difficulté précise : {risk}.",
                            "세 자료의 관점을 비교했는가?", "보고서 수신자에게 필요한 판단 기준이 있는가?", "결정을 재검토할 조건을 밝혔는가?"),
        }
    if level == "A1":
        return {
            "listen": [f"Bonjour, ici {venue}. Votre rendez-vous est {time}. Le prix est de {price}. Apportez {bring}, s’il vous plaît.",
                       question("Quand est le rendez-vous ?", time, "rendez-vous 다음에 요일과 시간이 나옵니다."),
                       question("Combien faut-il payer ?", price, "prix 다음의 금액입니다."),
                       question("Que faut-il apporter ?", bring, "Apportez는 가져오라는 지시입니다.")],
            "read": [f"{venue} — Horaire : {time}. Lieu : {place}. Tarif : {price}. Inscription : {booking}.",
                     question("Où est le rendez-vous ?", place, "Lieu가 장소 항목입니다."),
                     question("Quel est le tarif ?", price, "Tarif에서 요금을 확인합니다."),
                     question("Comment s’inscrire ?", booking, "Inscription에서 신청 방법을 확인합니다.")],
            "write": task(f"Pour une activité à {venue}, remplissez une fiche (nom, ville, téléphone). Écrivez ensuite à un ami : donnez l’heure, le lieu et ce qu’il doit apporter.",
                          f"Nom : Lina Martin. Ville : Lyon. Téléphone : 06 XX XX XX XX.\n\nSalut ! On se retrouve {time}. Le lieu, c’est {place}. Apporte {bring}, s’il te plaît !",
                          "양식의 필수 항목을 작성했는가?", "친구에게 시간·장소·준비물을 알려 줬는가?"),
            "speak": task(f"Présentez-vous. Posez des questions à un autre candidat sur ses loisirs. Puis, lors d’un jeu de rôle à {venue}, demandez le prix et l’heure.",
                          f"Bonjour, je m’appelle Lina. J’habite à Lyon. Qu’est-ce que tu aimes faire le samedi ?\n\nBonjour, je voudrais participer. Combien ça coûte ? C’est à quelle heure ?",
                          "자기소개, 질문 교환, 역할극을 각각 했는가?", "가격과 시간을 모두 물었는가?"),
        }
    if level == "A2":
        return {
            "listen": [f"Bonjour, ici {venue}. Le programme change : {constraint}. Nous proposons {alternative}. Le nouveau rendez-vous est {time}. Vous pouvez changer de date sans frais.",
                       question("Pourquoi le programme change-t-il ?", constraint, "프로그램 변경을 알린 직후 이유가 나옵니다."),
                       question("Quelle solution est proposée ?", alternative, "Nous proposons 뒤에 대안이 나옵니다."),
                       question("Que peut-on faire sans frais ?", "Changer de date.", "sans frais는 추가 비용이 없다는 뜻입니다.")],
            "read": [f"{venue} — Votre réservation pour {time} est confirmée. Rendez-vous à l’endroit suivant : {place}. Merci d’apporter {bring}. "
                     "Le paiement se fait sur place. En cas d’annulation, prévenez-nous avant le jour du rendez-vous pour libérer la place.",
                     question("Où faut-il se rendre ?", place, "Rendez-vous 다음의 장소입니다."),
                     question("Où paie-t-on ?", "Sur place.", "현장에서 결제한다는 안내입니다."),
                     question("Pourquoi faut-il prévenir si on annule ?", "Pour libérer la place.", "pour 뒤에 목적이 나옵니다.")],
            "write": task(f"Racontez en 60 mots minimum votre visite à {venue} et ce qui vous a plu. Ensuite, écrivez un message séparé de 60 mots minimum pour inviter un ami.",
                          f"Récit — J’ai visité un lieu consacré au thème « {theme} ». J’ai beaucoup aimé l’accueil.\n\nInvitation — Salut ! On pourrait se retrouver {time}. Tu voudrais venir avec moi ?",
                          "두 글을 분리했는가?", "경험은 과거 시제로, 초대는 일시와 함께 썼는가?"),
            "speak": task(f"Présentez vos loisirs. Racontez brièvement une sortie liée au thème « {theme} ». Puis, en jeu de rôle, trouvez une solution à ce problème : {constraint}.",
                          f"J’aime sortir le week-end. La dernière fois, je suis sorti avec des amis. Nous devons maintenant changer de programme. Et si nous demandions {alternative} ?",
                          "소개·경험 이야기·역할극을 나누었는가?", "대안을 제시하고 상대의 의견을 물었는가?"),
        }

    listening = {
        "B1": (f"Au départ, le comité avait prévu « {measure} ». Pendant la réunion, un problème a été soulevé : {risk}. "
               f"Le comité propose désormais de {proposal}. La décision définitive sera prise après l’essai.",
               question("Quelle mesure était prévue ?", measure, "Au départ가 처음 계획을 표시합니다."),
               question("Quel problème a été soulevé ?", risk, "un problème 뒤에 우려가 나옵니다."),
               question("Quand prendra-t-on la décision finale ?", "Après l’essai.", "마지막 문장의 순서에 주목하세요.")),
        "B2": (f"Les partisans de la mesure « {measure} » citent ce constat : {a}. Pourtant, un risque subsiste : {risk}. "
               f"Pour estimer la portée du dispositif, il faudrait {metric}. Étendre la mesure sans cette vérification rendrait le premier bilan trompeur.",
               question("Quel bénéfice est invoqué ?", a, "첫 문장이 지지 측의 근거입니다."),
               question("Qu’est-ce qui limite cette conclusion ?", risk, "Pourtant 뒤의 조건이 첫 판단을 제한합니다."),
               question("Quel suivi est proposé ?", metric, "il faudrait 뒤에서 제안된 검증 방법을 찾으세요.")),
        "C1": (f"Sur « {issue} », le nom même de la mesure laisse croire que le résultat est acquis. Le constat initial mérite attention : {a}. "
               f"Une observation distincte oblige toutefois à nuancer le diagnostic : {b}. Ce décalage devrait inciter le comité à {metric}. "
               "Un indicateur global pourrait en effet masquer des effets contraires dans certains groupes.",
               question("Quel présupposé l’intervenant critique-t-il ?", "Le nom de la mesure suppose son succès.", "첫 문장에서 제안 명칭과 성과를 구분하세요."),
               question("Quelle observation nuance le diagnostic ?", b, "toutefois 뒤의 보완 근거를 찾으세요."),
               question("Que peut masquer un indicateur global ?", "Des effets contraires selon les groupes.", "마지막 문장이 전체 지표의 한계를 설명합니다.")),
    }
    reading = [
        dossier,
        question("Quel bénéfice le document A met-il en avant ?", a, "첫 자료의 평가 근거입니다."),
        question("Quelle objection le document B oppose-t-il ?", b, "두 번째 자료가 첫 결론의 적용 범위를 제한합니다."),
        question("Comment le comité entend-il évaluer le projet ?", metric, "마지막 자료의 제안에서 구체적인 조치를 찾으세요."),
    ]
    if level == "B1":
        reading = [f"Le comité hésite entre deux formules. A : adopter « {measure} » immédiatement, sans essai. "
                   f"B : commencer par cette action, {proposal}, puis {metric}. Le comité cherche une action rapide dont il pourra vérifier les effets.",
                   question("Quelle formule répond à ces deux critères ?", "La formule B.", "B는 즉시 실행과 결과 검토를 함께 충족합니다."),
                   question("Comment la formule B sera-t-elle évaluée ?", metric, "puis 다음에 평가 단계가 나옵니다."),
                   question("Que ne prévoit pas la formule A ?", "Une période d’essai.", "sans essai가 두 제안을 구분합니다.")]
    if level == "C1":
        write = task("Rédigez une synthèse neutre du dossier de lecture de ce set, puis un texte distinct défendant un critère d’évaluation.",
                     f"Synthèse — Le service privilégie un bénéfice observé. L’association rappelle cependant cette limite : {b}. Le comité propose un suivi pour éclairer l’arbitrage.\n\n"
                     f"Avis — Je recommande de {metric} avant de généraliser la mesure.",
                     "자료를 공통 쟁점으로 종합했는가?", "개인 의견과 종합문을 분리했는가?")
        speak = task(f"À partir du dossier de lecture de ce set, préparez un exposé sur « {issue} ». Le jury demande si un résultat positif suffit à étendre la mesure.",
                     f"Les sources distinguent l’efficacité moyenne et l’accès des publics visés. L’observation suivante nuance le premier bilan : {b}. "
                     f"Je défendrais une extension progressive à condition de {metric}.",
                     "자료를 근거로 자기 논지를 구성했는가?", "심사위원의 질문에 구체적인 조건을 붙였는가?")
    else:
        minimum = 160 if level == "B1" else 250
        write = task(f"Écrivez au conseil municipal un texte de {minimum} mots minimum sur « {measure} ». Présentez votre position, un exemple, une objection et une proposition.",
                     f"Madame, Monsieur, cette mesure mérite un essai : {a}. Je comprends toutefois la difficulté suivante : {risk}. "
                     f"Je propose donc de {proposal}. Le comité pourrait ensuite {metric}.",
                     "입장과 구체적인 근거가 있는가?", "반론에 대응하고 실행 가능한 제안을 했는가?")
        speak = task(f"Présentez votre position sur « {measure} ». Dans l’échange, votre interlocuteur objecte que le risque est réel : {risk}. Défendez votre proposition.",
                     f"L’enjeu est de répondre aux besoins de ce public : {audience}. Un élément plaide en faveur de l’essai : {a}. "
                     f"Pour limiter le risque, je propose de {proposal}. Accepteriez-vous un essai de durée limitée ?",
                     "입장을 분명히 설명했는가?", "상대의 우려를 반영해 조건을 제안했는가?")
    return {"listen": listening[level], "read": reading, "write": write, "speak": speak}
