"""Build the static TOEIC Vocabulary textbook from vocabulary_families.txt."""

import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from random import Random

from vocabulary_roots import AFFIX_BODY, group_roots, read_roots, root_file, root_questions, root_study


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


CHAPTER_SECTIONS = {
    "study": ("", "파생어 학습"),
    "sentences": ("-sentences", "문장 빈칸"),
    "phrases": ("-phrases", "결합 표현"),
}


def chapter_file(number, section="study"):
    suffix, _ = CHAPTER_SECTIONS[section]
    return f"chapter-{number:02}{suffix}.html"


def group_file(group):
    return "basic-roots.html" if group == "core" else f"roots-{group}.html"


def sidebar(units, roots, chapter=None, section=None, root_slug=None):
    prefix = "../" if chapter or root_slug else ""
    guide_current = ' aria-current="page"' if not (chapter or root_slug or section) else ""
    root_prefix = "" if prefix else "vocabulary/"
    affix_current = ' aria-current="page"' if root_slug == "affixes" else ""
    root_groups = []
    for group, (title, members) in group_roots(roots).items():
        group_current = ' aria-current="page"' if root_slug == f"group-{group}" else ""
        children = ""
        if group_current or any(root.slug == root_slug for root in members):
            links = []
            for root in members:
                current = ' aria-current="page"' if root.slug == root_slug else ""
                links.append(f'<li><a href="{root_file(root)}"{current}>{english(root.forms)}</a></li>')
            children = f'<ul class="drill-links">{"".join(links)}</ul>'
        root_groups.append(
            f'<li><a href="{root_prefix}{group_file(group)}"{group_current}>{escape(title)}</a>{children}</li>'
        )
    chapter_links = []
    for number, unit in enumerate(units, 1):
        href = root_prefix + chapter_file(number)
        children = ""
        if number == chapter:
            links = []
            for key, (_, label) in CHAPTER_SECTIONS.items():
                current = ' aria-current="page"' if key == section else ""
                links.append(f'<li><a href="{chapter_file(number, key)}"{current}>{label}</a></li>')
            children = f'<ul class="drill-links">{"".join(links)}</ul>'
        chapter_links.append(
            f'<li><a href="{href}">{number:02} {escape(unit.title)}</a>{children}</li>'
        )
    return f"""<aside class="sidebar" aria-label="토익 어휘 교재 탐색">
<div class="sidebar-panel" id="lesson-menu">
<p class="sidebar-heading">학습 메뉴</p>
<button type="button" class="menu-toggle" aria-controls="lesson-navigation" aria-expanded="false">학습 메뉴 펼치기</button>
<nav class="lesson-nav" id="lesson-navigation" aria-label="단원 및 연습">
<a href="{prefix}vocabulary.html"{guide_current}>교재 안내</a>
<ul>{''.join(root_groups)}</ul>
<p class="nav-label">접두사·접미사</p>
<ul><li><a href="{root_prefix}affixes.html"{affix_current}>접사로 단어 만들기</a></li></ul>
<p class="nav-label">TOEIC 상황별 응용</p>
<ul>{''.join(chapter_links)}</ul>
<p class="nav-label">보충 학습</p>
<ul><li><a href="{prefix}vocabulary-context.html"{' aria-current="page"' if section == 'supplement' else ''}>업무 상황별 표현과 실전 연습</a></li></ul>
</nav>
</div>
</aside>"""


def shell(title, description, body, units, roots, chapter=None, section=None, root_slug=None):
    prefix = "../" if chapter or root_slug else ""
    practice_script = '<script src="../practice.js"></script>' if section in ("sentences", "phrases", "root") else ""
    layout = f"""<header><nav class="wrap header-nav" aria-label="상위 메뉴">
<a class="brand" href="https://lingua-arena.org/" lang="en"><span class="brand-mark" aria-hidden="true">LA</span>Lingua Arena</a>
<div class="header-links">
<a href="{prefix}../toeic-grammar.html?view=study">Grammar</a>
<a href="{prefix}listening.html">L/C</a>
<a href="{prefix}reading.html">R/C</a>
</div>
</nav></header>
<div class="wrap study-layout">
{sidebar(units, roots, chapter, section, root_slug)}
<main id="learning-content" tabindex="-1">
{body}
</main>
</div>
<footer class="wrap"><a href="{prefix}vocabulary.html#contents">교재 목차</a></footer>
<script src="{prefix}study-menu.js"></script>"""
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
{layout}
{practice_script}
</body>
</html>
"""


def index_page(units, roots):
    root_groups = []
    for group, (title, members) in group_roots(roots).items():
        root_groups.append(
            f'<li id="roots-{group}"><a href="vocabulary/{group_file(group)}">{escape(title)}</a>'
            f' · 어근 {len(members)}개</li>'
        )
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
        "주요 어근의 기본 뜻과 의미 변화, 접두사와 접미사, TOEIC 어휘 응용을 함께 학습하는 교재.",
        f"""<h1>TOEIC Vocabulary</h1>
<p><span lang="en">port</span>가 ‘나르다’라면, <span lang="en">import</span>는 안으로, <span lang="en">export</span>는 밖으로 나르는 뜻에서 출발합니다. 주요 어근 {len(roots)}개와 단어 예시 {sum(len(root.entries) for root in roots)}개를 통해 의미가 어떻게 갈라지는지 살펴보고, 접두사와 접미사가 하는 일을 익힙니다.</p>
<section aria-labelledby="contents">
<h2 id="contents">어근 목차</h2>
<p>어근을 선택하면 기본 뜻, 관련 단어, 확인 문제가 한 페이지에 나옵니다. 고전 어근과 그리스어 결합형, 현대 영어에서 파생어와 합성어를 만드는 기본형을 묶어 비교합니다.</p>
<ul>{chr(10).join(root_groups)}</ul>
<p><a href="vocabulary/affixes.html">접사로 단어 만들기</a>에서 <span lang="en">-ment</span>를 비롯한 주요 접미사와 접두사를 비교하세요.</p>
</section>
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
<section aria-labelledby="application">
<h2 id="application">TOEIC 상황별 응용</h2>
<p>배운 원리를 업무 문장에서 적용합니다. 12개 단원에서 120개 어휘군과 문장 빈칸·결합 표현 문제 480개를 복습할 수 있습니다.</p>
<ul>
{chr(10).join(unit_links)}
</ul>
</section>
<p><a href="vocabulary-context.html">보충 강의 · 업무 상황별 표현과 실전 연습</a></p>""",
        units,
        roots,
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


def sentence_questions(unit, number):
    pairs = [(family, word) for family in unit.families for word in family.words]
    rng = Random(number)
    rng.shuffle(pairs)
    slots = [i % 4 for i in range(len(pairs))]
    rng.shuffle(slots)
    return [
        question_html(unit, family, word, i, slot)
        for i, ((family, word), slot) in enumerate(zip(pairs, slots), 1)
    ]


def phrase_questions(unit, number):
    questions = []
    for i, family in enumerate(unit.families, 1):
        candidates = []
        for word in family.words:
            pattern = rf"(?<![\w-]){re.escape(word.spelling)}(?![\w-])"
            blank, count = re.subn(pattern, "_____", word.phrase, count=1)
            if count:
                candidates.append((word, blank))
        if not candidates:
            raise ValueError(f"No phrase question for {family.head}")
        offset = i - 1 + number
        word, blank = candidates[offset % len(candidates)]
        questions.append(question_html(unit, family, word, i, offset % 4, blank))
    return questions


def study_body(unit):
    family_links = []
    lessons = []
    for i, family in enumerate(unit.families, 1):
        family_links.append(f'<li><a href="#family-{i}">{english(family.head)}</a></li>')
        lessons.append(lesson_card(family, i))
    return f"""<p class="rule">{escape(unit.guide)}</p>
<section aria-labelledby="study">
<h2 id="study">파생어 학습</h2>
<nav aria-label="어휘군"><ul>{''.join(family_links)}</ul></nav>
{chr(10).join(lessons)}
</section>"""


def practice_body(label, questions, instructions, key="practice"):
    grade_id = ' id="grade"' if key == "practice" else ""
    score_id = ' id="score"' if key == "practice" else ""
    return f"""<section aria-labelledby="{key}-title" id="{key}-questions">
<h2 id="{key}-title">{label} {len(questions)}문항</h2>
<p>{instructions}</p>
<noscript><p>온라인 채점과 해설을 보려면 JavaScript를 켜 주세요.</p></noscript>
<form id="{key}" data-practice>
{chr(10).join(questions)}
<button type="submit"{grade_id}>채점하고 해설 보기</button>
<button type="reset">다시 풀기</button>
<p{score_id} role="status" tabindex="-1"></p>
</form>
</section>"""


def chapter_page(units, roots, number, section, body):
    unit = units[number - 1]
    _, label = CHAPTER_SECTIONS[section]
    navigation = [
        f'<li><a href="{chapter_file(number, key)}">{name}</a></li>'
        for key, (_, name) in CHAPTER_SECTIONS.items()
        if key != section
    ]
    if number < len(units):
        navigation.append(f'<li><a href="{chapter_file(number + 1)}">다음 단원</a></li>')
    return shell(
        f"{number:02} {unit.title} · {label} · TOEIC Vocabulary",
        unit.guide,
        f"""<h1>{escape(unit.title)}</h1>
{body}
<nav aria-label="단원 이동"><ul>{''.join(navigation)}</ul></nav>""",
        units,
        roots,
        chapter=number,
        section=section,
    )


def root_practice(root):
    return practice_body(
        "확인 문제", root_questions(root),
        "문장 빈칸은 문맥으로 판단하고, 의미 구별과 어휘 대비는 같은 어근에서 뜻이 어떻게 갈라지는지 확인하세요."
        if any(entry.prompt for entry in root.entries)
        else "같은 어근에 속한 단어의 뜻을 구별하고, 두 단어를 짝지어 비교하세요.",
        key=f"practice-{root.slug}",
    )


def root_group_page(units, roots, group, title, members):
    links = "".join(
        f'<li id="{root.slug}"><a href="{root_file(root)}">{english(root.forms)}</a>'
        f' · {escape(root.meaning)}</li>'
        for root in members
    )
    return shell(
        title, f"{title}에 속한 어근 {len(members)}개를 학습합니다.",
        f'<h1>{escape(title)}</h1><p><a href="../vocabulary.html#contents">전체 어근 목차</a></p>'
        f'<ul>{links}</ul>',
        units, roots, root_slug=f"group-{group}",
    )


def previous_root_url(target):
    return f"""<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>어근 학습 페이지 이동</title>
<meta http-equiv="refresh" content="0; url={escape(target)}">
<p><a href="{escape(target)}">어근 학습으로 이동</a></p>
</html>
"""


def main():
    units = read_units()
    roots = read_roots()
    pages = {}
    for number, unit in enumerate(units, 1):
        sections = {
            "study": study_body(unit),
            "sentences": practice_body(
                "문장 빈칸", sentence_questions(unit, number),
                "품사를 정한 뒤 문맥과 결합 표현을 보고 빈칸에 들어갈 단어를 고르세요.",
            ),
            "phrases": practice_body(
                "결합 표현", phrase_questions(unit, number),
                "한국어 뜻과 품사에 맞춰 영어 표현을 완성하세요.",
            ),
        }
        for section, body in sections.items():
            pages[chapter_file(number, section)] = chapter_page(units, roots, number, section, body)
    for group, (title, members) in group_roots(roots).items():
        pages[group_file(group)] = root_group_page(units, roots, group, title, members)
    for root in roots:
        title = f"{root.forms} · {root.meaning}"
        heading = f"<h1>{english(root.forms)} · {escape(root.meaning)}</h1>"
        question_target = f"#practice-{root.slug}-questions"
        jump = (
            f'<p><a href="{group_file(root.group)}#{root.slug}">{escape(root.group_title)} 목록</a> · '
            f'<a href="{question_target}">확인 문제</a></p>'
        )
        pages[root_file(root)] = shell(
            title, root.note or f"{root.forms} 계열의 단어와 확인 문제를 학습합니다.",
            heading + jump + root_study(root) + root_practice(root),
            units, roots, section="root", root_slug=root.slug,
        )
        destination = root_file(root) + question_target
        pages[f"root-{root.slug}-practice.html"] = previous_root_url(destination)
    pages["affixes.html"] = shell(
        "접사로 단어 만들기", "영어의 주요 접두사와 접미사를 익힙니다.",
        "<h1>접사로 단어 만들기</h1>" + AFFIX_BODY, units, roots, root_slug="affixes",
    )
    OUTPUT.mkdir(exist_ok=True)
    for filename, page in pages.items():
        (OUTPUT / filename).write_text(page, encoding="utf-8", newline="\n")
    (TOEIC / "vocabulary.html").write_text(index_page(units, roots), encoding="utf-8", newline="\n")
    supplement = TOEIC / "vocabulary-context.html"
    context = supplement.read_text(encoding="utf-8")
    context = re.sub(
        r'<aside class="sidebar".*?</aside>',
        lambda _: sidebar(units, roots, section="supplement"),
        context, count=1, flags=re.S,
    )
    supplement.write_text(context, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
