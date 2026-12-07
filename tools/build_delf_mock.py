"""Render complete DELF/DALF practice papers, one page per round."""
from html import escape

from build_delf import OUTPUT, SCENARIOS, audio, diploma, link, page, paragraphs, reveal
from delf_mock_materials import ADDITIONAL, FORMATS, analysis, groups
from delf_scenarios import develop

TOPICS = (*SCENARIOS, ADDITIONAL)
ROUNDS = range(1, 13)
LABELS = {"listen": "듣기", "read": "읽기", "write": "쓰기", "speak": "말하기",
          "oral": "구술 통합", "written": "서면 통합"}


def round_path(level, number):
    return f"mock-{level.lower()}-{number:02}.html"


def comprehension(level, number, key, counts, minutes):
    listening = key == "listen"
    parts = [f'<section id="{key}"><h2>{LABELS[key]}</h2>',
             f"<p>{minutes}분 · {len(counts)}세트 · {sum(counts)}문항</p><form data-comprehension>"]
    answers = []
    for index, documents in enumerate(groups(level, counts, TOPICS, number, listening), 1):
        parts.append(f'<h3 lang="fr">Exercice {index}</h3>')
        for doc, (source, items) in enumerate(documents, 1):
            if len(documents) > 1:
                parts.append(f'<h4 lang="fr">Document {doc}</h4>')
            parts.append(audio(source) if listening else f'<blockquote>{paragraphs(source)}</blockquote>')
            for prompt, choices, solution in items:
                item = len(answers) + 1
                options = "".join(f'<label><input type="radio" name="q{item}" value="{i}"> {escape(choice)}</label>'
                                  for i, choice in enumerate(choices))
                parts.append(f'<fieldset class="exam-question" lang="fr"><legend>{item}. {escape(prompt)}</legend>{options}</fieldset>')
                answers.append(f'<li data-correct="{solution}" lang="fr">{escape(choices[solution])}</li>')
    assert len(answers) == sum(counts)
    parts.extend(['<button type="submit">채점하기</button><p role="status"></p>',
                  reveal("정답표 열기", "<ol>" + "".join(answers) + "</ol>"), "</form></section>"])
    return "".join(parts)


def corpus(topic, other, key):
    a, b = analysis(topic), analysis(other)
    parts = {
        "write": (a[:7], b[:7]),
        "speak": (a[:5], b[:5], a[10:14]),
        "written": (a[:9], b[:9], a[15:] + b[15:19]),
    }[key]
    documents = []
    for index, text in enumerate(parts):
        content = paragraphs("\n\n".join(text))
        documents.append(f'<h4 lang="fr">Document {chr(65 + index)}</h4><blockquote>{content}</blockquote>')
    return "".join(documents)


def production(key, minutes, prompts, *, source="", prep="", example=None):
    written = key in ("write", "written")
    intro = f"{prep + ' · ' if prep else ''}{minutes}분 · {len(prompts)}{'과제' if written else '단계'}"
    parts = [f'<section id="{key}"><h2>{LABELS[key]}</h2><p>{intro}</p>', source]
    for index, (prompt, target) in enumerate(prompts, 1):
        parts.extend([f'<h3 lang="fr">{"Exercice" if written else "Partie"} {index}</h3>', paragraphs(prompt)])
        if written:
            parts.append(f'<p>{escape(target)}</p><label class="exam-draft">답안 작성'
                         '<textarea lang="fr" rows="8" spellcheck="false" data-draft></textarea></label>'
                         '<p role="status" data-word-count>0 mots</p>')
    if example:
        parts.append(reveal("자기 점검과 답변 발췌", f'<p>{escape(example[2].replace("|", " · "))}</p>{paragraphs(example[1])}'))
    return "".join(parts) + "</section>"


def production_prompts(level, s, other, examples):
    if level == "A1":
        write = [
            (f"Pour vous inscrire à {s[1]}, remplissez une fiche : nom fictif, prénom, nationalité, adresse, téléphone.", "양식 작성"),
            (f"Invitez un ami à {s[1]}. Indiquez le jour et l’heure ({s[2]}), le lieu ({s[3]}) et ce qu’il faut apporter.", "최소 40단어"),
        ]
        oral = ["Présentez-vous. Parlez de votre famille et de votre ville.",
                "Posez des questions sur les vacances, la musique, les amis, le dimanche et les transports.",
                f"Vous voulez vous inscrire à {s[1]}. Demandez l’heure et le prix, puis confirmez."]
    elif level == "A2":
        write = [
            (f"Racontez votre visite à {s[1]}. Dites ce que vous avez fait et ce que vous avez apprécié.", "최소 60단어"),
            (f"Un ami vous invite à {other[1]}. Remerciez-le, expliquez votre absence et proposez une autre sortie.", "최소 60단어"),
        ]
        oral = ["Présentez-vous et parlez de vos loisirs.",
                f"Racontez une sortie liée à « {s[0]} ». Avec qui étiez-vous ? Qu’avez-vous fait ?",
                f"Vous devez changer la réservation : {other[8]}. Demandez une solution et convenez d’une date."]
    elif level == "B1":
        write = [(examples["write"][0], "최소 160단어")]
        oral = ["Présentez une activité que vous pratiquez et expliquez votre motivation.",
                f"Votre partenaire veut abandonner « {other[10]} ». Négociez un compromis.",
                f"Point de départ : {s[15]}. Présentez votre avis sur « {s[9]} » avec un exemple."]
    elif level == "B2":
        write = [(examples["write"][0], "최소 250단어")]
        oral = [f"Point de départ : {other[15]}. Pourtant, {other[16]}. Dégagez une problématique et défendez une position.",
                f"Le jury oppose le risque suivant : {other[12]}. Débattez et précisez dans quel cas vous changeriez d’avis."]
    else:
        write = [("Rédigez une synthèse objective qui rapproche les idées communes et les divergences.", "200~240단어"),
                 (f"Rédigez un texte argumenté pour le conseil municipal : quelle politique recommandez-vous sur « {s[9]} » ?", "최소 250단어")]
        oral = [f"Construisez un exposé à partir des documents sur « {s[9]} ». Hiérarchisez les arguments et défendez un point de vue.",
                "Entretien : que changerait un résultat défavorable ? Quels publics ont été insuffisamment représentés ?"]
    return write, [(prompt, "") for prompt in oral]


def build_round(level, number):
    s, other = TOPICS[number - 1], TOPICS[(number + 4) % len(TOPICS)]
    examples = develop(level, s)
    lc, rc, times, prep = FORMATS[level]
    if level == "C2":
        keys = ("oral", "written")
        oral = [
            ("Restituez la thèse du document sonore et le rôle des réserves exprimées.", ""),
            (f"Développez votre position sur « {s[10]} » en explicitant vos critères et en donnant un exemple.", ""),
            ("Débattez avec le jury : une expérimentation risque-t-elle de retarder une décision urgente ?", ""),
        ]
        written = [(
            "Traitez un seul des deux sujets. Exploitez le dossier et ajoutez vos propres arguments et exemples.\n\n"
            f"Sujet A — Rédigez un rapport destiné au conseil municipal sur « {s[9]} ». Comparez les documents et précisez les conditions de mise en œuvre.\n\n"
            f"Sujet B — Rédigez une tribune pour le journal local. Défendez le maintien du service actuel tant que ce risque n’est pas maîtrisé : {s[12]}. Répondez à une objection.",
            "두 주제 중 하나를 선택해 최소 700단어 작성",
        )]
        body = production("oral", times[0], oral, source=audio("\n\n".join(analysis(s))),
                          prep="2회 청취 후 준비 60분", example=examples["oral"])
        body += production("written", times[1], written, source=corpus(s, other, "written"))
    else:
        keys = ("listen", "read", "write", "speak")
        write, speak = production_prompts(level, s, other, examples)
        body = comprehension(level, number, "listen", lc, times[0])
        body += comprehension(level, number, "read", rc, times[1])
        body += production("write", times[2], write, source=corpus(s, other, "write") if level == "C1" else "",
                           example=examples["write"])
        body += production("speak", times[3], speak, source=corpus(s, other, "speak") if level == "C1" else "",
                           prep=f"{'관점 발표 ' if level == 'B1' else ''}준비 {prep}분", example=examples["speak"])
    navigation = " · ".join(link(round_path(level, n), f"{n:02}회") for n in ROUNDS if n != number)
    jumps = " · ".join(link("#" + key, LABELS[key]) for key in keys)
    header = (f'<p>{link(level.lower() + ".html", diploma(level) + " 회차 목록")}</p>'
              f'<nav aria-label="모의시험 회차">{navigation}</nav>'
              f'<p>{jumps}</p>'
              '<p>한 회차에 해당 레벨의 전 영역을 담았습니다. 이해 문항은 영역을 마친 뒤 채점하고, '
              '말하기 상호작용은 연습 상대와 진행하세요. 듣기는 기기의 프랑스어 음성을 사용합니다.</p>')
    footer = ('<p>문항과 지문은 자체 제작했습니다. 이해 영역은 웹에서 텍스트 선택형으로 제시하며, '
              '채점에는 시험의 공식 배점을 적용하지 않습니다.</p>')
    filename = round_path(level, number)
    title = f"{diploma(level)} · 모의시험 {number:02}회"
    html = page(filename, title, header + body + footer, listening=True)
    return html.replace("</head>", '<link rel="stylesheet" href="exam.css">\n<script src="exam.js" defer></script>\n</head>')


def build():
    for level in FORMATS:
        for number in ROUNDS:
            (OUTPUT / round_path(level, number)).write_text(build_round(level, number), encoding="utf-8")


if __name__ == "__main__":
    build()
