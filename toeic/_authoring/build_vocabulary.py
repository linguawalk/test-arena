"""Build the static TOEIC Vocabulary textbook from vocabulary_families.txt."""

import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from random import Random


TOEIC = Path(__file__).resolve().parents[1]
SOURCE = Path(__file__).with_name("vocabulary_families.txt")
OUTPUT = TOEIC / "vocabulary"
ROLES = {
    "V": "동사",
    "N": "명사",
    "P": "사람·주체 명사",
    "A": "형용사",
    "D": "부사",
}


@dataclass(frozen=True)
class Word:
    role: str
    spelling: str
    meaning: str
    phrase: str
    prompt: str


@dataclass(frozen=True)
class Family:
    head: str
    note: str
    words: tuple[Word, ...]


@dataclass
class Unit:
    title: str
    guide: str
    families: list[Family]


def read_units():
    units = []
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = [part.strip() for part in line.split("|")]
        if line.startswith("@ "):
            title, guide = fields
            units.append(Unit(title[2:], guide, []))
            continue
        head, note, *entries = fields
        words = tuple(Word(*entry.split("~")) for entry in entries)
        if len(words) != 3 or len({(word.role, word.spelling) for word in words}) != 3:
            raise ValueError(f"{head}: expected three distinct word entries")
        for word in words:
            if word.role not in ROLES or word.prompt.count("_____") != 1:
                raise ValueError(f"{head}: invalid entry for {word.spelling}")
        units[-1].families.append(Family(head, note, words))
    if len(units) != 12 or any(len(unit.families) != 10 for unit in units):
        raise ValueError("Expected twelve units with ten families each")
    heads = [family.head for unit in units for family in unit.families]
    if len(heads) != len(set(heads)):
        raise ValueError("Family headings must be unique")
    return units


def english(value):
    return f'<span lang="en">{escape(value)}</span>'


def chapter_file(number):
    return f"chapter-{number:02}.html"


def sidebar(units, chapter=None):
    prefix = "../" if chapter else ""
    guide_current = ' aria-current="page"' if chapter is None else ""
    chapter_links = []
    for number, unit in enumerate(units, 1):
        href = chapter_file(number) if chapter else f"vocabulary/{chapter_file(number)}"
        current = ' aria-current="page"' if number == chapter else ""
        children = ""
        if number == chapter:
            children = (
                '<ul class="drill-links">'
                '<li><a href="#study">파생어 학습</a></li>'
                '<li><a href="#quiz">문장 빈칸</a></li>'
                '<li><a href="#phrase-quiz">결합 표현</a></li>'
                '<li><a href="#grade">채점</a></li></ul>'
            )
        chapter_links.append(
            f'<li><a href="{href}"{current}>{number:02} {escape(unit.title)}</a>{children}</li>'
        )
    return f"""<aside class="sidebar" aria-label="토익 어휘 교재 탐색">
<div class="sidebar-panel" id="lesson-menu">
<p class="sidebar-heading">학습 메뉴</p>
<button type="button" class="menu-toggle" aria-controls="lesson-navigation" aria-expanded="false">학습 메뉴 펼치기</button>
<nav class="lesson-nav" id="lesson-navigation" aria-label="단원 및 연습">
<a href="{prefix}vocabulary.html"{guide_current}>교재 안내</a>
<p class="nav-label">어휘 단원</p>
<ul>{''.join(chapter_links)}</ul>
<p class="nav-label">보충 학습</p>
<ul><li><a href="{prefix}vocabulary-context.html">업무 상황별 표현과 실전 연습</a></li></ul>
</nav>
</div>
</aside>"""


def shell(title, description, body, units, chapter=None):
    prefix = "../" if chapter else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | Test Arena</title>
<meta name="description" content="{escape(description)}">
<link rel="stylesheet" href="{prefix}grammar.css">
<link rel="stylesheet" href="{prefix}study-layout.css">
<link rel="stylesheet" href="{prefix}vocabulary.css">
</head>
<body>
<a class="skip-link" href="#learning-content">학습 내용으로 건너뛰기</a>
<header><nav class="wrap header-nav" aria-label="상위 메뉴">
<a class="brand" href="{prefix}../">test-arena</a>
<a href="{prefix}vocabulary.html">토익 어휘</a>
</nav></header>
<div class="wrap study-layout">
{sidebar(units, chapter)}
<main id="learning-content" tabindex="-1">
{body}
</main>
</div>
<footer class="wrap"><a href="{prefix}vocabulary.html#contents">교재 목차</a></footer>
<script src="{prefix}study-menu.js"></script>
{'<script src="../practice.js"></script>' if chapter else ''}
</body>
</html>
"""


def index_page(units):
    unit_links = []
    for number, unit in enumerate(units, 1):
        families = " · ".join(english(family.head) for family in unit.families)
        link = f"vocabulary/{chapter_file(number)}"
        unit_links.append(
            f'<li><a href="{link}">{number:02} {escape(unit.title)}</a>'
            f' · 문장 빈칸과 결합 표현 40문항<details><summary>학습 어휘군</summary>'
            f'<p>{families}</p></details></li>'
        )
    return shell(
        "TOEIC Vocabulary",
        "TOEIC 업무 어휘를 파생어군과 품사, 결합 표현, 문맥으로 익히는 12개 단원 교재.",
        f"""<h1>TOEIC Vocabulary</h1>
<p>기본형 하나에서 시작해 파생어의 품사와 뜻을 비교하세요. 12개 단원에서 120개 어휘군을 다룹니다. 결합 표현 360개와 문장 예문 360개를 읽고, 문장 빈칸 360문항과 결합 표현 120문항을 풀 수 있습니다.</p>
<section aria-labelledby="how-to">
<h2 id="how-to">파생어를 고르는 순서</h2>
<ol class="step-list">
<li>빈칸의 자리를 확인합니다. 조동사 뒤에는 동사 원형이 오며, 명사를 꾸미는 자리에는 형용사나 명사가 올 수 있습니다.</li>
<li>기본형과 접사를 비교합니다. <span lang="en">-tion</span>과 <span lang="en">-ment</span>는 흔히 행위나 결과를, <span lang="en">-able</span>은 가능성을 나타냅니다. 철자가 달라지는 형태도 함께 확인합니다.</li>
<li>같은 품사가 남으면 문맥을 봅니다. <span lang="en">employer</span>와 <span lang="en">employee</span>는 모두 사람 명사입니다. 누가 고용하고 누가 고용되는지에 따라 답이 달라집니다.</li>
<li>자주 함께 쓰는 말까지 익힙니다. <span lang="en">comply with a rule</span>처럼 동사와 전치사를 묶어 읽으면 실제 문장에서도 표현을 알아보기 쉽습니다.</li>
</ol>
<p>단어 끝 모양은 단서입니다. 같은 철자가 여러 품사로 쓰이거나, 철자가 비슷해도 뜻이 달라지는 경우에는 문장 속 쓰임으로 판단하세요.</p>
</section>
<section aria-labelledby="patterns">
<h2 id="patterns">자주 나오는 파생 방식</h2>
<dl>
<dt><strong>행위와 결과를 나타내는 명사</strong></dt>
<dd><span lang="en">inspect → inspection</span>은 검사 절차, <span lang="en">assign → assignment</span>는 배정 과정이나 배정된 일입니다. 같은 명사형이라도 문장에서는 절차와 결과물이 다르게 쓰입니다.</dd>
<dt><strong>행위자와 대상</strong></dt>
<dd><span lang="en">employ → employer / employee</span>에서 <span lang="en">employer</span>는 고용주, <span lang="en">employee</span>는 직원입니다. <span lang="en">trainer</span>는 가르치는 사람, <span lang="en">trainee</span>는 배우는 사람입니다.</dd>
<dt><strong>가능성·상태·기능을 나타내는 형용사</strong></dt>
<dd><span lang="en">adjustable</span>은 조정할 수 있는, <span lang="en">adjusted</span>는 조정한 결과 상태입니다. <span lang="en">protective</span>는 보호 기능을 설명합니다.</dd>
<dt><strong>형용사에서 명사와 부사로</strong></dt>
<dd><span lang="en">accurate → accuracy</span>는 정확한 정도의 이름이고, <span lang="en">accurate → accurately</span>는 동작을 수행하는 방식입니다.</dd>
<dt><strong>접두사와 부정</strong></dt>
<dd><span lang="en">unauthorized</span>는 허가받지 않은 상태, <span lang="en">nonconforming</span>은 기준에 맞지 않는 상태입니다. 기본 뜻을 파악한 뒤 문장에 허가나 기준을 나타내는 단서가 있는지 살피세요.</dd>
<dt><strong>철자가 달라지는 계열</strong></dt>
<dd><span lang="en">maintain → maintenance</span>, <span lang="en">analyze → analysis</span>, <span lang="en">advise → advice</span>는 철자가 달라집니다. 기본형에 접사만 붙이는 규칙으로 외우기보다 실제 형태를 짝지어 읽으세요.</dd>
<dt><strong>같은 철자와 여러 품사</strong></dt>
<dd><span lang="en">refund the fee</span>에서 <span lang="en">refund</span>는 동사이고, <span lang="en">issue a refund</span>에서는 명사입니다. 같은 철자라도 관사나 목적어 같은 주변 단서로 구분합니다.</dd>
</dl>
</section>
<section aria-labelledby="contents">
<h2 id="contents">단원 목차</h2>
<ul>
{chr(10).join(unit_links)}
</ul>
</section>
<p><a href="vocabulary-context.html">보충 강의 · 업무 상황별 표현과 실전 연습</a></p>""",
        units,
    )


def lesson_card(family, number):
    rows = []
    for word in family.words:
        sentence = word.prompt.replace("_____", word.spelling)
        sentence = sentence[0].upper() + sentence[1:]
        rows.append(
            f"<div><dt>{english(word.spelling)} <small>{ROLES[word.role]}</small></dt>"
            f"<dd>{escape(word.meaning)}"
            f'<p class="vocab-phrase"><strong>결합</strong> {english(word.phrase)}</p>'
            f'<p class="vocab-example"><strong>예문</strong> {english(sentence)}</p>'
            "</dd></div>"
        )
    return (
        f'<article class="pattern" id="family-{number}"><h3>{english(family.head)}</h3>'
        f"<p>{escape(family.note)}</p>"
        f'<dl class="vocab-forms">{"".join(rows)}</dl></article>'
    )


def choose_foil(unit, family, target, used, number):
    spellings = {word.spelling for word in family.words} | used
    # Reserve the extra choice for a different grammatical role so that a
    # neighbouring family does not accidentally introduce another answer.
    safe_roles = {
        "V": ("D", "A"), "N": ("D", "V"), "P": ("D", "V"),
        "A": ("D", "V"), "D": ("V", "N"),
    }
    twins = {
        word.spelling
        for item in unit.families
        for word in item.words
        if sum(other.spelling == word.spelling for other in item.words) > 1
    }
    candidates = [
        word
        for other_family in unit.families
        if other_family is not family
        for word in other_family.words
        if word.spelling not in spellings | twins and word.role in safe_roles[target.role]
    ]
    if not candidates:
        raise ValueError(f"No suitable distractor for {target.spelling}")
    return candidates[number % len(candidates)]


def question_html(unit, family, target, number, slot, phrase_blank=None):
    alternatives = {
        word.spelling: word for word in family.words if word.spelling != target.spelling
    }
    # Identical spellings across roles cannot be shown as separate options.
    while len(alternatives) < 3:
        foil = choose_foil(unit, family, target, set(alternatives), number)
        alternatives[foil.spelling] = foil
    options = list(alternatives.values())
    options.insert(slot, target)
    labels = []
    for i, word in enumerate(options):
        labels.append(
            f'<label><input type="radio" name="q{number}" value="{i}">'
            f'{english(f"{chr(65 + i)}. {word.spelling}")}</label>'
        )
    contrasts = " · ".join(
        f"{english(word.spelling)} ({ROLES[word.role]}, {escape(word.meaning)})"
        for word in alternatives.values()
    )
    answer = english(f"{chr(65 + slot)}. {target.spelling}")
    prompt = english(target.prompt)
    if phrase_blank:
        prompt = f"{english(phrase_blank)} · {escape(target.meaning)} ({ROLES[target.role]})"
    return f"""<fieldset data-answer="{slot}">
<legend>{number}. {prompt}</legend>
{chr(10).join(labels)}
<div class="feedback" hidden><strong class="result"></strong> 정답 {answer}
<p><strong>{ROLES[target.role]}</strong> · {escape(target.meaning)}. {escape(family.note)}</p>
<p><strong>결합</strong> {english(target.phrase)}</p>
<p><strong>보기 비교</strong> {contrasts}</p>
</div>
</fieldset>"""


def chapter_page(units, number):
    unit = units[number - 1]
    family_links = []
    lessons = []
    pairs = []
    for i, family in enumerate(unit.families, 1):
        family_links.append(f'<li><a href="#family-{i}">{english(family.head)}</a></li>')
        lessons.append(lesson_card(family, i))
        pairs.extend((family, word) for word in family.words)
    rng = Random(number)
    rng.shuffle(pairs)
    slots = [i % 4 for i in range(len(pairs))]
    rng.shuffle(slots)
    questions = [
        question_html(unit, family, word, i, slot)
        for i, ((family, word), slot) in enumerate(zip(pairs, slots), 1)
    ]
    phrase_questions = []
    for i, family in enumerate(unit.families):
        candidates = []
        for word in family.words:
            pattern = rf"(?<![\w-]){re.escape(word.spelling)}(?![\w-])"
            blank, count = re.subn(pattern, "_____", word.phrase, count=1)
            if count:
                candidates.append((word, blank))
        if not candidates:
            raise ValueError(f"No phrase question for {family.head}")
        word, blank = candidates[(i + number) % len(candidates)]
        phrase_questions.append(question_html(unit, family, word, 31 + i, (i + number) % 4, blank))
    navigation = ['<li><a href="../vocabulary.html#contents">전체 단원 목차</a></li>']
    if number > 1:
        navigation.insert(0, f'<li><a href="{chapter_file(number - 1)}">이전 단원</a></li>')
    if number < len(units):
        navigation.append(f'<li><a href="{chapter_file(number + 1)}">다음 단원</a></li>')
    return shell(
        f"{number:02} {unit.title} · TOEIC Vocabulary",
        unit.guide,
        f"""<h1>{escape(unit.title)}</h1>
<p class="rule">{escape(unit.guide)}</p>
<p class="unit-links"><a href="#study">파생어 학습</a><a href="#quiz">문장 빈칸 30문항</a><a href="#phrase-quiz">결합 표현 10문항</a><a href="#grade">채점으로 이동</a></p>
<section aria-labelledby="study">
<h2 id="study">파생어 학습</h2>
<nav aria-label="어휘군"><ul>{''.join(family_links)}</ul></nav>
{chr(10).join(lessons)}
</section>
<section aria-labelledby="quiz">
<h2 id="quiz">문장 빈칸 30문항</h2>
<p>학습 예문을 빈칸으로 바꿔 다시 풀어 봅니다. 품사를 정한 뒤 문맥과 결합 표현으로 답을 고르세요.</p>
<noscript><p>온라인 채점과 해설을 보려면 JavaScript를 켜 주세요.</p></noscript>
<form id="practice">
{chr(10).join(questions)}
<h3 id="phrase-quiz">결합 표현 10문항</h3>
<p>한국어 뜻과 품사에 맞춰 영어 표현을 완성하세요.</p>
{chr(10).join(phrase_questions)}
<button type="submit" id="grade">채점하고 해설 보기</button>
<button type="reset">다시 풀기</button>
<p id="score" role="status" tabindex="-1"></p>
</form>
</section>
<nav aria-label="단원 이동"><ul>{''.join(navigation)}</ul></nav>""",
        units,
        chapter=number,
    )


def main():
    units = read_units()
    pages = [chapter_page(units, number) for number in range(1, len(units) + 1)]
    OUTPUT.mkdir(exist_ok=True)
    for number, page in enumerate(pages, 1):
        (OUTPUT / chapter_file(number)).write_text(page, encoding="utf-8", newline="\n")
    (TOEIC / "vocabulary.html").write_text(index_page(units), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
