"""Read and render the root-based study material."""

from dataclasses import dataclass
from html import escape
from pathlib import Path
from random import Random


SOURCE = Path(__file__).with_name("vocabulary_roots.txt")
CATALOG = Path(__file__).with_name("vocabulary_root_catalog.txt")
EXPANSION = Path(__file__).with_name("vocabulary_root_expansion.txt")
ATLAS = Path(__file__).with_name("vocabulary_root_atlas.txt")


@dataclass(frozen=True)
class Entry:
    word: str
    role: str
    structure: str
    development: str
    meaning: str
    phrase: str
    prompt: str


@dataclass
class Root:
    slug: str
    forms: str
    meaning: str
    note: str
    reference: str
    entries: list[Entry]
    group: str = "core"
    group_title: str = "기본 어근"


def read_roots():
    roots = []
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = [part.strip() for part in line.split("|")]
        if line.startswith("@ "):
            slug, forms, meaning, note, reference = fields
            roots.append(Root(slug[2:], forms, meaning, note, reference, []))
        else:
            entry = Entry(*fields)
            if entry.prompt.count("_____") != 1:
                raise ValueError(f"{entry.word}: expected one blank")
            roots[-1].entries.append(entry)
    roots.extend(read_catalog(CATALOG))
    extend_roots(roots)
    roots.extend(read_catalog(ATLAS))
    if len(roots) < 500 or len({root.slug for root in roots}) != len(roots):
        raise ValueError("Expected at least 500 distinct root pages")
    for root in roots:
        if len({entry.word.casefold() for entry in root.entries}) != len(root.entries):
            raise ValueError(f"{root.slug}: duplicate word spelling")
        if len({entry.meaning for entry in root.entries}) < 4:
            raise ValueError(f"{root.slug}: expected at least four distinct meanings")
    return roots


def read_catalog(source):
    roots = []
    group = ""
    group_title = ""
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = [part.strip() for part in line.split("|")]
        if line.startswith("@ "):
            group, group_title = fields
            group = group[2:]
            continue
        slug, forms, meaning, *pairs = fields
        note = pairs.pop(0) if "~" not in pairs[0] else ""
        entries = []
        variants = sorted(forms.lower().split(" / "), key=len, reverse=True)
        for pair in pairs:
            word, gloss, *prompts = pair.split("~")
            if len(prompts) > 1 or any(prompt.count("_____") != 1 for prompt in prompts):
                raise ValueError(f"{slug}/{word}: invalid context")
            variant = next((form for form in variants if form in word.lower()), "")
            entries.append(Entry(word, "", variant, "", gloss, "", prompts[0] if prompts else ""))
        roots.append(Root(slug, forms, meaning, note, "", entries, group, group_title))
    return roots


def extend_roots(roots):
    lookup = {root.slug: root for root in roots}
    seen = set()
    for line in EXPANSION.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        slug, *entries = [field.strip() for field in line.split("|")]
        if slug not in lookup or slug in seen:
            raise ValueError(f"Unknown or duplicate expansion: {slug}")
        seen.add(slug)
        root = lookup[slug]
        variants = sorted(root.forms.lower().split(" / "), key=len, reverse=True)
        for text in entries:
            word, meaning, phrase, *prompts = text.split("~")
            if len(prompts) > 1 or any(prompt.count("_____") != 1 for prompt in prompts):
                raise ValueError(f"{slug}/{word}: expected at most one context with a blank")
            variant = next((form for form in variants if form in word.lower()), "")
            root.entries.append(Entry(word, "", variant, "", meaning, phrase, prompts[0] if prompts else ""))
        if len(entries) < 2 or not any(entry.prompt for entry in root.entries[-len(entries):]):
            raise ValueError(f"{slug}: expected two new examples and a new context")
    if seen != lookup.keys():
        raise ValueError(f"Missing expansion: {', '.join(sorted(lookup.keys() - seen))}")


def group_roots(roots):
    groups = {}
    for root in roots:
        if root.group not in groups:
            groups[root.group] = (root.group_title, [])
        groups[root.group][1].append(root)
    return groups


def root_file(root):
    return f"root-{root.slug}.html"


def en(value):
    return f'<span lang="en">{escape(value)}</span>'


def root_study(root):
    cards = []
    for entry in root.entries:
        if not entry.development:
            clue = f"<p><strong>단어 속 형태</strong> {en(entry.structure)}</p>" if entry.structure else ""
            phrase = f"<p><strong>결합 표현</strong> {en(entry.phrase)}</p>" if entry.phrase else ""
            cards.append(
                f'<article class="root-word"><h3>{en(entry.word)}</h3>'
                f"<p>{escape(entry.meaning)}</p>{clue}{phrase}</article>"
            )
            continue
        cards.append(f"""<article class="root-word">
<h3>{en(entry.word)} <small>· {entry.role}</small></h3>
<p><strong>형태 단서</strong> {en(entry.structure)} · {escape(entry.development)}.</p>
<p><strong>뜻</strong> {escape(entry.meaning)}</p>
<p><strong>결합 표현</strong> {en(entry.phrase)}</p>
</article>""")
    reference = (
        f'<p><small>어원 참고 <a href="https://www.etymonline.com/word/{root.reference}">'
        f'{en(root.reference)} · Online Etymology Dictionary</a></small></p>'
        if root.reference else ""
    )
    overview = f'<p class="rule">{escape(root.note)}</p>' if root.note else ""
    return f"""{overview}
<h2>어근에서 현대의 뜻으로</h2>
{chr(10).join(cards)}
{reference}"""


def root_questions(root):
    rng = Random(root.slug)
    entries = root.entries[:]
    rng.shuffle(entries)
    slots = [i % 4 for i in range(len(entries))]
    rng.shuffle(slots)
    questions = []
    definitions = 0
    for answer, slot in zip(entries, slots):
        candidates = {item.meaning: item for item in entries if item.meaning != answer.meaning}
        options = rng.sample(list(candidates.values()), 3)
        options.insert(slot, answer)
        if answer.prompt:
            kind = "문장 빈칸"
            prompt = en(answer.prompt)
            if answer.role:
                prompt += f' <small>({escape(answer.meaning)})</small>'
        else:
            definitions += 1
            kind = "의미 구별"
            if definitions % 2:
                prompt = f'{en(answer.word)}의 뜻으로 가장 알맞은 것은?'
            else:
                prompt = f'‘{escape(answer.meaning)}’에 해당하는 단어는?'
        show_meanings = kind == "의미 구별" and definitions % 2
        display = [escape(item.meaning) if show_meanings else en(item.word) for item in options]
        contrasts = " · ".join(
            f'{en(item.word)} ({escape(item.meaning)})' for item in options if item != answer
        )
        development = answer.development or root.note
        clue = f'<p>{escape(development.rstrip("."))}.</p>' if development else ""
        phrase = f'<p><strong>결합 표현</strong> {en(answer.phrase)}</p>' if answer.phrase else ""
        explanation = (
            f'<p>{en(answer.word)} · {escape(answer.meaning)}</p>'
            f'{clue}{phrase}'
            f'<p><strong>보기 비교</strong> {contrasts}</p>'
        )
        questions.append(render_question(len(questions) + 1, slot, kind, prompt, display, explanation))

    first, second, third = rng.sample(list({item.meaning: item for item in entries}.values()), 3)
    pairs = [(first, second), (second, first), (first, third), (third, second)]
    rng.shuffle(pairs)
    slot = pairs.index((first, second))
    prompt = f'‘{escape(first.meaning)}’와 ‘{escape(second.meaning)}’에 해당하는 단어를 순서대로 고르세요.'
    display = [f'{en(left.word)} / {en(right.word)}' for left, right in pairs]
    explanation = (
        f'<p>{en(first.word)} · {escape(first.meaning)}<br>'
        f'{en(second.word)} · {escape(second.meaning)}<br>'
        f'{en(third.word)} · {escape(third.meaning)}</p>'
    )
    questions.append(render_question(len(questions) + 1, slot, "어휘 대비", prompt, display, explanation))
    return questions


def render_question(number, slot, kind, prompt, options, explanation):
    labels = [
        f'<label><input type="radio" name="q{number}" value="{index}">'
        f'<span>{chr(65 + index)}. {option}</span></label>'
        for index, option in enumerate(options)
    ]
    return f"""<fieldset class="bank-question root-question" data-answer="{slot}">
<legend>{number}. <small>{kind}</small> {prompt}</legend>
{chr(10).join(labels)}
<details class="feedback">
<summary>정답과 해설</summary>
<p><strong class="result"></strong> <strong>정답 {chr(65 + slot)}. {options[slot]}</strong></p>
{explanation}
</details>
</fieldset>"""


AFFIX_BODY = """<p>어근은 단어의 핵심 의미를 담습니다. 어간은 접사가 붙는 바탕입니다. 예를 들어 <span lang="en">re + assign + ment</span>로 분석할 수 있는 <span lang="en">reassignment</span>에서는 <span lang="en">assign</span>이 의미의 중심이고, 접미사 <span lang="en">-ment</span>가 붙는 직접적인 바탕은 <span lang="en">reassign</span>입니다.</p>
<h2>접두사 · 뜻의 방향 바꾸기</h2>
<dl>
<dt><strong lang="en">re-</strong></dt><dd>다시 또는 뒤로. <span lang="en">rewrite</span>는 다시 쓰다이고, <span lang="en">retract</span>는 뒤로 당기거나 발언을 거두다입니다.</dd>
<dt><strong lang="en">pre- / post-</strong></dt><dd>시간상 앞과 뒤. <span lang="en">prepay</span>는 미리 내다, <span lang="en">postwar</span>는 전쟁 이후의라는 뜻입니다.</dd>
<dt><strong lang="en">in- / im- / ex-</strong></dt><dd>안과 밖. <span lang="en">import</span>는 안으로 들이다, <span lang="en">export</span>는 밖으로 내보내다입니다. <span lang="en">impossible</span>의 <span lang="en">im-</span>은 부정을 나타냅니다.</dd>
<dt><strong lang="en">trans-</strong></dt><dd>건너가거나 다른 쪽으로. <span lang="en">transport</span>는 운송하다, <span lang="en">transmit</span>은 신호 등을 전달하다입니다.</dd>
<dt><strong lang="en">un- / mis-</strong></dt><dd><span lang="en">unfair</span>는 공정하지 않은, <span lang="en">unlock</span>은 잠금을 풀다입니다. <span lang="en">misread</span>는 잘못 읽다입니다.</dd>
</dl>
<h2>접미사 · 품사와 의미 바꾸기</h2>
<dl>
<dt><strong lang="en">-ment</strong></dt><dd><span lang="en">develop → development</span>는 발전 과정, <span lang="en">assign → assignment</span>는 배정 행위나 맡은 일, <span lang="en">pay → payment</span>는 지급 행위나 지급액입니다. 문장에서 과정과 결과를 구별하세요.</dd>
<dt><strong lang="en">-tion / -sion</strong></dt><dd><span lang="en">inspect → inspection</span>은 검사, <span lang="en">submit → submission</span>은 제출 또는 제출물입니다. 철자가 달라지는 짝은 형태를 통째로 익힙니다.</dd>
<dt><strong lang="en">-er / -or / -ee</strong></dt><dd><span lang="en">inspect → inspector</span>는 검사하는 사람입니다. <span lang="en">employer / employee</span>는 고용하는 쪽과 고용되는 쪽을 대조합니다.</dd>
<dt><strong lang="en">-able / -ible</strong></dt><dd><span lang="en">adjustable</span>은 조정할 수 있는, <span lang="en">visible</span>은 볼 수 있는이라는 뜻입니다.</dd>
<dt><strong lang="en">-ity / -ness</strong></dt><dd><span lang="en">visible → visibility</span>는 잘 보이는 정도, <span lang="en">effective → effectiveness</span>는 효과가 있는 정도입니다.</dd>
<dt><strong lang="en">-ive / -ly</strong></dt><dd><span lang="en">protect → protective</span>는 보호 기능을 갖는 형용사입니다. <span lang="en">effective → effectively</span>는 행동 방식을 나타내는 부사입니다. <span lang="en">daily</span>처럼 <span lang="en">-ly</span>로 끝나는 형용사도 있습니다.</dd>
</dl>
<h2>문장에서 확인하기</h2>
<p lang="en">The development of the new system took six months.</p>
<p><span lang="en">development</span>는 주어의 중심 명사입니다. 여기서는 새 시스템을 개발하는 과정을 뜻합니다.</p>
<p lang="en">The manager will develop a new system.</p>
<p><span lang="en">will</span> 뒤에는 동사 원형 <span lang="en">develop</span>을 씁니다. 두 문장이 같은 활동을 서술해도 빈칸의 자리에 따라 필요한 형태가 달라집니다.</p>
<p><small>참고 <a href="https://dictionary.cambridge.org/grammar/british-grammar/word-formation_2">Cambridge Dictionary · Word formation</a> · <a href="https://dictionary.cambridge.org/grammar/british-grammar/suffixes">Suffixes</a></small></p>"""
