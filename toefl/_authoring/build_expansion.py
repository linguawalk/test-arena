"""Build the extended TOEFL practice bank from original scenario notes."""

import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUOTAS = {
    "complete-words": 1000, "daily-life": 400, "academic-passage": 600,
    "choose-response": 400, "conversation": 480, "announcement": 360,
    "academic-talk": 640, "repeat": 280, "interview": 160,
    "build-sentence": 400, "email": 40, "discussion": 40,
}
RNG = random.Random(2026)


def cases(name):
    return [line.split("|") for line in (ROOT / "_authoring" / (name + "_cases.txt"))
            .read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]


def count(task):
    return len(task.get("questions", task.get("answers", [None])))


def choice(prompt, answer, wrong, note):
    options = [answer, *wrong]
    assert len(set(options)) == len(options), (prompt, options)
    RNG.shuffle(options)
    return dict(prompt=prompt, options=options, key=options.index(answer), note=note)


def lines(*texts):
    return [dict(text=sentence, speaker=index % 2) for index, sentence in enumerate(texts)]


ACADEMIC_FRAMES = (
    ("A class looks at how to explain an unexpected result.",
     "The class must decide which conclusions the evidence can support."),
    ("An instructor asks students to review a research summary before writing a report.",
     "For the report, the students must distinguish a proposed explanation from a directly measured result."),
    ("A research team presents its findings during a departmental seminar.",
     "Several audience members ask whether the findings would apply under conditions the team did not study."),
    ("A journal editor receives a short account of a study.",
     "The editor asks the author to clarify what should be tested before the findings are generalized."),
)


ACADEMIC_PROMPTS = (
    ("What result prompted the investigation?", "How do the researchers account for the result?",
     "How did the team compare the cases?", "What limitation does the account mention?"),
    ("Which finding belongs in the observations section of the report?", "Which statement should the report label as an explanation?",
     "What detail would help another researcher replicate the comparison?", "Which sentence should the report include to avoid overstating the findings?"),
    ("What finding are the seminar participants discussing?", "What proposed cause does the team give?",
     "What evidence-gathering step does the speaker describe?", "What should the audience keep in mind before applying the findings elsewhere?"),
    ("Which sentence captures the empirical result summarized for the editor?", "Which causal account is proposed in the summary?",
     "What aspect of the method could the editor ask the author to describe in more detail?", "Which gap most directly justifies a follow-up?"),
)


def academic(topic, observe, mechanism, compare, limit, offset, distractors):
    frame = ACADEMIC_FRAMES[offset]
    intro, close = frame
    finding, cause, method, caution = ACADEMIC_PROMPTS[offset]
    questions = [
        choice(finding, observe,
               [row[1] for row in distractors], "설명이나 연구 절차보다 먼저 제시된 관찰 결과를 찾습니다. " + observe),
        choice(cause, mechanism,
               [row[2] for row in distractors], "The team’s explanation 다음은 연구진이 제안한 원인입니다. " + mechanism),
        choice(method, compare,
               [row[3] for row in distractors], "비교의 조건이나 절차를 설명하는 문장이 근거입니다. " + compare),
        choice(caution, limit,
               [row[4] for row in distractors], "어떤 대상이나 조건까지 결과를 적용할 수 있는지 정할 때 마지막 문단의 한계를 확인합니다. " + limit),
    ]
    body = [intro + " The topic is " + topic.lower() + ".", "Here is what the researchers observed: " + observe,
            "The team’s explanation was as follows: " + mechanism,
            "Consider how the comparison was made. " + compare, "One qualification is important. " + limit + " " + close]
    return body, questions


def time_options(*times, answer):
    return list(dict.fromkeys(t for t in (*times, "9:05 a.m.", "2:05 p.m.", "4:55 p.m.", "5:55 p.m.") if t != answer))[:3]


def cloze(body, offset):
    source = " ".join(body)
    words = list(re.finditer(r"(?<![\w’-])[a-z]{5,}(?![\w’-])", source))
    pool = [m for m in words if m.start() > len(body[0])]
    start = offset % 3
    targets = pool[start::2][:10] if len(pool[start::2]) >= 10 else pool[start:start + 10]
    answers, notes, chunks = [], [], []
    cursor = 0
    for i, match in enumerate(targets):
        word = match.group()
        split = len(word) // 2
        chunks.extend((source[cursor:match.start() + split], f"[[{i}]]"))
        answers.append(word[split:])
        sentence_start = source.rfind(". ", 0, match.start()) + 2
        sentence_end = source.find(".", match.end())
        notes.append(f"완성된 단어는 {word}입니다. 문맥: {source[sentence_start:sentence_end + 1].strip()}")
        cursor = match.end()
    return dict(text="".join(chunks) + source[cursor:], answers=answers, notes=notes)


def campus(case):
    event, place, staff, day, start, alternate, item, reason, theme = case
    return dict(event=event, place=place, staff=staff, day=day, start=start,
                alt=alternate, item=item, reason=reason, theme=theme)


# Each row specifies a different speech act, a directly responsive reply, and distractors.
RESPONSES = (
    ("Where is the {event}?", "It’s in {place}.", "장소를 묻는 where 질문입니다."),
    ("When does the {event} begin?", "At {start} on {day}.", "시작 시각을 직접 답합니다."),
    ("Who can answer questions about the {event}?", "You can ask {staff}.", "담당자를 묻는 who 질문입니다."),
    ("What should I bring to the {event}?", "Bring your {item}.", "지참물을 확인하는 질문입니다."),
    ("Why was the {event} rescheduled?", "Because of {reason}.", "변경 사유를 because of 뒤에서 확인합니다."),
    ("Is there a later session for the {event}?", "Yes, there’s one at {alt}.", "가능 여부와 대체 시간을 함께 답합니다."),
    ("Could you hold a seat for me at the {event}?", "Of course. What name should I put on the list?", "요청에 응하고 필요한 후속 정보를 묻습니다."),
    ("I left my {item} at home.", "Ask {staff} whether there’s a spare you can borrow.", "문제 상황에는 해결책을 제시하는 응답이 어울립니다."),
    ("Would you rather attend the first or the later {event} session?", "The later one works better for me.", "두 선택지 중 선호하는 하나를 답합니다."),
    ("The {event} is on {day}, isn’t it?", "That’s right. It’s still on the same day.", "부가의문문은 사실 확인을 요청합니다."),
    ("Would you mind showing me how to get to {place}?", "Not at all. Follow me.", "Would you mind는 정중한 부탁입니다. Not at all에 이어 안내를 제공합니다."),
)

ORDER = (
    ("Where is the session?", "The|{event}|will be held|in {place}.", "미래 수동태 뒤에 장소를 씁니다."),
    ("Who should I ask?", "You|can|ask {staff}|about the {event}.", "조동사 can 뒤에 동사원형 ask를 씁니다."),
    ("What should I bring?", "Please|remember to bring|your {item}|to the {event}.", "remember to는 앞으로 해야 할 일을 가리킵니다."),
    ("Why did the time change?", "The start time|was changed|because of|{reason}.", "because of 뒤에는 명사구가 옵니다."),
    ("What time is the later session?", "The later session|for the {event}|starts|at {alt}.", "주어를 꾸미는 전치사구 뒤에 단수 동사 starts를 씁니다."),
    ("Can somebody check the schedule?", "Could|you tell me|when the {event}|starts?", "간접의문문은 when 뒤에 주어와 동사가 옵니다."),
    ("What must I do first?", "Before the {event}|begins,|you should|review your {item}.", "Before로 시작하는 시간 부사절 뒤에 주절이 옵니다."),
    ("Who informed you?", "{staff}|told me|that the {event}|would take place|on {day}.", "told me의 내용을 that절로 연결합니다."),
    ("Did you get there late?", "By the time I reached|{place},|the {event}|had already started.", "과거의 기준 시점보다 먼저 시작했으므로 had started를 씁니다."),
    ("Were you able to get directions?", "The person|who gave me directions|to {place}|was {staff}.", "who절은 주어 The person을 꾸밉니다."),
    ("What will you do if you miss it?", "If I miss|the {event}|on {day},|I will contact {staff}.", "조건절은 현재형, 그 결과를 나타내는 주절은 will을 씁니다."),
)

DAILY = (
    ("Schedule update", "The {event} on {day} has moved from {start} to {alt} because of {reason}. Meet in {place}, and bring your {item}. Contact {staff} with questions."),
    ("Message from the front desk", "If you are attending the {event}, pick up your {item} from {staff} before {start} on {day}. The session now meets in {place}. Late arrivals should return at {alt}."),
    ("Registration receipt", "Your registration for the {event} at {start} on {day} is confirmed. Bring your {item} to {place}. If you need to switch to {alt}, email {staff} by the day before the event."),
    ("Reminder to volunteers", "Meet {staff} at {place} at {start} on {day} to prepare for the {event}. Participants will arrive at {alt}, so check each {item} before then."),
    ("Room notice", "Because of {reason}, {place} is closed until {start} on {day}. The {event} will take place here at {alt}. Ask {staff} if you need a copy of the {item}."),
)

CONVERSATIONS = (
    ("Hi, is the {event} still at {start}?", "It was moved to {alt} because of {reason}.",
     "Thanks. Where should I go?", "Come to {place}. Please bring your {item}.",
     "to confirm the time of the event", "go to {place} and bring the {item}"),
    ("I haven’t received my {item} for the {event}.", "You can pick one up from {staff} at {place}.",
     "Can I do that before {start} on {day}?", "Yes. That’s when the first session begins.",
     "to find out how to get the {item}", "pick up a copy from {staff}"),
    ("The {event} is scheduled during my class.", "We also have a session at {alt} on {day}.",
     "That works for me. Can I reserve a spot?", "Yes, ask {staff} to put your name on the list.",
     "to find a session that fits a class schedule", "ask {staff} to reserve a spot"),
    ("I’m helping at the {event}. Which room are we using?", "We’ll be in {place} because of {reason}.",
     "What should I set out when I get there?", "Put a copy of the {item} on every chair.",
     "to confirm where to help with the event", "place copies of the {item} on chairs"),
    ("I found a {item} after the {event}. Is it yours?", "It might be. Does it have my name on it?",
     "No, but I can leave it with {staff}.", "That would help. I’ll check with them after class.",
     "to return an item found after an event", "leave the item with {staff}"),
    ("I signed up for the {event}, but I can’t go.", "Please let {staff} know so someone on the waiting list can attend.",
     "Should I also return the {item}?", "Yes. You can drop it off in {place} on {day}.",
     "to find out what to do after cancelling", "notify {staff} and return the {item}"),
)

ANNOUNCEMENTS = (
    ("Attention, participants in the {event}. Because of {reason}, the start time on {day} has moved from {start} to {alt}. Please report to {place} and have your {item} ready.",
     "to announce a new start time", "come to {place} with the {item}", "{alt}"),
    ("If you’re volunteering at the {event}, please check in with {staff} in {place} at {start} on {day}. Participants won’t arrive until {alt}. Use the time in between to prepare their materials.",
     "to give volunteers arrival instructions", "check in with {staff} before participants arrive", "{start}"),
    ("A quick reminder about the {event}: the {item} is available from {staff} in {place} until {start} on {day}. The session itself starts at {alt}, so collect your copy before the pickup window closes.",
     "to explain how to pick up materials", "collect the {item} from {staff}", "{alt}"),
    ("The doors in {place} will open at {start} on {day} for people on the waiting list for the {event}. Regular participants should arrive at {alt}. If you are on the waiting list, speak with {staff} before taking a seat.",
     "to explain the waiting-list procedure", "speak with {staff} before taking a seat", "{alt}"),
)


def campus_tasks(row, next_row):
    data, other = campus(row), campus(next_row)
    event, place, staff, day, start, alt, item, reason, theme = data.values()
    fmt = lambda value: value.format(**data)
    for prompt, reply, note in RESPONSES:
        distractors = [f"It was printed by {other['staff']}.", f"I put it next to the {other['item']}.",
                       f"The {other['event']} has already ended."]
        yield "choose-response", dict(text="질문을 듣고 가장 자연스러운 응답을 고르세요.",
                                      lines=lines(fmt(prompt)),
                                      questions=[choice("Choose the best response.", fmt(reply), distractors, note)])
    for prompt, order, note in ORDER:
        ordered = fmt(order).split("|")
        tokens = ordered.copy()
        while tokens == ordered:
            RNG.shuffle(tokens)
        yield "build-sentence", dict(text=prompt, tokens=tokens, answer=" ".join(ordered), note=note)
    for title, notice in DAILY:
        text = fmt(notice)
        time = alt if title in {"Schedule update", "Room notice"} else start
        time_prompt = {
            "Schedule update": "What is the new start time?", "Message from the front desk": "Before what time should attendees pick up their material?",
            "Registration receipt": "What is the registered start time?", "Reminder to volunteers": "What time should volunteers arrive?",
            "Room notice": "What time will the event begin?",
        }[title]
        yield "daily-life", dict(text=title + "\n\n" + text, questions=[
            choice(time_prompt, time, time_options(start, alt, other["start"], other["alt"], answer=time), "시각에 붙은 조건을 구분합니다. " + text),
            choice("Which location does the message mention?", place, ["The main bus terminal", "A bookstore downtown", "A room in city hall"],
                   f"{place}가 문서에 명시됩니다. 나머지는 본문에서 확인할 수 없습니다."),
        ])
    for *dialogue, purpose, action in CONVERSATIONS:
        yield "conversation", dict(text="대화를 듣고 두 질문에 답하세요.", lines=lines(*map(fmt, dialogue)), questions=[
            choice("Why does the first speaker start the conversation?", fmt(purpose).capitalize(),
                   ["To report a broken computer", "To ask for a grade change", "To get permission to park"], "첫 발화에서 화자가 해결하려는 일을 파악합니다. " + fmt(dialogue[0])),
            choice("What action is suggested or agreed on?", fmt(action).capitalize(),
                   ["Complete an online survey", "Wait at the campus entrance", "Speak with a landlord"], "마지막 두 발화에서 다음으로 할 일을 확인합니다. " + fmt(dialogue[-2]) + " " + fmt(dialogue[-1])),
        ])
    for index, (talk, purpose, action, time) in enumerate(ANNOUNCEMENTS):
        time_prompt = ("What is the revised start time?", "When should the volunteers check in?",
                       "When does the session start?", "When should regular participants arrive?")[index]
        yield "announcement", dict(text="안내 방송을 듣고 세 질문에 답하세요.", lines=lines(fmt(talk)), questions=[
            choice("What is the main purpose of the announcement?", fmt(purpose).capitalize(),
                   ["To promote a new course", "To thank recent donors", "To explain a refund policy"], "방송에서 요구하는 행동이 무엇인지 듣습니다. " + fmt(talk)),
            choice("What are the relevant listeners advised to do?", fmt(action).capitalize(),
                   ["Submit a photo online", "Buy a ticket off campus", "Report an equipment problem"], "화자가 지정한 사람과 그 사람에게 필요한 행동을 연결합니다. " + fmt(talk)),
            choice(time_prompt, fmt(time), time_options(start, alt, other["start"], other["alt"], answer=fmt(time)), "두 시각이 나올 때 각 시각에 해당하는 대상 또는 행동을 구분합니다."),
        ])
    for sentence in (
        "The {event} will take place in {place}.", "You can collect the {item} from {staff}.",
        "The first {event} session begins at {start} on {day}.", "Please tell {staff} if you need to attend the later session.",
        "Because of {reason}, the {event} will start later than planned.",
        "If you arrive before {alt}, wait outside {place}.",
        "Once you finish reviewing the {item}, leave it on the desk in {place}.",
    ):
        yield "repeat", dict(text="문장을 듣고 같은 단어와 어순으로 따라 말하세요.", model=fmt(sentence),
                             lines=lines(fmt(sentence)), check=["시간·장소·담당자 등 핵심 정보를 빠뜨리지 않았나요?", "관사와 전치사까지 원문과 같은 순서로 말했나요?"])
    for prompt, model, check in (
        ("Would you attend a short workshop on {theme}? Explain your answer.",
         "Yes, I would attend the {event} because a short session would give me a clear starting point. For example, I could ask {staff} what beginners most often overlook and write down one step to try afterward.", "선택을 밝히고 구체적인 이유나 예를 들었나요?"),
        ("How would you help a new student prepare for the {event}?",
         "First, I would show the student where {place} is. Then I would help them find the {item} and suggest one question to ask {staff}. That way, they could participate as soon as the session starts.", "준비 방법을 순서대로 말하고 그 효과를 설명했나요?"),
        ("Would you prefer to learn about {theme} alone or in a small group? Why?",
         "I would start in a small group. At the {event}, for example, another student might ask a question I had not considered. Afterward, I could review the {item} on my own and check whether I understood the main points.", "두 방식 중 하나를 선택하고 상황에 맞는 예를 들었나요?"),
        ("What should the campus do to make the {event} more accessible?",
         "I would offer two start times and publish them together. A student who has class at {start} could come at {alt}. I would also make the {item} available ahead of time so that both groups get the same information.", "구체적 개선책과 수혜자를 연결했나요?"),
    ):
        yield "interview", dict(text="인터뷰 질문을 듣고 답하세요.", lines=lines(fmt(prompt)), model=fmt(model), check=[check, "첫 문장에서 질문에 직접 답했나요?"])


EMAILS = (
    ("You registered for the {event} at {start}, but it conflicts with a class. Write to {staff}. Explain the conflict, request the {alt} session, and ask about the materials.",
     "Dear {staff},\nI registered for the {event} at {start}, but I have a class at that time. Would it be possible to switch my registration to {alt}? Please let me know if I need to bring the {item} or if a copy will be provided.\nThank you,\nAlex"),
    ("You volunteered for the {event}, but you may arrive late. Write to {staff}. State when you can arrive, offer a task you can do beforehand, and ask where to check in.",
     "Dear {staff},\nI’m volunteering at the {event} on {day}, but I may arrive at {alt}. I can prepare copies of the {item} in advance if that would help. Could you tell me whether I should check in at {place}?\nBest,\nAlex"),
    ("You attended the {event} and would like to share its materials with a classmate. Write to {staff}. Identify the material, explain why it would help, and ask permission to share it.",
     "Dear {staff},\nThank you for leading the {event}. A classmate who could not attend is studying {theme}, and I think the {item} would help them prepare. May I send them a copy, or is there a public version you would prefer me to use?\nSincerely,\nAlex"),
    ("You left a personal item at the {event}. Write to {staff}. Explain where you last saw it, describe it, and ask when you could collect it.",
     "Dear {staff},\nI believe I left a blue folder beside the door in {place} after the {event}. My name is on the front, and it contains a copy of the {item}. If you find it, could you let me know when I can pick it up?\nThank you,\nAlex"),
)


def build():
    base = json.loads((ROOT / "bank.json").read_text(encoding="utf-8-sig"))
    originals = {slug: topic["sets"] for section in base.values() for slug, topic in section["types"].items()}
    collected = {slug: [] for slug in QUOTAS}
    academic_rows = cases("academic")
    campus_rows = cases("campus")
    assert len(academic_rows) == len(campus_rows) == 40

    def add(slug, task):
        collected[slug].append(task)

    for index, row in enumerate(campus_rows):
        for slug, task in campus_tasks(row, campus_rows[(index + 1) % len(campus_rows)]):
            add(slug, task)
        prompt, model = EMAILS[index % len(EMAILS)]
        add("email", dict(text=prompt.format(**campus(row)), model=model.format(**campus(row)),
                          check=["요청 목적을 첫 문단에서 밝혔나요?", "상황과 요청 사항을 빠짐없이 썼나요?", "수신자에게 적절한 어조인가요?"]))

    for index, row in enumerate(academic_rows):
        for offset in range(len(ACADEMIC_FRAMES)):
            others = [academic_rows[(index + offset + shift) % len(academic_rows)] for shift in (3, 13, 21)]
            body, questions = academic(*row, offset, others)
            add("complete-words", cloze(body, offset))
            add("academic-passage", dict(text="\n\n".join(body), questions=questions))
            add("academic-talk", dict(text="강의의 관찰 결과, 연구 방법, 한계를 구분해 들으세요.",
                                      lines=[dict(text=sentence, speaker=0) for sentence in body], questions=questions))
        topic, observe, mechanism, compare, limit = row
        add("discussion", dict(
            text=f"Professor: We read about {topic.lower()} in class. The team reported: {observe} With a limited budget, should the team verify its explanation first or expand the study to more settings? Add your own contribution.\n\nMaya: A larger study would show whether the finding is typical. Leo: A narrower follow-up could test the explanation more directly.",
            model=f"I would prioritize a follow-up that tests the explanation. The researchers proposed the following: {mechanism} Their comparison offers a starting point. {compare} However, the existing study had a limitation: {limit} I would design the follow-up to address that limitation, then decide how broadly to expand the study.",
            check=["다른 학생의 주장에 자신의 판단이나 조건을 더했나요?", "자료에 나온 구체적 근거로 주장을 뒷받침했나요?"]))

    for slug, quota in QUOTAS.items():
        available = collected[slug]
        RNG.shuffle(available)
        remaining = quota - sum(map(count, originals[slug]))
        selected = []
        for task in available:
            if not remaining:
                break
            if task.get("questions"):
                task = {**task, "questions": task["questions"][:remaining]}
            if len(task.get("answers", [])) > remaining:
                answers = task["answers"]
                restored = lambda m: answers[int(m[1])] if int(m[1]) >= remaining else m[0]
                task = {**task, "text": re.sub(r"\[\[(\d+)\]\]", restored, task["text"]),
                        "answers": answers[:remaining], "notes": task["notes"][:remaining]}
            remaining -= count(task)
            selected.append({"id": f"plus-{slug}-{len(selected) + 1}", **task})
        assert remaining == 0, (slug, remaining)
        assert len({json.dumps(task.get("lines") or task.get("answer") or task["text"]) for task in selected}) == len(selected), slug
        path = ROOT / "practice" / f"{slug}.json"
        path.parent.mkdir(exist_ok=True)
        rows = (json.dumps(task, ensure_ascii=False, separators=(",", ":")) for task in selected)
        path.write_text("[\n" + ",\n".join(rows) + "\n]\n", encoding="utf-8")
        print(f"{slug}: {quota} items ({len(selected)} new sets)")


if __name__ == "__main__":
    build()
