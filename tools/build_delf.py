"""Build DELF/DALF level indexes and practice pages grouped by question type."""
import json
from collections import defaultdict
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from delf_comprehension import ADDITIONAL, ADVANCED, BASIC, FORMATS, analysis, groups
from delf_production import corpus, integrated_prompts, production_prompts
from delf_scenarios import develop

OUTPUT = Path(__file__).resolve().parents[1] / "delf"
BANK = json.loads((OUTPUT / "exercises.json").read_text(encoding="utf-8"))
SCENARIOS = json.loads((OUTPUT / "scenarios.json").read_text(encoding="utf-8"))
TOPICS = (*SCENARIOS, ADDITIONAL)
AREAS = {
    "listen": "듣기", "read": "읽기", "write": "쓰기", "speak": "말하기",
    "oral": "구술 통합", "written": "서면 통합",
}
COMPREHENSION_TYPES = {
    "practical": "시간·장소·비용 찾기", "instructions": "준비물·절차 확인",
    "changes": "변경 이유·대안 파악", "main": "주제·목적·핵심 정보",
    "evidence": "근거·세부 정보 파악", "contrast": "조건·반론·관점 비교",
    "decision": "제안·판단 기준 파악", "inference": "함의와 논지 추론",
    "source-check": "자료 이해 종합",
}
BASIC_KEYS = {
    2: "practical", 3: "practical", 4: "practical", 5: "instructions",
    6: "instructions", 7: "changes", 8: "changes",
}
ADVANCED_KEYS = {
    9: "main", 10: "main", 11: "main", 15: "evidence", 16: "contrast",
    12: "contrast", 13: "decision", 14: "decision", 17: "decision",
}
QUESTION_TYPES = {prompt: BASIC_KEYS[key] for key, prompt in BASIC}
QUESTION_TYPES.update({prompt: ADVANCED_KEYS[key] for key, prompt in ADVANCED})
PRODUCTION_TYPES = {
    "A1": (("form", "양식 작성"), ("invite", "초대 메시지"),
           ("introduce", "자기소개"), ("ask", "질문 주고받기"), ("roleplay", "신청 역할극")),
    "A2": (("experience", "경험 서술"), ("reply", "메시지 답장"),
           ("introduce", "자기소개"), ("monologue", "경험 독백"), ("roleplay", "일정 변경 역할극")),
    "B1": (("opinion", "의견과 제안 쓰기"), ("interview", "안내 질문에 답하기"),
           ("negotiate", "상황 협상"), ("viewpoint", "관점 발표")),
    "B2": (("argument", "논증문 작성"), ("presentation", "자료 기반 발표"), ("debate", "반론 대응")),
    "C1": (("synthesis", "자료 종합문"), ("argument", "자료 기반 논증문"),
           ("presentation", "자료 기반 발표"), ("discussion", "심사위원 질문 대응")),
    "C2": (("restate", "음성 자료 재진술"), ("viewpoint", "개인 논지 전개"),
           ("debate", "심사위원과 토론"), ("dossier", "자료 기반 보고서·기고문")),
}


@dataclass
class Practice:
    label: str
    items: list = field(default_factory=list)
    count: int = 0

    def add(self, html, count=1):
        self.items.append(html)
        self.count += count


def link(href, label, active=None, class_name=None):
    current = ' aria-current="page"' if href == active else ""
    classes = f' class="{class_name}"' if class_name else ""
    return f'<a href="{escape(href)}"{current}{classes}>{escape(label)}</a>'


def diploma(level):
    return ("DALF" if level.startswith("C") else "DELF") + " " + level


def paragraphs(value):
    return "".join(f'<p lang="fr">{escape(text)}</p>' for text in value.split("\n\n"))


def reveal(label, html):
    return f"<details><summary>{label}</summary>{html}</details>"


def audio(script):
    transcript = reveal("프랑스어 스크립트 보기", f'<div data-script>{paragraphs(script)}</div>')
    return ('<div data-listening><button type="button" data-play hidden>프랑스어 음성 재생</button> '
            '<button type="button" data-stop hidden>정지</button><p role="status"></p>'
            f'{transcript}</div>')


def material(key, source):
    return audio(source) if key in ("listen", "oral") else f'<blockquote class="passage">{paragraphs(source)}</blockquote>'


def questions_html(source, questions):
    items, answers = [], []
    for index, (prompt, choices, solution) in enumerate(questions, 1):
        options = "".join(f'<label class="choice"><input type="radio" name="q{index}" value="{i}"><span>{escape(choice)}</span></label>'
                          for i, choice in enumerate(choices))
        items.append(f'<fieldset class="exam-question" lang="fr"><legend>{index}. {escape(prompt)}</legend>{options}</fieldset>')
        answers.append(f'<li data-correct="{solution}" lang="fr">{escape(choices[solution])}</li>')
    answer_key = reveal("정답표 열기", "<ol>" + "".join(answers) + "</ol>")
    return (source + '<form data-comprehension>' + "".join(items)
            + '<button class="primary" type="submit">채점하기</button><p class="status" role="status"></p>'
            + answer_key + "</form>")


def task_html(key, prompt, target="", source="", example=None):
    html = source + paragraphs(prompt)
    if key in ("write", "written"):
        info = f"<p>{escape(target)}</p>" if target else ""
        html += (info + '<label class="exam-draft">답안 작성'
                 '<textarea lang="fr" rows="8" data-draft></textarea></label>'
                 '<p role="status" data-word-count>0 mots</p>')
    if example:
        criteria = escape(example[2].replace("|", " · "))
        html += reveal("자기 점검과 답변 예시", f"<p>{criteria}</p>{paragraphs(example[1])}")
    return html


def add_comprehension(table, level, number):
    for key, counts in zip(("listen", "read"), FORMATS[level][:2]):
        for documents in groups(level, counts, TOPICS, number, key == "listen"):
            for source, questions in documents:
                by_type = defaultdict(list)
                for item in questions:
                    by_type[QUESTION_TYPES.get(item[0], "inference")].append(item)
                for slug, items in by_type.items():
                    practice = table[key].setdefault(slug, Practice(COMPREHENSION_TYPES[slug]))
                    practice.add(questions_html(material(key, source), items), len(items))


def add_production(table, level, examples, topic, other):
    if level == "C2":
        oral, written = integrated_prompts(topic)
        buckets = (
            ("oral", oral, audio("\n\n".join(analysis(topic)))),
            ("written", written, corpus(topic, other, "written")),
        )
    else:
        write, speak = production_prompts(level, topic, other, examples)
        buckets = (("write", write, corpus(topic, other, "write") if level == "C1" else ""),
                   ("speak", speak, corpus(topic, other, "speak") if level == "C1" else ""))
    types = iter(PRODUCTION_TYPES[level])
    for area, prompts, source in buckets:
        for prompt, target in prompts:
            slug, label = next(types)
            table[area].setdefault(slug, Practice(label)).add(
                task_html(area, prompt, target, source, None if area == "written" else examples[area])
            )


def add_short(table, level):
    initial = BANK[level]
    topics = [(initial, "자료 A·B")] + [(develop(level, row), "자료 A·B·C") for row in SCENARIOS]
    for unit, documents in topics:
        for key, exercise in unit.items():
            if key == "intro":
                continue
            if key in ("listen", "read"):
                source, *questions = exercise
                html = [material(key, source)]
                for number, item in enumerate(questions, 1):
                    question, answer, reason = map(escape, item.split("|"))
                    html.extend([f"<h4>{number}. {question}</h4>",
                                 reveal("정답과 해설", f"<p><strong>{answer}</strong></p><p>{reason}</p>")])
                table[key].setdefault("source-check", Practice(COMPREHENSION_TYPES["source-check"])).add(
                    "".join(html), len(questions)
                )
            else:
                prompt = exercise[0]
                supporting = ""
                if key in ("oral", "written"):
                    source, prompt = prompt.split("|", 1)
                    supporting = material(key, source)
                if level == "C1":
                    supporting = f'<h4>{documents}</h4>{material("read", unit["read"][0])}'
                table[key].setdefault("mixed", Practice("표현 종합 연습")).add(
                    task_html(key, prompt, source=supporting, example=exercise)
                )


def collect(level):
    skills = ("oral", "written") if level == "C2" else ("listen", "read", "write", "speak")
    table = {skill: {} for skill in skills}
    for number, topic in enumerate(TOPICS, 1):
        add_comprehension(table, level, number)
        add_production(table, level, develop(level, topic), topic, TOPICS[(number + 4) % len(TOPICS)])
    add_short(table, level)
    return table


def type_path(level, area, slug):
    return f"{level.lower()}-{area}-{slug}.html"


def quantity(area, count):
    return f"{count:,}{'문항' if area in ('listen', 'read') else '과제'}"


def page(level, title, body, table=None, active=None, audio_enabled=False):
    levels = "".join(link(code.lower() + ".html", diploma(code), level.lower() + ".html" if level else None)
                     for code in BANK)
    if table:
        nav = []
        for area, types in table.items():
            nav.append(f"<p>{AREAS[area]}</p>")
            nav.extend(link(type_path(level, area, slug), practice.label, active)
                       for slug, practice in types.items())
        sidebar = ('<aside><details open><summary>출제 유형</summary>'
                   f'<nav id="types" aria-label="영역별 출제 유형">{"".join(nav)}</nav></details></aside>')
        interior = f'<div class="wrap layout">{sidebar}<main id="learning-content" tabindex="-1"><h1>{title}</h1>{body}</main></div>'
    else:
        interior = f'<main id="learning-content" class="wrap landing" tabindex="-1"><h1>{title}</h1>{body}</main>'
    listening = '<script src="listening.js" defer></script>' if audio_enabled else ""
    return f"""<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Lingua Arena</title>
<link rel="stylesheet" href="../hsk/study.css"><link rel="stylesheet" href="exam.css">
{listening}<script src="exam.js" defer></script>
</head><body>
<a class="skip" href="#learning-content">학습 내용으로 건너뛰기</a>
<header><nav class="wrap top" aria-label="상위 메뉴">
{link("https://lingua-arena.org/", "Lingua Arena")}{link("index.html", "DELF/DALF")}
</nav></header>
<div class="wrap level-bar"><nav id="levels" aria-label="레벨">{levels}</nav></div>
{interior}
</body></html>
"""


def overview(level, table):
    sections = []
    for area, types in table.items():
        cards = "".join(f'<li>{link(type_path(level, area, slug), practice.label)}'
                        f'<span>{quantity(area, practice.count)}</span></li>'
                        for slug, practice in types.items())
        sections.append(f'<section><h2>{AREAS[area]}</h2><ul class="type-list">{cards}</ul></section>')
    totals = " · ".join(f"{AREAS[area]} {quantity(area, sum(p.count for p in items.values()))}"
                        for area, items in table.items())
    return f'<p>{totals}</p><p>{escape(BANK[level]["intro"])}</p>' + "".join(sections)


def type_body(level, area, practice):
    entries = "".join(f'<article class="exercise"><h2>연습 {index}</h2>{html}</article>'
                      for index, html in enumerate(practice.items, 1))
    return (f'<p>{link(level.lower() + ".html", diploma(level) + " 연습")} · {AREAS[area]} · '
            f'{quantity(area, practice.count)}</p>{entries}')


def build():
    counts = {}
    for level in BANK:
        table = collect(level)
        counts[level] = {area: sum(item.count for item in types.values()) for area, types in table.items()}
        (OUTPUT / f"{level.lower()}.html").write_text(
            page(level, diploma(level) + " 연습", overview(level, table), table), encoding="utf-8")
        for area, types in table.items():
            for slug, practice in types.items():
                filename = type_path(level, area, slug)
                heading = f"{diploma(level)} {AREAS[area]} · {practice.label}"
                (OUTPUT / filename).write_text(page(level, heading, type_body(level, area, practice), table,
                                                    filename, area in ("listen", "oral")), encoding="utf-8")
    links = "".join(f'<li>{link(level.lower() + ".html", diploma(level))}<span>'
                    + " · ".join(quantity(area, n) for area, n in areas.items()) + "</span></li>"
                    for level, areas in counts.items())
    intro = ('<p>프랑스어 시험 대비 교재입니다. 레벨을 고른 뒤 영역과 출제 유형을 선택하세요.</p>'
             f'<h2>레벨별 연습</h2><ul class="type-list">{links}</ul>'
             '<p>같은 자료에 서로 다른 유형의 질문을 붙인 연습이 포함됩니다. 듣기는 기기의 프랑스어 음성을 사용합니다.</p>')
    (OUTPUT / "index.html").write_text(page(None, "DELF/DALF 연습", intro), encoding="utf-8")
    return counts


if __name__ == "__main__":
    for level, counts in build().items():
        print(level, counts)
