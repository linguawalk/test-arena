"""Build DELE level indexes and practice pages grouped by question type."""
import json
from collections import defaultdict
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from dele_tasks import LEVELS, source_for
from dele_text import ADVANCED, BASIC, C1_ANALYSIS, FORMATS, groups, short_exercise

OUTPUT = Path(__file__).resolve().parents[1] / "dele"
BANK = json.loads((OUTPUT / "scenarios.json").read_text(encoding="utf-8"))
AREAS = {"listen": "듣기", "read": "읽기", "write": "쓰기", "speak": "말하기",
         "oral": "구술 통합", "written": "서면 통합"}
CTYPES = {
    "practical": "시간·장소·비용 찾기", "instructions": "준비물·절차 확인",
    "changes": "변경 이유·대안 파악", "main": "주제·목적·핵심 정보",
    "evidence": "근거·세부 정보 파악", "contrast": "조건·반론·관점 비교",
    "decision": "제안·판단 기준 파악", "inference": "함의와 논지 추론",
    "source-check": "자료 이해 종합",
}
BASIC_KEYS = {2: "practical", 3: "practical", 4: "practical", 5: "instructions", 6: "instructions", 7: "changes", 8: "changes"}
ADV_KEYS = {9: "main", 10: "main", 11: "main", 15: "evidence", 16: "contrast", 12: "contrast", 13: "decision", 14: "decision", 17: "decision"}
QTYPE = {p: BASIC_KEYS[k] for k, p in BASIC}
QTYPE.update({p: ADV_KEYS[k] for k, p in ADVANCED})
LEVEL_NAMES = ("A1", "A2", "B1", "B2", "C1", "C2")


@dataclass
class Practice:
    label: str
    items: list = field(default_factory=list)
    count: int = 0

    def add(self, html, count=1):
        self.items.append(html)
        self.count += count


def link(href, label, active=None):
    cur = ' aria-current="page"' if href == active else ""
    return f'<a href="{escape(href)}"{cur}>{escape(label)}</a>'


def paragraphs(value):
    return "".join(f'<p lang="es">{escape(t)}</p>' for t in value.split("\n\n"))


def reveal(label, html):
    return f"<details><summary>{label}</summary>{html}</details>"


def audio(script):
    return ('<div data-listening><button type="button" data-play hidden>스페인어 음성 재생</button> '
            '<button type="button" data-stop hidden>정지</button><p role="status"></p>'
            + reveal("스페인어 스크립트 보기", f'<div data-script>{paragraphs(script)}</div>') + '</div>')


def material(listening, source):
    return audio(source) if listening else f'<blockquote class="passage">{paragraphs(source)}</blockquote>'


def questions_html(source, questions):
    items, answers = [], []
    for i, (prompt, choices, sol) in enumerate(questions, 1):
        opts = "".join(f'<label class="choice"><input type="radio" name="q{i}" value="{k}"><span>{escape(c)}</span></label>'
                       for k, c in enumerate(choices))
        items.append(f'<fieldset class="exam-question" lang="es"><legend>{i}. {escape(prompt)}</legend>{opts}</fieldset>')
        answers.append(f'<li data-correct="{sol}" lang="es">{escape(choices[sol])}</li>')
    return (source + '<form data-comprehension>' + "".join(items)
            + '<button class="primary" type="submit">채점하기</button><p class="status" role="status"></p>'
            + reveal("정답표 열기", "<ol>" + "".join(answers) + "</ol>") + "</form>")


def task_html(area, prompt, target, check, source=""):
    html = source + paragraphs(prompt) + (f"<p>{escape(target)}</p>" if target else "")
    if area in ("write", "written"):
        html += ('<label class="exam-draft">답안 작성<textarea lang="es" rows="8" data-draft></textarea></label>'
                 '<p role="status" data-word-count>0 palabras</p>')
    return html + reveal("자기 점검", f"<p>{escape(check.replace(' · ', ' · '))}</p>")


def add_comprehension(table, level, number):
    for key, counts in zip(("listen", "read"), (FORMATS[level]["listen"], FORMATS[level]["read"])):
        if level == "C2" and key not in table:
            continue
        for docs in groups(level, counts, BANK, number, key == "listen"):
            for source, questions in docs:
                by = defaultdict(list)
                for q in questions:
                    by[QTYPE.get(q[0], "inference")].append(q)
                for slug, items in by.items():
                    table[key].setdefault(slug, Practice(CTYPES[slug])).add(
                        questions_html(material(key == "listen", source), items), len(items))


def add_short(table, level):
    for s in BANK:
        listen, read = short_exercise(level, s)
        for key, (source, qs) in (("listen", listen), ("read", read)):
            html = [material(key == "listen", source)]
            for n, (q, a, hint) in enumerate(qs, 1):
                html += [f"<h4>{n}. {escape(q)}</h4>", reveal("정답과 해설", f'<p lang="es"><strong>{escape(a)}</strong></p><p>{escape(hint)}</p>')]
            table[key].setdefault("source-check", Practice(CTYPES["source-check"])).add("".join(html), len(qs))


def add_production(table, level, number):
    other = BANK[(number + 4) % len(BANK)]
    s = BANK[number - 1]
    for area, entries in LEVELS[level].items():
        for slug, label, fn in entries:
            prompt, target, check = fn(s, other)
            src = source_for(level, area, s)
            if src:
                src = audio(src) if area == "oral" else f'<blockquote class="passage">{paragraphs(src)}</blockquote>'
            table[area].setdefault(slug, Practice(label)).add(task_html(area, prompt, target, check, src))


def collect(level):
    skills = ("oral", "written", "listen", "read") if level == "C2" else ("listen", "read", "write", "speak")
    table = {k: {} for k in skills}
    for number in range(1, len(BANK) + 1):
        add_comprehension(table, level, number)
        add_production(table, level, number)
    add_short(table, level)
    if level == "C2":
        # C2 comprehension is a combined test; keep it under the listen/read headings.
        pass
    return table


def type_path(level, area, slug):
    return f"{level.lower()}-{area}-{slug}.html"


def quantity(area, n):
    return f"{n:,}{'문항' if area in ('listen', 'read') else '과제'}"


def page(level, title, body, table=None, active=None, audio_on=False):
    levels = "".join(link(c.lower() + ".html", "DELE " + c, (level or "").lower() + ".html") for c in LEVEL_NAMES)
    if table:
        nav = []
        for area, types in table.items():
            nav.append(f"<p>{AREAS[area]}</p>")
            nav += [link(type_path(level, area, slug), pr.label, active) for slug, pr in types.items()]
        side = ('<aside><details open><summary>출제 유형</summary>'
                f'<nav id="types" aria-label="영역별 출제 유형">{"".join(nav)}</nav></details></aside>')
        inner = f'<div class="wrap layout">{side}<main id="learning-content" tabindex="-1"><h1>{title}</h1>{body}</main></div>'
    else:
        inner = f'<main id="learning-content" class="wrap landing" tabindex="-1"><h1>{title}</h1>{body}</main>'
    listening = '<script src="listening.js" defer></script>' if audio_on else ""
    return f"""<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Lingua Arena</title>
<link rel="stylesheet" href="../hsk/study.css"><link rel="stylesheet" href="exam.css">
{listening}<script src="exam.js" defer></script>
<script src="https://lingua-arena.org/assets/exam-nav.js" defer></script>
</head><body>
<a class="skip" href="#learning-content">학습 내용으로 건너뛰기</a>
<header><nav class="wrap top" aria-label="상위 메뉴">
{link("https://lingua-arena.org/", "Lingua Arena")}{link("index.html", "DELE")}
</nav></header>
<div class="wrap level-bar"><nav id="levels" aria-label="레벨">{levels}</nav></div>
{inner}
</body></html>
"""


INTRO = {
    "A1": "스페인어 입문 수준: 일상 안내문, 짧은 메시지, 양식 작성과 기본 대화를 연습합니다.",
    "A2": "기초 수준: 공고·안내·메시지를 이해하고 경험과 계획을 간단히 표현합니다.",
    "B1": "독립 사용자 수준: 의견과 이유를 말하고 공식 서신을 쓰며 상황을 협상합니다.",
    "B2": "중상급: 논증이 있는 글과 발표, 반론 대응을 연습합니다.",
    "C1": "고급: 긴 자료를 종합하고 뉘앙스 있는 논증문과 발표를 준비합니다.",
    "C2": "최상급: 음성·문서 자료를 통합해 재구성하고 격식 있는 글과 토론을 연습합니다.",
}


def overview(level, table):
    secs = []
    for area, types in table.items():
        cards = "".join(f'<li>{link(type_path(level, area, slug), pr.label)}<span>{quantity(area, pr.count)}</span></li>'
                        for slug, pr in types.items())
        secs.append(f'<section><h2>{AREAS[area]}</h2><ul class="type-list">{cards}</ul></section>')
    totals = " · ".join(f"{AREAS[a]} {quantity(a, sum(p.count for p in t.values()))}" for a, t in table.items())
    return f"<p>{totals}</p><p>{escape(INTRO[level])}</p>" + "".join(secs)


def type_body(level, area, pr):
    entries = "".join(f'<article class="exercise"><h2>연습 {i}</h2>{h}</article>' for i, h in enumerate(pr.items, 1))
    return (f'<p>{link(level.lower() + ".html", "DELE " + level + " 연습")} · {AREAS[area]} · {quantity(area, pr.count)}</p>{entries}')


def build():
    counts = {}
    for level in LEVEL_NAMES:
        table = collect(level)
        counts[level] = {a: sum(i.count for i in t.values()) for a, t in table.items()}
        (OUTPUT / f"{level.lower()}.html").write_text(page(level, f"DELE {level} 연습", overview(level, table), table), encoding="utf-8")
        for area, types in table.items():
            for slug, pr in types.items():
                fn = type_path(level, area, slug)
                (OUTPUT / fn).write_text(page(level, f"DELE {level} {AREAS[area]} · {pr.label}", type_body(level, area, pr), table, fn,
                                              area in ("listen", "oral")), encoding="utf-8")
    links = "".join(f'<li>{link(l.lower() + ".html", "DELE " + l)}<span>' + " · ".join(quantity(a, n) for a, n in c.items()) + "</span></li>"
                    for l, c in counts.items())
    intro = ('<p>스페인어 DELE 대비 교재입니다. 레벨을 고른 뒤 영역과 출제 유형을 선택하세요.</p>'
             f'<h2>레벨별 연습</h2><ul class="type-list">{links}</ul>'
             '<p>듣기는 기기의 스페인어 음성을 사용합니다. 모든 문항은 연습용 오리지널 자료입니다.</p>')
    (OUTPUT / "index.html").write_text(page(None, "DELE 연습", intro), encoding="utf-8")
    return counts


if __name__ == "__main__":
    for level, c in build().items():
        print(level, c, sum(c.values()))
