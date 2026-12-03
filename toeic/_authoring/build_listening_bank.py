"""Build the listening questions and paginated Jekyll pages."""
import json
from pathlib import Path
from random import Random

AUTHORING = Path(__file__).resolve().parent
ROOT = AUTHORING.parents[1]
KEYS = "doc person event room dept day time later tool count".split()
LETTERS = "ABCD"


def rows(name):
    return (AUTHORING / f"lc_{name}.txt").read_text(encoding="utf-8").splitlines()


def records(name):
    return [row.split("|") for row in rows(name) if row and not row.startswith("#")]


def blocks(name):
    result = []
    for row in rows(name):
        if row.startswith("# "):
            result.append((row[2:], []))
        elif row:
            result[-1][1].append(row.split("|"))
    return result


def line(speaker, text):
    return dict(speaker=speaker, text=text)


def question(rng, prompt, correct, distractors, note):
    options = [correct, *distractors]
    assert len(options) == len(set(options)), options
    rng.shuffle(options)
    return dict(prompt=prompt, options=options, answer=LETTERS[options.index(correct)], note=note)


def choices_audio(q, voice):
    return [line(voice, f"{letter}. {text}") for letter, text in zip(LETTERS, q["options"])]


def original_photographs(rng):
    for round_index in range(4):
        for i, (file, region, evidence, true, false) in enumerate(records("photos")):
            if region == "-" and round_index == 3:
                continue
            wrong = [text for j, text in enumerate(false.split("~")) if j != round_index]
            q = question(rng, "", true.split("~")[round_index], wrong, evidence)
            image = dict(file=file, alt=f"사진 묘사 연습 장면 {i + 1}")
            if region != "-":
                image["region"] = region
            yield dict(questions=[q], lines=choices_audio(q, "Zira"), image=image)

def distinct_photographs(rng):
    # Keep the original recordings for the first appearance of each scene.
    original = list(original_photographs(rng))
    for index, group in enumerate(original[4:20], 9):
        yield {**group, "id": f"p1-{index:03}"}

    options_rng = Random(24109)
    for index, (file, region, correct, incorrect, note) in enumerate(records("photos_distinct"), 21):
        q = question(options_rng, "", correct, incorrect.split("~"), note)
        scene = dict(file=file, alt=f"사진 묘사 연습 장면 {index}", region=region)
        yield dict(id=f"p1-v2-{index:03}", questions=[q], lines=choices_audio(q, "Zira"), image=scene)


def extra_photographs(rng):
    for index, (file, region, statements, note) in enumerate(records("photos_extra"), 81):
        correct, *incorrect = statements.split("~")
        assert len(incorrect) == 3
        q = question(rng, "", correct, incorrect, note)
        scene = dict(file=file, alt=f"사진 묘사 연습 장면 {index}", region=region, sheet_rows=4)
        yield dict(id=f"p1-extra-{index:03}", questions=[q], lines=choices_audio(q, "Zira"), image=scene)


def responses(rng, contexts, filename="responses"):
    for i, pattern in enumerate(records(filename)):
        for j in range(8):
            context = contexts[(i + j) % len(contexts)]
            prompt, correct, first, second, note = [value.format_map(context) for value in pattern]
            q = question(rng, "", correct, [first, second], note)
            lead, reply = ("Zira", "David") if (i+j) % 2 == 0 else ("Mark", "Zira")
            yield dict(questions=[q], lines=[line(lead, prompt), *choices_audio(q, reply)])


def room_table(context, index):
    names = [f"Room {210 + index*4 + i}" for i in range(4)]
    context.update(zip(("fit", "early_room", "no_screen", "wrong_day"), names))
    table = [[names[0], context["day"], "3:15 p.m.", "Yes"],
             [names[1], context["day"], "9:00 a.m.", "Yes"],
             [names[2], context["day"], "2:30 p.m.", "No"],
             [names[3], "Saturday", "2:45 p.m.", "Yes"]]
    table = table[index % 4:] + table[:index % 4]
    return dict(caption="Room availability", head=["Room", "Day", "Start", "Screen"], rows=table)


def shuttle_table(context, index):
    names = [f"Service {10 + index * 4 + i}" for i in range(4)]
    context.update(zip(("fit", "early_room", "no_screen", "wrong_day"), names))
    rows = [[names[0], "West Annex", "2:45 p.m.", "Yes"],
            [names[1], "West Annex", "10:30 a.m.", "Yes"],
            [names[2], "West Annex", "3:15 p.m.", "No"],
            [names[3], "East Annex", "1:30 p.m.", "Yes"]]
    rows = rows[index % 4:] + rows[:index % 4]
    return dict(caption=f"Shuttle services for {context['day']}", head=["Service", "Destination", "Departure", "Large luggage"], rows=rows)


def longer(rng, filename, contexts):
    extra = filename.endswith("_extra")
    for i, (topic, block) in enumerate(blocks(filename)):
        for j in range(10 if extra or i < 5 else 9):
            context = dict(contexts[(i + j) % len(contexts)])
            has_table = any("{fit}" in value for cells in block for value in cells)
            graphic = None
            if has_table:
                graphic = shuttle_table(context, j) if extra else room_table(context, j)
            questions, transcript = [], []
            for row in block:
                if row[0].startswith("? "):
                    prompt, correct, a, b, c, note = (value.format_map(context) for value in row)
                    questions.append(question(rng, prompt[2:], correct, [a,b,c], note))
                else:
                    voice, speech = row
                    if filename.startswith("talks"):
                        voice = ("Zira", "David", "Mark")[(i+j) % 3]
                    transcript.append(line(voice, speech.format_map(context)))
            assert len(questions) == 3 and transcript
            result = dict(questions=questions, lines=transcript, topic=topic)
            if graphic:
                result["graphic"] = graphic
            yield result


def build():
    rng = Random(46820)
    supplemental_rng = Random(64879)
    contexts = [dict(zip(KEYS, row, strict=True)) for row in records("contexts")]
    parts = json.loads((AUTHORING / "listening_seed.json").read_text(encoding="utf-8-sig"))
    groups = [distinct_photographs(rng), responses(rng, contexts),
              longer(rng, "dialogs", contexts), longer(rng, "talks", contexts)]
    additions = [extra_photographs(supplemental_rng),
                 responses(supplemental_rng, contexts, "responses_extra"),
                 longer(supplemental_rng, "dialogs_extra", contexts),
                 longer(supplemental_rng, "talks_extra", contexts)]
    folder = ROOT / "toeic" / "listening"
    for i, ((key, part), added, extra) in enumerate(zip(parts.items(), groups, additions), 1):
        seeds = part["sets"]
        new_groups = list(added)
        if i != 1:
            rng.shuffle(new_groups)
        supplemental = list(extra)
        if i != 1:
            supplemental_rng.shuffle(supplemental)
        sets = seeds + new_groups + supplemental
        label = ("사진", "문제", "대화", "담화")[i-1]
        size = (10,20,10,10)[i-1]
        number = 0
        for sequence, group in enumerate(sets, 1):
            if sequence > len(seeds):
                group.setdefault("id", f"p{i}-{sequence:03}")
                group.update(title=f"{label} {sequence}", extension="mp3")
            for q in group["questions"]:
                number += 1
                q["number"] = number
        assert number == (160,640,600,600)[i-1], (key, number)
        assert len({tuple(turn["text"] for turn in group["lines"]) for group in sets}) == len(sets)
        if i == 1:
            scenes = {(g["image"]["file"], g["image"].get("region")) for g in sets}
            spoken_options = {option.casefold().strip() for g in sets for q in g["questions"]
                              for option in q["options"]}
            assert len(scenes) == number
            assert len(spoken_options) == number * 4
        part.update(sets=sets, count=number, batch_size=size, batches=[])
        for batch, start in enumerate(range(0,len(sets),size),1):
            page = key if batch == 1 else f"{key}-set-{batch:02}"
            url = f"/toeic/listening/{page}.html"
            first = sets[start]["questions"][0]["number"]
            last = sets[min(start+size,len(sets))-1]["questions"][-1]["number"]
            part["batches"].append(dict(number=batch, first=first, last=last, url=url))
            front = ["---", "layout: toeic-listening", f'title: "{part["title"]}"',
                     f"permalink: {url}", f"lc_part: {key}", f"lc_batch: {batch}",
                     f"lc_offset: {start}", "---", ""]
            (folder/f"{page}.md").write_text("\n".join(front), encoding="utf-8", newline="\n")
        print(f"{key}: {number} questions, {len(sets)} tracks, {len(part['batches'])} practice pages")
    (ROOT/"_data"/"listening.json").write_text(json.dumps(parts,ensure_ascii=False,indent=2)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
