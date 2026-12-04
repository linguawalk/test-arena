"""Generate the TOEIC Reading pages from the authored question banks."""

from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from random import Random
import re

from build_bank import load_patterns, load_scenarios
from reading_passage_bank import contexts, practice_sets


AUTHORING = Path(__file__).resolve().parent
TOEIC = AUTHORING.parent
OUTPUT = TOEIC / "reading"
PARTS = {5: "문장 완성", 6: "지문 완성", 7: "독해"}
GUIDES = {
    5: "주어와 동사를 먼저 표시합니다. 품사와 형태로 보기를 좁힌 뒤 뜻과 결합 표현을 비교하세요.",
    6: "문서의 목적을 먼저 파악합니다. 단어 빈칸은 문장 구조부터, 문장 삽입은 앞뒤의 지시어와 흐름부터 확인하세요.",
    7: "발신자와 수신자, 문서의 목적을 확인하세요. 복수 지문에서는 날짜·이름·주문번호로 정보를 연결하고 최근 변경 사항을 구분합니다.",
}
PASSAGES = {1: "단일 지문", 2: "이중 지문", 3: "삼중 지문"}
GRAMMAR_TOPICS = (
    "문장 구조와 품사", "명사", "관사와 한정사", "대명사와 지시어",
    "형용사와 부사", "주어와 동사의 수 일치", "시제와 상", "능동태와 수동태",
    "조동사와 가정", "부정사와 동명사", "분사와 분사구문", "전치사",
    "접속사와 연결 부사", "관계절", "명사절과 간접의문문", "비교와 병렬",
)


@dataclass(frozen=True)
class Question:
    prompt: str
    answer: str
    choices: tuple[str, ...]
    explanation: str

    @classmethod
    def parse(cls, line):
        prompt, answer, wrong, explanation = map(str.strip, line.split("|"))
        choices = (answer, *(option.strip() for option in wrong.split("~")))
        if len(choices) != 4 or len({item.casefold() for item in choices}) != 4:
            raise ValueError(f"Expected four distinct choices: {prompt}")
        if not all((*choices, prompt, explanation)):
            raise ValueError(f"Missing question content: {prompt}")
        return cls(prompt, answer, choices, explanation)


@dataclass
class Document:
    title: str
    paragraphs: list[str] = field(default_factory=list)


@dataclass
class Lesson:
    slug: str
    title: str
    guide: str
    category: str = ""
    questions: list[Question] = field(default_factory=list)
    documents: list[Document] = field(default_factory=list)


def read_bank(part, source_name=None):
    lessons = []
    source = AUTHORING / (source_name or f"reading_part{part}.txt")
    for number, raw in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            if line.startswith("@ "):
                slug, title, *rest = map(str.strip, line[2:].split("|"))
                category, guide = rest if part == 6 else ("", rest[0])
                lessons.append(Lesson(slug, title, guide, category))
            elif line.startswith(": ") or (part == 6 and line.startswith("> ") and lessons[-1].documents):
                lessons[-1].documents[-1].paragraphs.append(line[2:])
            elif line.startswith("> "):
                lessons[-1].documents.append(Document(line[2:]))
            else:
                lessons[-1].questions.append(Question.parse(line.removeprefix("? ")))
        except (ValueError, IndexError) as error:
            raise ValueError(f"{source.name}:{number}: {error}") from error
    if not lessons or len({lesson.slug for lesson in lessons}) != len(lessons):
        raise ValueError(f"Part {part}: empty bank or duplicate lesson ID")
    for lesson in lessons:
        size = len(lesson.documents)
        if any(not doc.paragraphs for doc in lesson.documents):
            raise ValueError(f"Missing passage in {lesson.slug}")
        if part == 5 and (size or not lesson.questions or any(q.prompt.count("_____") != 1 for q in lesson.questions)):
            raise ValueError(f"Invalid Part 5 set: {lesson.slug}")
        if part == 6:
            if size != 1 or len(lesson.questions) != 4:
                raise ValueError(f"Invalid Part 6 set: {lesson.slug}")
            blanks = re.findall(r"\[(\d+)\]", " ".join(lesson.documents[0].paragraphs))
            if blanks != ["1", "2", "3", "4"] or sum(q.prompt == "문장 삽입" for q in lesson.questions) != 1:
                raise ValueError(f"Invalid Part 6 blanks: {lesson.slug}")
        if part == 7:
            if not (size == 1 and 2 <= len(lesson.questions) <= 4 or size in (2, 3) and len(lesson.questions) == 5):
                raise ValueError(f"Invalid Part 7 set: {lesson.slug}")
            lesson.category = PASSAGES[size]
    return lessons


def extended_bank(banks):
    settings = contexts()
    grammar_settings = load_scenarios()
    grammar = []
    for chapter, patterns in load_patterns().items():
        index = int(chapter) - 1
        questions = []
        for pattern_index, (_, stem, key, wrong, explanation) in enumerate(patterns):
            for area, scenarios in enumerate(grammar_settings):
                context = scenarios[(index + pattern_index + area) % len(scenarios)]
                answer = key.format_map(context)
                distractors = tuple(option.format_map(context) for option, _ in wrong)
                reasoning = explanation.format_map(context) + " " + " ".join(
                    f"{option.format_map(context)} · {note.format_map(context)}"
                    for option, note in wrong
                )
                questions.append(Question(stem.format_map(context), answer, (answer, *distractors), reasoning))
        Random(chapter).shuffle(questions)
        grammar.append(Lesson(
            f"transfer-{chapter}", f"{chapter} {GRAMMAR_TOPICS[index]}",
            "문법 교재에서 다루는 네 유형을 업무 상황 여덟 가지에 적용합니다.",
            "문법 교재 연계 변형", questions,
        ))
    banks[5].extend(grammar)

    patterns = read_bank(6, "reading_part6_patterns.txt")
    for pattern_index, pattern in enumerate(patterns):
        for serial in range(8):
            setting = settings[(pattern_index * 5 + serial * 7) % len(settings)]
            values = vars(setting)
            document = pattern.documents[0]
            questions = [
                Question(
                    q.prompt, q.answer.format_map(values),
                    tuple(option.format_map(values) for option in q.choices),
                    q.explanation.format_map(values),
                )
                for q in pattern.questions
            ]
            banks[6].append(Lesson(
                f"{pattern.slug}-{serial+1:02}", f"{pattern.title} · {setting.topic}",
                pattern.guide, f"{pattern.category} · {pattern.title}", questions,
                [Document(document.title.format_map(values), [p.format_map(values) for p in document.paragraphs])],
            ))

    for slug, title, guide, size, kind, documents, questions in practice_sets(settings):
        banks[7].append(Lesson(
            slug, title, guide, f"{PASSAGES[size]} · {kind}",
            [Question(*question) for question in questions],
            [Document(*document) for document in documents],
        ))


def link(href, label, current=False):
    state = ' aria-current="page"' if current else ""
    return f'<a href="{escape(href)}"{state}>{escape(label)}</a>'


def filename(part, lesson):
    return f"part{part}-{lesson.slug}.html"


def lesson_categories(lessons):
    groups = {}
    for lesson in lessons:
        groups.setdefault(lesson.category or "유형별 연습", []).append(lesson)
    return groups


def sidebar(banks, page, part):
    home = page == "reading.html"
    folder = "reading/" if home else ""
    overview = "reading.html" if home else "../reading.html"
    assets = "" if home else "../"
    sections = []
    for number, title in PARTS.items():
        target = f"part{number}.html"
        parent = link(folder + target, f"Part {number} · {title}")
        children = ""
        if part == number:
            current = (
                banks[number][0] if page == target
                else next(item for item in banks[number] if filename(number, item) == page)
            )
            categories = []
            for category, lessons in lesson_categories(banks[number]).items():
                entry = f'<li>{link(filename(number, lessons[0]), category)}'
                if current in lessons:
                    entries = "".join(
                        f'<li>{link(filename(number, item), item.title, item == current)}</li>'
                        for item in lessons
                    )
                    entry += f'<ul class="drill-links">{entries}</ul>'
                categories.append(entry + "</li>")
            children = f'<ul class="drill-links">{"".join(categories)}</ul>'
        sections.append(f"<li>{parent}{children}</li>")
    return f"""<aside class="sidebar" aria-label="토익 읽기 교재 탐색">
<div class="sidebar-panel" id="lesson-menu">
<p class="sidebar-heading">학습 메뉴</p>
<button type="button" class="menu-toggle" aria-controls="lesson-navigation" aria-expanded="false">학습 메뉴 펼치기</button>
<nav class="lesson-nav" id="lesson-navigation" aria-label="읽기 단원">
{link(overview, "교재 안내", home)}
<p class="nav-label">파트별 학습</p><ul>{''.join(sections)}</ul>
<p class="nav-label">종합 실전</p>
<ul>{''.join(f'<li>{link(folder + f"mock-{n:02}.html", f"R/C 모의 세트 {n:02} · 100문항", page == f"mock-{n:02}.html")}</li>' for n in range(1, 4))}</ul>
<p class="nav-label">다른 교재</p>
<ul><li>{link(assets + "../toeic-grammar.html?view=study", "토익 문법")}</li>
<li>{link(assets + "vocabulary.html", "토익 어휘")}</li>
<li>{link(assets + "listening.html", "토익 듣기")}</li></ul>
</nav></div></aside>"""


def html_page(title, body, banks, page, part=None, graded=False):
    assets = "" if page == "reading.html" else "../"
    practice = f'<script src="{assets}practice.js"></script>' if graded else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | test-arena</title>
<meta name="description" content="TOEIC Reading Part 5~7 교재와 실전 연습">
<link rel="stylesheet" href="{assets}study-layout.css">
<link rel="stylesheet" href="{assets}reading.css">
</head>
<body>
<a class="skip-link" href="#learning-content">학습 내용으로 건너뛰기</a>
<header><nav class="wrap header-nav" aria-label="상위 메뉴">
<a class="brand" href="https://lingua-arena.org/" lang="en"><span class="brand-mark" aria-hidden="true">LA</span>Lingua Arena</a>
<div class="header-links">
{link(assets + "../toeic-grammar.html?view=study", "Grammar")}
{link(assets + "vocabulary.html", "Vocabulary")}
{link(assets + "listening.html", "L/C")}
</div>
</nav></header>
<div class="wrap study-layout">
{sidebar(banks, page, part)}
<main id="learning-content" tabindex="-1">{body}</main>
</div>
<footer class="wrap">{link(assets + "reading.html#contents", "읽기 교재 목차")}</footer>
<script src="{assets}study-menu.js"></script>
{practice}
</body>
</html>
"""


def render_question(question, number, rng, part):
    choices = list(question.choices)
    rng.shuffle(choices)
    key = choices.index(question.answer)
    letters = "ABCD"
    options = [
        f'<label><input type="radio" name="q{number}" value="{index}">'
        f'<span>{letters[index]}. <span lang="en">{escape(choice)}</span></span></label>'
        for index, choice in enumerate(choices)
    ]
    prompt = (
        f'빈칸 [{number}] <small>· {escape(question.prompt)}</small>'
        if part == 6 else f'<span lang="en">{escape(question.prompt)}</span>'
    )
    return f"""<fieldset class="rc-question bank-question" data-answer="{key}" id="q{number}">
<legend>{number}. {prompt}</legend>
{chr(10).join(options)}
<details class="feedback"><summary>정답과 해설</summary>
<p><strong class="result"></strong> <strong>정답 {letters[key]}. <span lang="en">{escape(question.answer)}</span></strong></p>
<p>{escape(question.explanation)}</p>
</details>
</fieldset>"""


def render_set(part, lesson, start, rng):
    elements = []
    for document in lesson.documents:
        paragraphs = []
        for paragraph in document.paragraphs:
            text = escape(paragraph)
            if part == 6:
                text = re.sub(
                    r"\[(\d+)\]",
                    lambda m: f'<strong class="rc-blank">[{start + int(m.group(1)) - 1}] _____</strong>',
                    text,
                )
            paragraphs.append(f"<p>{text}</p>")
        elements.append(
            f'<article class="rc-passage" lang="en"><h3>{escape(document.title)}</h3>'
            f'{"".join(paragraphs)}</article>'
        )
    elements.extend(render_question(question, start + offset, rng, part) for offset, question in enumerate(lesson.questions))
    return "\n".join(elements)


def practice_form(body):
    return f"""<form id="practice" data-practice>
{body}
<div class="rc-actions"><button type="submit" id="grade">채점하고 해설 보기</button>
<button type="reset">다시 풀기</button></div>
<p id="score" role="status" tabindex="-1"></p>
</form>"""


def overview(banks):
    totals = {part: sum(len(item.questions) for item in lessons) for part, lessons in banks.items()}
    entries = "".join(
        f'<li>{link(f"reading/part{part}.html", f"Part {part} · {title}")} · {totals[part]}문항</li>'
        for part, title in PARTS.items()
    )
    return f"""<h1>TOEIC Reading</h1>
<p>문장 구조를 판단하는 Part 5, 글의 흐름을 완성하는 Part 6, 문서의 근거를 찾는 Part 7을 연습합니다. 연습 문제 {sum(totals.values())}문항에 한국어 정답 해설이 있습니다.</p>
<h2 id="contents">파트 목차</h2><ul>{entries}</ul>
<h2>학습 순서</h2>
<ol><li>왼쪽에서 파트나 유형을 선택하면 첫 세트가 열립니다.</li>
<li>같은 유형의 다른 세트도 왼쪽에서 바로 열고, 문항마다 정답과 해설을 펼쳐 근거를 확인합니다.</li>
<li>유형별 학습을 마치면 {link("reading/mock-01.html", "모의 세트 01")} · {link("reading/mock-02.html", "02")} · {link("reading/mock-03.html", "03")}에서 각 100문항을 풀어 봅니다.</li></ol>
<p>{link("../toeic-grammar.html?view=study", "문법 교재")} · {link("vocabulary.html", "어휘 교재")} · {link("listening.html", "L/C 교재")}</p>
<p><small>기본 세트와 상황별 변형을 합한 문항 수입니다. 모의 세트 재수록분은 제외했습니다. Part 5 연계 변형은 문법 교재의 유형을 다시 연습할 수 있도록 구성했습니다.</small></p>
<p><small>시험 구성 참고 {link("https://www.ets.org/toeic/about/listening-reading.html", "ETS TOEIC Listening and Reading")}</small></p>"""


def part_guide(part):
    guide = f'<p>{GUIDES[part]}</p>'
    if part == 7:
        guide += """<ul><li><strong>목적·주제</strong> 문서가 처음 제시하는 상황과 마지막 요청을 연결합니다.</li>
<li><strong>세부 정보·바꿔 쓰기</strong> 질문의 표현을 원문에서 다른 말로 나타낸 부분을 찾습니다.</li>
<li><strong>어휘·지시어·문장 삽입</strong> 단어의 사전 뜻보다 앞뒤 문장의 흐름을 확인합니다.</li>
<li><strong>추론·복수 지문</strong> 조건표와 요청, 일정표와 변경 공지에서 서로 보완하는 근거를 찾습니다.</li></ul>"""
    return f"<details><summary>Part {part} 풀이 전략</summary>{guide}</details>"


def practice_page(part, lesson, lessons, landing=False):
    index = lessons.index(lesson)
    steps = []
    if index:
        steps.append(link(filename(part, lessons[index - 1]), "← 이전 세트"))
    if index + 1 < len(lessons):
        steps.append(link(filename(part, lessons[index + 1]), "다음 세트 →"))
    pager = f'<nav class="rc-pager" aria-label="연습 세트 이동">{"".join(steps)}</nav>' if steps else ""
    name = f"Part {part} · {PARTS[part]}"
    if landing:
        heading = f"<h1>{name}</h1>{part_guide(part)}<h2>{escape(lesson.title)}</h2>"
    else:
        heading = f'<p>{link(f"part{part}.html", name)}</p><h1>{escape(lesson.title)}</h1>'
    content = render_set(part, lesson, 1, Random(filename(part, lesson)))
    return f"""{heading}
<p>{len(lesson.questions)}문항 · {link("#grade", "채점으로 이동")}</p>
<p>{escape(lesson.guide)}</p>
{practice_form(content)}
{pager}"""


def mock_page(banks, edition, base_counts):
    if edition == 1:
        original = {part: lessons[:base_counts[part]] for part, lessons in banks.items()}
        mixed = [question for lesson in original[5] for question in lesson.questions[:2]]
        mixed.extend(lesson.questions[2] for lesson in original[5][:30 - len(mixed)])
        categories = {lesson.category: lesson for lesson in reversed(original[6])}
        part6 = list(categories.values())[:4]
        part7 = [
            lesson for size, total in ((1, 10), (2, 2), (3, 3))
            for lesson in [entry for entry in original[7] if len(entry.documents) == size][:total]
        ]
    else:
        added = {part: lessons[base_counts[part]:] for part, lessons in banks.items()}
        offset = edition - 2
        mixed = [q for lesson in added[5][offset*8:(offset+1)*8] for q in lesson.questions[:4]][:30]
        part6 = [added[6][offset*32 + i*8 + offset] for i in range(4)]
        original_single = [lesson for lesson in banks[7][:base_counts[7]] if len(lesson.documents) == 1 and len(lesson.questions) == 3]
        part7 = original_single[offset*3:offset*3+3]
        for size, total in ((1, 5), (2, 2), (3, 3)):
            options = [lesson for lesson in added[7] if len(lesson.documents) == size]
            part7.extend(options[offset*total:(offset+1)*total])
    Random(f"mock-part5-{edition}").shuffle(mixed)
    chosen = {5: [Lesson("mock", "문장 완성", "", questions=mixed)], 6: part6, 7: part7}
    counts = [sum(len(lesson.questions) for lesson in chosen[part]) for part in PARTS]
    if counts != [30, 16, 54]:
        raise ValueError(f"Unexpected mock composition: {counts}")
    sections = []
    number = 101
    rng = Random(f"mock-{edition:02}")
    for part in PARTS:
        sections.append(f'<h2 id="part{part}">Part {part} · {PARTS[part]}</h2>')
        for lesson in chosen[part]:
            if part != 5:
                end = number + len(lesson.questions) - 1
                sections.append(f"<p><strong>{number}–{end}번</strong></p>")
            sections.append(render_set(part, lesson, number, rng))
            number += len(lesson.questions)
    return f"""<h1>R/C 모의 세트 {edition:02}</h1>
<p>유형별 연습에서 고른 100문항입니다. Part 5는 30문항, Part 6는 16문항, Part 7은 54문항입니다. 실전처럼 연습할 때는 75분을 따로 재고 마지막에 한 번만 채점해 보세요.</p>
<p>{link("#part5", "Part 5")} · {link("#part6", "Part 6")} · {link("#part7", "Part 7")} · {link("#grade", "채점으로 이동")}</p>
{practice_form(chr(10).join(sections))}"""


def main():
    banks = {part: read_bank(part) for part in PARTS}
    base_counts = {part: len(lessons) for part, lessons in banks.items()}
    extended_bank(banks)
    questions = [q for lessons in banks.values() for lesson in lessons for q in lesson.questions]
    sentences = [q.prompt for lesson in banks[5] for q in lesson.questions]
    if len(questions) < 2000 or len(sentences) != len(set(sentences)):
        raise ValueError("Expected at least 2,000 items and no duplicate Part 5 prompts")
    for part in (6, 7):
        texts = [
            tuple(tuple(document.paragraphs) for document in lesson.documents)
            for lesson in banks[part]
        ]
        if len(texts) != len(set(texts)):
            raise ValueError(f"Duplicate passage set in Part {part}")
    pages = {}
    for edition in range(1, 4):
        page = f"mock-{edition:02}.html"
        pages[page] = html_page(
            f"R/C 모의 세트 {edition:02}", mock_page(banks, edition, base_counts), banks, page, graded=True,
        )
    for part, lessons in banks.items():
        page = f"part{part}.html"
        ordered = [lesson for items in lesson_categories(lessons).values() for lesson in items]
        pages[page] = html_page(
            f"Part {part} · {PARTS[part]}", practice_page(part, lessons[0], ordered, landing=True),
            banks, page, part, graded=True,
        )
        for lesson in ordered:
            page = filename(part, lesson)
            pages[page] = html_page(lesson.title, practice_page(part, lesson, ordered), banks, page, part, graded=True)
    OUTPUT.mkdir(exist_ok=True)
    for page, rendered in pages.items():
        (OUTPUT / page).write_text(rendered, encoding="utf-8", newline="\n")
    (TOEIC / "reading.html").write_text(
        html_page("TOEIC Reading", overview(banks), banks, "reading.html"), encoding="utf-8", newline="\n",
    )
    for part, lessons in banks.items():
        print(f"Part {part}: {len(lessons)} sets, {sum(len(x.questions) for x in lessons)} questions")
    print(f"{len(pages) + 1} pages, {len(questions)} bank questions (mock tests excluded)")


if __name__ == "__main__":
    main()
