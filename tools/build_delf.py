"""Build the DELF/DALF study pages from the authored exercise bank."""

import json
from html import escape
from pathlib import Path
from delf_scenarios import develop

OUTPUT = Path(__file__).resolve().parents[1] / "delf"
BANK = json.loads((OUTPUT / "exercises.json").read_text(encoding="utf-8"))
SCENARIOS = json.loads((OUTPUT / "scenarios.json").read_text(encoding="utf-8"))
SET_COUNT = 1 + len(SCENARIOS)
TOTAL_SETS = SET_COUNT * sum(len(unit) - 1 for unit in BANK.values())
SKILLS = {
    "listen": "듣기",
    "read": "읽기",
    "write": "쓰기",
    "speak": "말하기",
    "oral": "구술 통합",
    "written": "서면 통합",
}
OFFICIAL = "https://www.france-education-international.fr/hub/diplomes-tests?langue=fr"


def link(path, label, active=None):
    current = ' aria-current="page"' if path == active else ""
    return f'<a href="{escape(path)}"{current}>{escape(label)}</a>'


def diploma(level):
    return ("DALF" if level.startswith("C") else "DELF") + " " + level


def paragraphs(value):
    return "".join(f'<p lang="fr">{escape(block)}</p>' for block in value.split("\n\n"))


def reveal(title, content):
    return f"<details><summary>{title}</summary>{content}</details>"


def audio(script):
    return f"""<div data-listening>
<button type="button" data-play hidden>프랑스어 음성 재생</button>
<button type="button" data-stop hidden>정지</button>
<p role="status"></p>
{reveal("프랑스어 스크립트 보기", f'<div data-script>{paragraphs(script)}</div>')}
</div>"""


def comprehension(kind, exercise):
    source, *questions = exercise
    passage = audio(source) if kind == "listen" else f"<blockquote>{paragraphs(source)}</blockquote>"
    body = [passage, "<h2>확인 문제</h2>"]
    for number, item in enumerate(questions, 1):
        question, answer, reason = map(escape, item.split("|"))
        body.append(f'<section class="bank-question"><h4>{number}. {question}</h4>'
                    + reveal("정답과 해설", f"<p><strong>{answer}</strong></p><p>{reason}</p>")
                    + "</section>")
    return "".join(body)


def production(kind, exercise, level, number):
    prompt, model, criteria = exercise
    body = []
    if kind in ("oral", "written"):
        source, prompt = prompt.split("|", 1)
        body.append(audio(source) if kind == "oral" else f"<blockquote>{paragraphs(source)}</blockquote>")
    if level == "C1":
        body.append(f'<p>{link(set_path(level, "read", number), "이 세트의 C1 읽기 자료 열기")}</p>')
    body.extend([
        "<h2>과제</h2>",
        paragraphs(prompt),
        "<h2>자기 점검</h2>",
        "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in criteria.split("|")) + "</ul>",
        reveal("축약 답변 예시", paragraphs(model)),
    ])
    return "".join(body)


def set_path(level, skill, number=1):
    stem = f"{level.lower()}-{skill}"
    return f"{stem}.html" if number == 1 else f"{stem}-{number:02}.html"


def set_links(level, skill, active):
    return "".join(
        f'<li>{link(set_path(level, skill, number), f"{number:02} 세트", active)}</li>'
        for number in range(1, SET_COUNT + 1)
    )


def menu(active):
    items = [link("index.html", "교재 안내", active)]
    for level, unit in BANK.items():
        code = level.lower()
        items.append(link(f"{code}.html", diploma(level), active))
        if active.startswith(f"mock-{code}-"):
            items.append('<ul class="drill-links">' + "".join(
                f'<li>{link(f"mock-{code}-{number:02}.html", f"모의시험 {number:02}회", active)}</li>'
                for number in range(1, 13)
            ) + "</ul>")
            continue
        skills = []
        for skill, label in SKILLS.items():
            if skill not in unit:
                continue
            first = set_path(level, skill)
            sets = ""
            if active == first or active.startswith(first.removesuffix(".html") + "-"):
                sets = '<ul class="drill-links">' + set_links(level, skill, active) + "</ul>"
            skills.append(f"<li>{link(first, label, active if not sets else None)}{sets}</li>")
        items.append('<ul class="drill-links">' + "".join(skills) + "</ul>")
    return "\n".join(items)


def page(filename, title, body, listening=False):
    script = '<script src="listening.js" defer></script>' if listening else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Lingua Arena</title>
<link rel="stylesheet" href="../toeic/study-layout.css">
{script}
</head>
<body>
<a class="skip-link" href="#learning-content">학습 내용으로 건너뛰기</a>
<header><nav class="wrap header-nav" aria-label="상위 메뉴">
<a class="brand" href="https://lingua-arena.org/" lang="en">Lingua Arena</a>
<div class="header-links">{link("index.html", "DELF/DALF")}{link("../index.html", "TOEIC")}</div>
</nav></header>
<div class="wrap study-layout">
<aside class="sidebar" aria-label="DELF/DALF 교재 탐색"><div class="sidebar-panel" id="lesson-menu">
<p class="sidebar-heading">학습 메뉴</p>
<button type="button" class="menu-toggle" aria-controls="lesson-navigation" aria-expanded="false">학습 메뉴 펼치기</button>
<nav class="lesson-nav" id="lesson-navigation" aria-label="레벨 및 시험 영역">
{menu(filename)}
</nav></div></aside>
<main id="learning-content" tabindex="-1">
<h1>{escape(title)}</h1>
{body}
</main></div>
<script src="../toeic/study-menu.js"></script>
</body></html>
"""


def build():
    levels = "".join(
        f'<li>{link(level.lower() + ".html", diploma(level))} · {escape(unit["intro"])}</li>'
        for level, unit in BANK.items()
    )
    home = f"""<p>일반 응시자용 DELF A1~B2와 DALF C1~C2 모의시험을 레벨마다 12회, 총 72회 제공합니다.</p>
<p>한 회차에 해당 레벨의 전 영역이 들어 있습니다. 레벨을 선택하면 01~12회 목록이 나옵니다.</p>
<h2>레벨별 모의시험</h2><ul>{levels}</ul>
<h2>학습 순서</h2>
<ol><li>듣기·읽기 문제에 답한 뒤 정답과 근거를 대조합니다.</li>
<li>쓰기·말하기는 답을 먼저 작성하거나 소리 내어 말한 뒤 자기 점검표와 예시를 확인합니다.</li>
<li>C2는 자료 이해와 표현을 묶은 구술 통합, 서면 통합 과제를 풉니다.</li></ol>
<p>문제와 축약 답변은 교재용으로 자체 제작했습니다. 공식 시험 시간과 채점 기준은 {link(OFFICIAL, "France Éducation international")}에서 확인하세요.</p>"""
    (OUTPUT / "index.html").write_text(page("index.html", "DELF/DALF", home), encoding="utf-8")
    for level, unit in BANK.items():
        code = level.lower()
        sections = [skill for skill in SKILLS if skill in unit]
        items = "".join(f'<li>{link(set_path(level, skill), SKILLS[skill])} · {SET_COUNT}세트</li>' for skill in sections)
        identity = f"{code}.html"
        mocks = "".join(
            f'<li>{link(f"mock-{code}-{number:02}.html", f"모의시험 {number:02}회")}</li>'
            for number in range(1, 13)
        )
        overview = (f'<p>{escape(unit["intro"])}</p><h2>전 영역 모의시험 12회</h2><ol>{mocks}</ol>'
                    f'<h2>영역별 짧은 연습</h2><ul>{items}</ul>')
        (OUTPUT / identity).write_text(page(identity, diploma(level), overview), encoding="utf-8")
        sets = [("기본 연습", unit)] + [(row[0], develop(level, row)) for row in SCENARIOS]
        for number, (theme, exercises) in enumerate(sets, 1):
            for skill in sections:
                filename = set_path(level, skill, number)
                title = f"{diploma(level)} {SKILLS[skill]} · {number:02} 세트"
                exercise = exercises[skill]
                rendered = comprehension(skill, exercise) if skill in ("listen", "read") else production(skill, exercise, level, number)
                controls = [link(identity, diploma(level) + " 안내")]
                if number > 1:
                    controls.append(link(set_path(level, skill, number - 1), "이전 세트"))
                if number < SET_COUNT:
                    controls.append(link(set_path(level, skill, number + 1), "다음 세트"))
                theme_lang = ' lang="fr"' if number > 1 else ""
                body = f'<p>{" · ".join(controls)}</p><p{theme_lang}><strong>{escape(theme)}</strong></p>{rendered}'
                (OUTPUT / filename).write_text(page(filename, title, body, skill in ("listen", "oral")), encoding="utf-8")


if __name__ == "__main__":
    build()
