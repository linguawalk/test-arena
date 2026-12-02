"""Build the contextual grammar exercises. Run with Python 3."""

from collections import defaultdict
from html import escape
from pathlib import Path
from random import Random


AUTHORING = Path(__file__).resolve().parent
TOEIC = AUTHORING.parent
BLANK = "_____"
SCENARIO_NAMES = ("시설 관리", "구매", "교육", "재무", "물류", "마케팅", "인사", "고객 서비스")


def records(filename):
    for line in (AUTHORING / filename).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            yield [cell.strip() for cell in line.split("|")]


def load_scenarios():
    scenarios = []
    for department, role, roles, owner, room, documents in records("scenarios.txt"):
        entries = []
        for pair in documents.split(";"):
            singular, plural = (word.strip() for word in pair.split("/"))
            entries.append(dict(dept=department, role=role, roles=roles, owner=owner,
                                room=room, doc=singular, docs=plural))
        assert len(entries) == 8
        scenarios.append(entries)
    assert len(scenarios) == len(SCENARIO_NAMES)
    return scenarios


def load_patterns():
    chapters = defaultdict(list)
    for chapter, title, stem, key, *notes in records("patterns.txt"):
        assert len(notes) == 4, (chapter, title)
        distractors = [tuple(note.split("~", 1)) for note in notes[:3]]
        chapters[chapter].append((title, stem, key, distractors, notes[3]))
    assert list(chapters) == [f"{number:02d}" for number in range(1, 17)]
    assert all(len(patterns) == 4 for patterns in chapters.values())
    return chapters


def question(stem, key, distractors, explanation, context, number, order):
    text = stem.format_map(context)
    assert text.count(BLANK) == 1
    assert len({option.format_map(context).lower() for option in (key, *(x[0] for x in distractors))}) == 4
    completed = text.replace(BLANK, key.format_map(context))
    template_options = [(key, None), *distractors]
    options = []
    rejections = []
    for letter, choice in zip("ABCD", order):
        option, reason = template_options[choice]
        formatted = escape(option.format_map(context))
        options.append(f"<li>{formatted}</li>")
        if reason is None:
            correct = f"{letter}. {formatted}"
        else:
            rejections.append(f"<li><strong>{letter}. {formatted}</strong> {escape(reason.format_map(context))}</li>")
    markup = [
        '<section class="bank-question">',
        f'<h4 id="q-{number}">{number}. <span lang="en">{escape(text).replace(BLANK, f"<code>{BLANK}</code>")}</span></h4>',
        '<ol lang="en">',
        *options,
        '</ol>',
        '<details><summary>정답과 해설</summary>',
        f'<p><strong>정답 {correct}</strong></p>',
        f'<p lang="en">{escape(completed)}</p>',
        f'<p><strong>판단 과정</strong> {escape(explanation.format_map(context))}</p>',
        '<ul>',
        *rejections,
        '</ul></details></section>',
        '',
    ]
    return text, markup


def build():
    scenarios = load_scenarios()
    patterns_by_chapter = load_patterns()
    used_stems = set()
    for chapter, patterns in patterns_by_chapter.items():
        for pattern_number, (title, stem, key, options, explanation) in enumerate(patterns, 1):
            stem_id = f"{chapter}-{pattern_number}"
            random = Random(int(chapter) * 10 + pattern_number)
            keys = [0, 1, 2, 3] * 16
            random.shuffle(keys)
            lines = [
                "---",
                "layout: toeic-grammar",
                f'title: "{chapter} 유형 연습 · {title}"',
                f"permalink: /toeic/drill-{stem_id}.html",
                "---", "",
                f"# {title}", "",
                f"[{chapter} 단원 개념과 기본 문제](/toeic/chapter-{chapter}.html)", "",
                "업무 상황별로 8문항씩 있습니다. 한 상황을 선택해 풀고, 답을 펼치기 전에 정답을 결정한 단서를 말해 보세요.", "",
                " · ".join(f"[{name}](#set-{i})" for i, name in enumerate(SCENARIO_NAMES, 1)), "",
            ]
            for i, (name, entries) in enumerate(zip(SCENARIO_NAMES, scenarios), 1):
                lines += [f'<a id="set-{i}"></a>', "", f"## {name}", ""]
                for j, context in enumerate(entries, 1):
                    number = (i - 1) * 8 + j
                    distractor_order = [1, 2, 3]
                    random.shuffle(distractor_order)
                    distractor_order.insert(keys[number - 1], 0)
                    text, markup = question(stem, key, options, explanation, context, number, distractor_order)
                    assert text not in used_stems, text
                    used_stems.add(text)
                    lines += markup
            (TOEIC / f"drill-{stem_id}.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    assert len(used_stems) == 4096
    print(f"{len(patterns_by_chapter)} chapters, 64 exercise types, {len(used_stems)} distinct contextual questions")


if __name__ == "__main__":
    build()
