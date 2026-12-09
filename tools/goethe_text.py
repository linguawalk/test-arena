"""Original German practice text for Goethe-Zertifikat-style exercises (from goethe/scenarios.json)."""
from random import Random

# Per task group, summed per topic: 12 topics x sum + 36 short items = 12 x official item count.
FORMATS = {
    "A1": {"listen": (4, 4, 4), "read": (4, 4, 4)},
    "A2": {"listen": (4, 4, 4, 5), "read": (4, 4, 4, 5)},
    "B1": {"listen": (5, 5, 5, 6, 6), "read": (5, 5, 5, 6, 6)},
    "B2": {"listen": (5, 5, 5, 6, 6), "read": (5, 5, 5, 6, 6)},
    "C1": {"listen": (6, 7, 7, 7), "read": (6, 7, 7, 7)},
    "C2": {"listen": (7, 7, 7, 6), "read": (7, 7, 7, 6)},
}
BASIC = (
    (2, "Wann ist der Termin?"), (3, "Wo findet es statt?"), (4, "Wie viel kostet es?"),
    (5, "Was muss man mitbringen?"), (6, "Wie kann man sich anmelden?"),
    (7, "Welche andere Möglichkeit gibt es?"), (8, "Warum ändert sich das Programm?"),
)
ADVANCED = (
    (10, "Welche Maßnahme wird geprüft?"), (11, "An wen richtet sich die Maßnahme vor allem?"),
    (15, "Welche Beobachtung spricht für die Maßnahme?"), (16, "Welche Angabe schränkt die Bilanz ein?"),
    (12, "Welches Risiko muss man im Auge behalten?"), (13, "Welche Anpassung wird vorgeschlagen?"),
    (14, "Was sollte man tun, um die Maßnahme zu bewerten?"),
    (17, "Welcher weitere Weg wird genannt?"), (9, "Worum geht es in dem Projekt?"),
)
C1_ANALYSIS = (
    ("Womit muss das erste Ergebnis verglichen werden?", "Mit einer Ausgangslage, die mit derselben Methode beschrieben wurde.", "Mit einer Prognose, die nach dem Versuch berechnet wird.", "Nur mit der Meinung der Verantwortlichen."),
    ("Warum können zwei scheinbar gegensätzliche Beobachtungen vereinbar sein?", "Sie können sich auf unterschiedliche Gruppen beziehen.", "Sie verwenden notwendigerweise dieselbe Einheit.", "Sie stammen von derselben Person."),
    ("Warum sollte man Zahlen und Interviews kombinieren?", "Sie klären jeweils Tendenzen und individuelle Gründe.", "Sie machen Meinungsverschiedenheiten unmöglich.", "Sie ersparen die Beschreibung der Methode."),
    ("Was bedeutet das Schweigen mancher Personen?", "Es erlaubt keinen Schluss auf ihre Zustimmung.", "Es beweist, dass sie die Maßnahme billigen.", "Es zeigt, dass sie nichts davon gehört haben."),
    ("Was ermöglicht ein Überprüfungstermin?", "Das Angebot im Licht der Tatsachen anzupassen.", "Die Datenerhebung bis zum Ende aufzuschieben.", "Zu garantieren, dass die Maßnahme bestehen bleibt."),
    ("Welcher Grundsatz zieht sich durch die Analyse?", "Ein durchschnittlicher Nutzen muss mit den tatsächlichen Zugangsbedingungen abgeglichen werden.", "Eine Maßnahme sollte beschlossen werden, sobald ein erstes günstiges Ergebnis vorliegt.", "Individuelle Schwierigkeiten machen jede Maßnahme nutzlos."),
)
GEN = {"f": ("die", "der"), "m": ("der", "dem"), "n": ("das", "dem")}


def cap(text):
    return text[:1].upper() + text[1:]


def venue(s):
    g, noun = s[1].split("|", 1)
    return GEN[g], noun


def nom(s):
    (n, _), noun = venue(s)
    return f"{n} {noun}"


def dat(s):
    (_, d), noun = venue(s)
    return f"{d} {noun}"


def end(text):
    return text if text.endswith((".", "?", "!")) else text + "."


def short_source(s, listening, genre, basic):
    if basic:
        if listening and genre == 1:
            lead = f"— Guten Tag, spreche ich mit {dat(s)}? — Ja, bitte. — Hat sich der Termin geändert? — Ja."
        elif listening:
            lead = f"Guten Tag, hier ist eine Ansage von {dat(s)}. Achtung, bitte."
        elif genre == 1:
            lead = f"E-Mail von {dat(s)} – Ihre Reservierung ist bestätigt."
        else:
            lead = f"{cap(nom(s))} – Praktische Informationen"
        return (f"{lead} Der Termin ist {s[2]}. Der Ort ist {s[3]}. Preis: {s[4]}. Bitte bringen Sie {s[5]} mit. "
                f"Anmelden können Sie sich {s[6]}. Möglich wäre auch {s[7]}. "
                f"Das Programm ändert sich aus diesem Grund: {end(s[8])}")
    lead = (f"— Warum diese Debatte über „{s[9]}“? — Wir prüfen „{s[10]}“."
            if listening else f"Die Debatte über „{s[9]}“ dreht sich um eine konkrete Maßnahme: „{s[10]}“.")
    return (f"{lead} Die Maßnahme richtet sich vor allem an {s[11]}. Ein erstes Ergebnis ist ermutigend: {end(s[15])} "
            f"Eine Angabe schränkt die Aussage ein: {end(s[16])} Ein Risiko bleibt: {end(s[12])} "
            f"Das Komitee schlägt vor, {s[13]}, und empfiehlt, {s[14]}. Schließlich wird ein weiterer Weg genannt: {end(s[17])}")


def analysis(s):
    return (
        f"Das Projekt „{s[10]}“ reagiert auf das Problem „{s[9]}“. Es richtet sich vor allem an {s[11]}. Die Festlegung der Zielgruppe ist eine grundlegende Entscheidung: Der Dienst muss wissen, welches Hindernis er beseitigen will, unter welchen Umständen es auftritt und wer davon berichten kann. Ein Ziel wie „das Publikum besser bedienen“ reicht nicht aus, um das Handeln zu steuern. Man muss die Situationen erklären, auf die die Maßnahme antworten soll, und jene, die andere Mittel erfordern.",
        f"Die Verantwortlichen verweisen auf eine Beobachtung: {end(s[15])} Diese Entwicklung rechtfertigt die Prüfung des Projekts, belegt aber nicht seine Ursache. Eine Informationskampagne kann einen Teil des Ergebnisses erklären. Auch der Kalender, die Verfügbarkeit des Personals oder eine Preisänderung können die Nutzung verändern. Man muss das Ergebnis mit einer Ausgangslage vergleichen, die mit derselben Methode beschrieben wurde; sonst verwechselt man die Wirkung der Maßnahme mit der des Umfelds.",
        f"Eine zweite Angabe relativiert die Analyse: {end(s[16])} Beide Beobachtungen können vereinbar sein, wenn sie sich auf unterschiedliche Gruppen beziehen. Ein günstiger Durchschnitt garantiert nicht, dass sich der Zugang für diejenigen verbessert, an die sich die Maßnahme richtete. Man muss die Verteilung des Nutzens untersuchen und auch den Fall derer, die verzichten, bevor sie in den Zahlen auftauchen. Ihr Fehlen ist ein Beobachtungsproblem und beweist nicht, dass sie den Dienst nicht brauchen.",
        f"Die Entscheidung muss auch eine praktische Schwierigkeit berücksichtigen: {end(s[12])} Ein Angebot lebt von den alltäglichen Aufgaben, die den Teams übertragen werden: Anfragen beantworten, Bedingungen erklären und Zwischenfälle melden. Wenn niemand weiß, wer sie übernehmen soll, können wenige Freiwillige den Mangel an Organisation vorübergehend ausgleichen. Das Ergebnis hängt dann von einzelnen Personen ab und droht zu verschwinden, wenn diese die Stelle wechseln.",
        f"Eine erste Antwort wäre es, {s[13]}. Ein begrenzter Versuch erlaubt es, das Engagement abzustufen. Dennoch müssen Dauer und Zugangsbedingungen festgelegt werden. Ein sehr kurzer Versuch zieht vor allem die Bestinformierten an; ein sehr langer läuft Gefahr, ohne Diskussion dauerhaft zu werden. Der Zeitplan des Versuchs gehört daher zur Entscheidung und sollte ebenso klar angekündigt werden wie das ursprüngliche Ziel.",
        f"Das Komitee empfiehlt, {s[14]}. Dieser Indikator liefert eine gemeinsame Grundlage, sofern die Erhebungsmethode stabil und bekannt ist. Eine scheinbare Veränderung kann auf eine geänderte Zählweise zurückgehen. Vor dem Vergleich von Zeiträumen muss das Team beschreiben, welche Anfragen aus der Berechnung ausgeschlossen wurden, welche organisatorischen Änderungen es gab und in welchen Situationen der Dienst anders arbeiten musste. Die Vergleichbarkeit ist eine Voraussetzung des Urteils.",
        f"Es wird ein weiterer Weg genannt: {end(s[17])} Wird er gleichzeitig mit allen anderen Änderungen umgesetzt, lassen sich seine Wirkungen möglicherweise nicht mehr unterscheiden. Die Etappen müssen lang genug sein, damit ein Ergebnis sichtbar wird, aber verschieden genug, um einen Vergleich zu erlauben. Diese Wahl zwingt dazu, einen weniger spektakulären Fortschritt zu akzeptieren. Dafür sind die Entscheidungen leichter zu erklären und zu überprüfen.",
        "Zahlenmäßige Beobachtungen und Interviews erfüllen unterschiedliche Aufgaben. Die Zahlen zeigen eine Tendenz; das Wort einer Nutzerin oder eines Nutzers hilft, die Gründe einer individuellen Entscheidung zu verstehen. Ein auffälliges Beispiel sagt nichts darüber aus, wie häufig ein Hindernis ist. Ein Durchschnitt wiederum erklärt nicht, warum manche zögern. Die Bilanz muss daher festhalten, welche Informationen überprüft wurden und welche weiterhin Hypothesen sind.",
        "Die Befragung wählt ihre Teilnehmenden aus. Wer Zeit hat oder die Angebote schon kennt, meldet sich leichter zu Wort. Das Schweigen anderer erlaubt keinen Schluss auf ihre Zustimmung. Vielfältigere Zeiten und Ausdrucksformen können einen Teil der Verzerrung korrigieren, sofern man anerkennt, dass manche Gruppen schwer erreichbar bleiben. Eine ehrliche Befragung sagt, wo sie die Entscheidung erhellt und wo sie nicht ausreicht.",
        "Die Bewertung muss auch die Kosten über den ersten Kauf hinaus berücksichtigen. Die Begleitung erfordert Zeit, Werkzeuge und Ansprechpartner, an die sich die Teams wenden können. Diese Ausgaben sind nicht nebensächlich, wenn sie den versprochenen Zugang bedingen. Die Verantwortlichen sollten erklären, welche Mittel dem Angebot gewidmet werden und was eingestellt wird, wenn sie nicht gehalten werden können.",
        "Der Überprüfungstermin muss vor dem Start festgelegt werden. Sonst kann sich eine vorläufige Maßnahme aus Gewohnheit einrichten. An diesem Termin sollten die Verantwortlichen eine verständliche Bilanz veröffentlichen, den Nutzern Zeit zum Reagieren geben und angeben, welche Änderungen möglich sind. Die Überprüfung verringert die Unsicherheit der Betroffenen und erhält die Möglichkeit, die Entscheidung im Licht der Tatsachen anzupassen.",
        f"Die Schlussfolgerung muss den Belegen angemessen sein. Ein durchschnittlicher Nutzen muss mit den tatsächlichen Zugangsbedingungen, den unternommenen Anstrengungen und den Wirkungen für die Zielgruppe abgeglichen werden. Handeln verlangt keine absolute Gewissheit, wohl aber die Unterscheidung zwischen belegten Ergebnissen und Versprechen. Für die nächste Bilanz zu „{s[9]}“ tut das Komitee gut daran, die Beobachtungen zu notieren, die Hypothesen zu veröffentlichen und die Vergleichsbedingungen zu präzisieren.",
    )


def shuffled_question(prompt, answer, wrong, rng):
    choices = [answer, *wrong]
    rng.shuffle(choices)
    return prompt, choices, choices.index(answer)


def from_context(prompt, key, context, bank, rng):
    answer = cap(context[key])
    wrong = sorted({cap(other[key]) for other in bank} - {answer})
    return shuffled_question(prompt, answer, rng.sample(wrong, 2), rng)


def groups(level, counts, bank, number, listening):
    basic = level in ("A1", "A2")
    long_groups = {"C1": (0, 1) if not listening else (0,), "C2": range(len(counts))}.get(level, ())
    for group, count in enumerate(counts):
        start = (number - 1 + group + 3 * int(listening)) % len(bank)
        pool = [bank[(start + offset * 5) % len(bank)] for offset in range(len(bank))]
        rng = Random(f"{level}-{number}-{listening}-{group}")
        if group in long_groups:
            source = analysis(pool[0])
            text = "\n\n".join(source[:6] if listening else source)
            specs = list(ADVANCED)
            offset = (number + group) % len(specs)
            picked = (specs + specs)[offset:offset + min(count - 2, len(specs))]
            questions = [from_context(p, k, pool[0], bank, rng) for k, p in picked]
            for i in range(count - len(questions)):
                prompt, answer, w1, w2 = C1_ANALYSIS[(number + group + i) % len(C1_ANALYSIS)]
                questions.append(shuffled_question(prompt, answer, (w1, w2), rng))
            yield [(text, questions)]
            continue
        genre = (group + number) % 3
        specs = BASIC if basic else ADVANCED
        offset = (number + group) % len(specs)
        selected = (specs + specs)[offset:offset + min(count, len(specs))]
        questions = [from_context(p, k, pool[0], bank, rng) for k, p in selected]
        yield [(short_source(pool[0], listening, genre, basic), questions)]


def short_exercise(level, s):
    if level in ("A1", "A2"):
        listen = (f"Guten Tag, hier ist eine Ansage von {dat(s)}. Der Termin ist {s[2]}. Preis: {s[4]}. Bitte bringen Sie {s[5]} mit.",
                  [("Wann ist der Termin?", cap(s[2]), "Termin 다음에 요일과 시간이 나옵니다."),
                   ("Wie viel kostet es?", cap(s[4]), "Preis 다음의 금액입니다."),
                   ("Was soll man mitbringen?", cap(s[5]), "bringen Sie … mit 은 지참물 지시입니다.")])
        read = (f"{cap(nom(s))} – Zeit: {s[2]}. Ort: {s[3]}. Preis: {s[4]}. Anmeldung: {s[6]}.",
                [("Wo findet es statt?", cap(s[3]), "Ort 항목이 장소입니다."),
                 ("Welcher Preis wird genannt?", cap(s[4]), "Preis 항목에서 요금을 확인합니다."),
                 ("Wie kann man sich anmelden?", cap(s[6]), "Anmeldung 항목에서 신청 방법을 확인합니다.")])
        return listen, read
    listen = (f"Zuerst hatte das Komitee „{s[10]}“ geplant. In der Sitzung wurde ein Problem genannt: {end(s[12])} Jetzt schlägt es vor, {s[13]}. Die endgültige Entscheidung fällt nach dem Test.",
              [("Welche Maßnahme war geplant?", cap(s[10]), "Zuerst가 처음 계획을 표시합니다."),
               ("Welches Problem wurde genannt?", cap(s[12]), "ein Problem 뒤에 우려가 나옵니다."),
               ("Wann fällt die endgültige Entscheidung?", "Nach dem Test.", "마지막 문장의 순서에 주목하세요.")])
    read = (f"Befürworter von „{s[10]}“ nennen diese Angabe: {end(s[15])} Es bleibt jedoch ein Risiko: {end(s[12])} Empfohlen wird, {s[14]}.",
            [("Welcher Vorteil wird genannt?", cap(s[15]), "첫 문장이 지지 측의 근거입니다."),
             ("Was schränkt diese Schlussfolgerung ein?", cap(s[12]), "jedoch 뒤의 조건이 첫 판단을 제한합니다."),
             ("Welche Auswertung wird vorgeschlagen?", cap(s[14]), "Empfohlen wird 뒤에서 검증 방법을 찾으세요.")])
    return listen, read
