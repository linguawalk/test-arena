"""Build 40 IELTS Academic practice rounds from original project briefs."""

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAM_COUNT = 40

TYPES = {
    "listening": ("mc", "matching", "map", "forms", "sentence", "short"),
    "reading": ("mc", "tf", "yn", "information", "headings", "features", "endings", "sentence", "summary", "diagram", "short"),
    "writing": ("task-1", "task-2"),
    "speaking": ("part-1", "part-2", "part-3"),
}

LOCATIONS = (
    "Alder Hall", "Briar Centre", "Cedar House", "Dale Pavilion", "Elm Yard",
    "Fenton Rooms", "Grove Hall", "Hawthorn Centre", "Ivy House", "Juniper Pavilion",
)
NAMES = ("Maya", "Hannah", "Oliver", "Peter", "Amira", "Nina", "Daniel", "Asha", "Leo", "Robin")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")


def task(title, kind, questions, instruction=None):
    return dict(title=title, type=kind, questions=questions, instruction=instruction)


def select(rng, prompt, answer, distractors, note):
    options = [answer, *distractors]
    assert len(options) == len(set(options)), prompt
    rng.shuffle(options)
    return dict(prompt=prompt, options=options, answer=answer, note=note)


def fill(prompt, answer, note, *alternatives):
    return dict(prompt=prompt, answer=answer, alternatives=alternatives, note=note)


def judge(prompt, answer, note, views=False):
    return dict(prompt=prompt, answer=answer, note=note,
                options=["Yes", "No", "Not Given"] if views else ["True", "False", "Not Given"])


def match(prompt, answer, note):
    return dict(prompt=prompt, answer=answer, note=note)


def lesson(title, **kwargs):
    return dict(title=title, **kwargs)


def record(*turns):
    return [dict(speaker=index % 2, text=turn) for index, turn in enumerate(turns)]


def listening(round_no, project, rng, evidence):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    observed, caution = evidence[topic]
    k = round_no - 1
    name = NAMES[k % 10]
    venue = LOCATIONS[(k * 3 + k // 10) % 10]
    day = WEEKDAYS[k % 5]
    other_day = WEEKDAYS[(k + 2) % 5]
    fee = str(8 + 2 * (k % 11))
    length = str(35 + 5 * (k % 7))
    capacity = str(9 + k % 8)
    registration = ("email", "website", "reception", "telephone")[k % 4]
    register_phrase = {"email": "send us an email", "website": "use our website",
                       "reception": "come to reception", "telephone": "book by telephone"}[registration]
    item = ("notebook", "pencil", "water bottle", "identity card", "headphones")[k % 5]
    entrance = ("courtyard", "garden", "arcade", "car park", "station")[k % 5]
    reason = ("to give beginners individual feedback", "to leave room for the equipment",
              "to make it easier for everyone to ask questions", "to keep the demonstration area clear")[k % 4]
    fee_rule = (
        ("When the participant arrives", "There’s no deposit, but pay the full fee when you arrive."),
        ("When the participant registers", "We’ll ask you to pay when you register. There’s nothing to pay at the venue."),
        ("After the session finishes", "You don’t need to pay when you book or arrive. We collect the fees at the end."),
    )
    fee_answer, fee_line = fee_rule[k % len(fee_rule)]
    p1 = lesson("Part 1 · Booking an introductory session", audio=record(
        f"Good morning, this is {name} at the information desk. How can I help?",
        f"I’m looking at your introductory session on {topic.lower()}. The flyer says {other_day}, but the online calendar says {day}. Which is right?",
        f"Please follow the calendar: it’s on {day}. We’ve also changed the venue. It’ll be at {venue}.",
        "Thanks. Is there still a charge, and how much time should I allow for the session itself?",
        f"It costs {fee} pounds. The information sheet says an hour, but that includes a break afterwards. The session takes {length} minutes. Please bring a {item}. We’ll provide the worksheet and anything needed for the demonstration.",
        "How do I get into the building? And I’m completely new to the subject. Would I get much chance to speak to the person running it?",
        f"Use the entrance from the {entrance}; the door facing the main road will be locked. And yes, we cap the session at {capacity} participants {reason}. During the session we’ll explain the approach and show how it works. To register, {register_phrase}. {fee_line}",
        f"That sounds good. I wondered if I should bring my own equipment, but I’ll just bring the {item} you mentioned. Thanks for clearing up the day.",
    ), groups=[
        task("Booking form", "forms", [
            fill("Name of the staff member: ___", name, f"안내 담당자가 처음에 이름을 {name}(이)라고 소개합니다."),
            fill("Confirmed day: ___", day, f"전단지의 {other_day}와 달리 온라인 일정에 표시된 {day}가 확정입니다."),
            fill("Venue: ___", venue, f"장소 변경을 알린 뒤 새 장소 {venue}를 말합니다."),
            fill("Session fee: £___", fee, f"It costs 뒤에서 금액 {fee}를 확인합니다."),
            fill("Length of the session itself: ___ minutes", length, f"휴식 시간을 제외한 실제 진행 시간은 {length}분입니다."),
            fill("Participants need to bring a ___", item, f"지참물은 {item}입니다. 워크시트와 시연 장비는 제공됩니다."),
        ], "Write NO MORE THAN TWO WORDS AND/OR A NUMBER for each answer."),
        task("Booking details", "mc", [
            select(rng, "Which entrance should the caller use?", f"The entrance from the {entrance}", ["The entrance on the main road", "The entrance next to the staff office"], "정문 방향의 문이 잠긴다는 말과 실제 이용할 출입구를 구분합니다."),
            select(rng, "Why is the number of participants limited?", reason.capitalize(), ["To finish before another booking", "To keep enough places for members"], f"정원을 언급한 직후 그 이유를 설명합니다. {reason.capitalize()}."),
            select(rng, "How should the caller register?", f"Use the {registration}" if registration != "email" else "Send an email", [value for key, value in [("email", "Send an email"), ("website", "Use the website"), ("reception", "Use the reception desk"), ("telephone", "Use the telephone")] if key != registration][:2], "To register 다음에 나오는 방식을 고릅니다."),
            select(rng, f"When is the fee for the {topic.lower()} session due?", fee_answer,
                   [label for label, _ in fee_rule if label != fee_answer], "예약과 실제 결제 시점을 구분하세요. " + fee_line),
        ]),
    ])

    points = ["Information desk", "Sample display", "Coat storage", "Quiet room", "Feedback station"]
    rng.shuffle(points)
    # A/B/C face the north path, and D/E face the south path.
    positions = ["at the west end of the north path", "in the middle of the north path",
                 "at the east end of the north path", "on the west side of the entrance",
                 "on the east side of the entrance"]
    service = {
        "Information desk": "get a large-print programme",
        "Sample display": f"see how {method} works",
        "Coat storage": "leave a wet umbrella",
        "Quiet room": "take a break away from the crowds",
        "Feedback station": "give a suggestion about the event",
    }
    visitors = list(service)
    rng.shuffle(visitors)
    directions = " ".join(f"The {point.lower()} is {positions[points.index(point)]}." for point in visitors)
    map_group = task("Site plan", "map", [
        match(position, chr(65 + points.index(position)),
              f"방송은 {position}의 위치를 {positions[points.index(position)]}(으)로 설명합니다.") for position in visitors
    ], "Choose the correct letter, A–E.")
    map_group.update(choices=list("ABCDE"), visual={"kind": "map", "labels": list("ABCDE")})
    facility_group = task("Which facility?", "matching", [
        match(f"A visitor wants to {service[point]}.", point, f"이 서비스가 가능한 곳은 {point}입니다.") for point in points
    ], "Match each visitor’s need to the correct facility.")
    facility_group["choices"] = list(service)
    p2 = lesson("Part 2 · Visitor briefing", audio=[dict(speaker=0, text=f"Welcome to the open day on {topic.lower()} at {site}. Hold your map with north at the top. We’ll use the two paths marked on it. {directions} "
                 + " ".join(f"At the {point.lower()}, you can {service[point]}." for point in points)
                 + " You may move between the paths throughout the event. Please leave the central walkway free so other visitors can pass.")],
                groups=[map_group, facility_group])

    comparison = ("on ordinary days", "during the busiest hour", "when no visitor is expected", "at the end of each week")[k % 4]
    recorder_role = ("first volunteer", "second volunteer", "site manager")[k % 3]
    reporting = ("spreadsheet", "paper log", "online diary")[k % 3]
    backup = ("camera", "stopwatch", "clipboard")[k % 3]
    roles = {
        "first volunteer": "Record the start and finish times.",
        "second volunteer": "Check whether each entry is complete.",
        "site manager": "Decide whether an unusual day should be excluded.",
    }
    responsibilities = task("Responsibilities", "matching", [
        match(action, role, f"{action} 이 역할은 {role}에게 맡깁니다.") for role, action in roles.items()
    ], "Choose the person responsible for each task.")
    responsibilities["choices"] = list(roles)
    p3 = lesson("Part 3 · Planning a field study", audio=record(
        f"We need to narrow our project on {topic.lower()}. Should we compare three sites or follow one site over time?",
        f"Let’s follow one site, {site}. That lets us keep the procedure consistent. I checked the field notes yesterday. {observed}.",
        f"I thought we could run a questionnaire, but people can’t always remember what they did. Why don’t we track {metric} directly?",
        f"Agreed. We’ll make the comparison {comparison}. Before we begin, the first volunteer notes the start and finish times. The second volunteer checks that no fields are missing. Only the site manager decides whether to exclude an unusual day.",
        f"How will we make sure we still have the record if a device fails?",
        f"Use the {reporting} as the master record. Ask the {recorder_role} to be responsible for the backup {backup}. When we discuss the results, remember the limitation: {limit.lower()}.",
        "Should we report straight away?",
        "Let’s examine the first week’s records on Friday afternoon. After that we can adjust the instructions before the main study."
    ), groups=[
        task("Planning decisions", "mc", [
            select(rng, f"What example from the field notes is mentioned in the discussion on {topic.lower()}?", observed + ".",
                   [mechanism + ".", caution + "."], "둘째 발화에서 한 곳을 조사하자는 이유를 설명한 뒤 실제 기록의 예를 듭니다. " + observed + "."),
            select(rng, "Why is a questionnaire rejected?", "Participants might not remember their actions.", ["It would take too long to print.", "It would require recruiting new participants."], "설문보다 행동을 직접 확인하는 이유가 나옵니다."),
            select(rng, "What will the team record directly?", metric.capitalize(), ["The number of volunteers on duty", "The time needed to interview each participant"], f"track 바로 뒤에 측정 항목인 {metric}이 나옵니다."),
        ]),
        responsibilities,
        task("Complete the sentences", "sentence", [
            fill("The master record will be kept in the ___.", reporting, f"공식 기록 방식은 {reporting}입니다."),
            fill("The backup item is a ___.", backup, f"backup 뒤에 장비 {backup}가 나옵니다."),
            fill("The first review is on ___ afternoon.", "Friday", "마지막 발화에서 금요일 오후에 예비 기록을 살핀다고 합니다."),
        ], "Write NO MORE THAN TWO WORDS for each answer."),
        task("Review decision", "mc", [
            select(rng, "Why will they examine the first week’s records?", "To improve the instructions before the main study", ["To select a new site", "To publish the final findings"], "예비 기록을 확인하고 본조사 전에 안내를 개선합니다."),
        ]),
    ])

    first = 21 + (k * 7) % 29
    second = first + (k % 9) + 8
    weeks = str(3 + k % 8)
    tool = ("counter", "monitor", "checklist", "register", "data sheet")[k % 5]
    segment = ("morning", "afternoon", "evening")[k % 3]
    omitted = ("school holidays", "public holidays", "festival days", "training days")[k % 4]
    unit = ("interviews", "observations", "measurements", "visits")[k % 4]
    audience = ("funders", "residents", "site managers", "teachers")[k % 4]
    p4 = lesson("Part 4 · Evaluating change", audio=[dict(speaker=0, text=
        f"Today we’ll examine how a trial can be designed to assess {topic.lower()}. Here’s the problem that motivated the project: {problem}. The trial tested {method}. The proposed mechanism was straightforward: {mechanism}. "
        f"Researchers made their first {unit} at {site}, before announcing any change. Their baseline value was {first}; the value after the change was {second}. These numbers were collected over {weeks} weeks with a {tool}. "
        f"They collected data in the {segment}, because the same observers were available then. The schedule deliberately excluded {omitted}. That made the comparison more consistent, but it means we cannot use the result to describe every day of the year. "
        f"There was another issue: {limit}. {caution}. In the next phase the team intends to include a comparison site, so that it can check what changes when the intervention is absent. It will also publish the procedure in a public report. The report is aimed primarily at {audience}. A second group can then try the procedure in a different setting. "
        "The important point is that a difference in two measurements is a starting point for investigation. Before treating it as evidence of cause, consider who was observed, how each measurement was made, and which days were left out."
    )], groups=[
        task("Lecture notes", "forms", [
            fill("The first data came from ___ made before the change.", unit, f"첫 단계의 자료는 {unit}에서 나왔습니다."),
            fill("Baseline value: ___", str(first), f"before 또는 baseline에 해당하는 값은 {first}입니다."),
            fill("Value after the change: ___", str(second), f"변경 이후의 값은 {second}입니다."),
            fill("Measurement period: ___ weeks", weeks, f"숫자 뒤의 weeks를 듣고 측정 기간 {weeks}주를 찾습니다."),
            fill("Recording tool: ___", tool, f"with a 뒤에 사용한 도구 {tool}이 나옵니다."),
            fill("Time of day: ___", segment, f"연구진이 같은 관찰자를 확보할 수 있었던 시간대는 {segment}입니다."),
            fill("Days excluded: ___", omitted, f"계획에서 제외한 날은 {omitted}입니다."),
        ], "Write NO MORE THAN TWO WORDS AND/OR A NUMBER for each answer."),
        task("After the first trial", "short", [
            fill("What kind of site will be added?", "comparison site", "다음 단계에는 개입이 없는 비교 장소를 추가합니다.", "a comparison site"),
            fill("Where will the team publish the procedure?", "public report", "절차를 public report에 공개하겠다고 합니다.", "a public report"),
            fill("Who is the report mainly for?", audience, f"aimed primarily at 뒤에 나오는 대상은 {audience}입니다."),
        ], "Write NO MORE THAN THREE WORDS for each answer."),
    ])
    return [p1, p2, p3, p4]


def passage(title, paragraphs, groups):
    return lesson(title, paragraphs=paragraphs, groups=groups)


def reading_a(project, round_no, rng, evidence):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    observed, caution = evidence[topic]
    teams = ("local council", "public library", "university team", "residents’ association")
    team = teams[(round_no - 1) % 4]
    weeks = 4 + round_no % 9
    before, after = 23 + round_no, 39 + round_no + round_no % 12
    reported_weeks = weeks if round_no % 2 else weeks + 2
    published_blank = round_no % 3 != 0
    report_sheet = ("The final report included the coding rules and a blank observation sheet."
                    if published_blank else "The final report reproduced the coding rules but omitted the observation sheet.")
    paragraphs = [
        f"{problem}. The {team} was asked to examine the issue, following a series of complaints about existing arrangements. Its first step was to observe what normally happened at {site}. One detail caught the observers’ attention. {observed}. The team did not notify regular users of the exact dates of those observations. There was concern that a public announcement might encourage people to alter their behaviour briefly, leaving the researchers with an unusually favourable picture of an ordinary week.",
        f"The intervention selected for assessment was {method}. {mechanism}. One reason for choosing the intervention was that staff could introduce it without rebuilding the site. The original arrangements remained in place during the baseline period so they could be compared with the revised arrangement later. Staff used the same definition of each recorded event throughout the study, even when field workers suggested a broader definition halfway through the project.",
        f"The primary measure was {metric}. The observations for the published analysis covered {weeks} weeks in total. The initial figure was {before}, and after the change the comparable figure was {after}. The researchers did not recruit extra staff during the second period, so changes in staffing were unlikely to explain the difference. However, other explanations remained possible. The report therefore described an association and called for a study that would test the proposed cause.",
        f"{limit}. There was also a concern about how the primary measure should be interpreted. {caution}. One reviewer proposed repeating the trial at a different site before expanding the scheme. Another suggested keeping the same site and changing the observation schedule. Both approaches would extend the evidence, but they would answer different questions. A new location would tell us something about how broadly the findings apply. A revised schedule might show whether daily or seasonal patterns had affected the original result.",
        f"{report_sheet} The rules allowed readers to see what had been counted and made the study easier to repeat. The researchers nevertheless advised against treating the new figure as a performance target. Once a measure becomes a target, staff may spend more effort improving the figure than addressing the problem that originally made the measure useful. The distinction is important for any organisation considering wider use of the scheme.",
    ]
    return passage(f"{topic} · A local trial", paragraphs, [
        task("Understand the study", "mc", [
            select(rng, f"Which specific example does the first paragraph give about {topic.lower()}?", observed + ".",
                   [mechanism + ".", limit + ".", caution + "."], "One detail caught… 다음이 시범 운영 전의 실제 관찰입니다. " + observed + "."),
            select(rng, "What practical reason helped the team choose the intervention?", "It could be introduced without rebuilding the site.", ["It required neither staff training nor observation.", "The site had used it for several years.", "It allowed the measurement to be replaced halfway through."], "둘째 문단의 without rebuilding the site가 이유입니다."),
            select(rng, f"Which concern does the passage raise about interpreting the {topic.lower()} result?", caution + ".",
                   [observed + ".", "The original observers may have forgotten to include their names.", "An entirely different intervention was introduced in the first period."], "넷째 문단에서 측정 결과를 해석할 때 별도로 고려할 점을 확인합니다. " + caution + "."),
            select(rng, "What danger does the final paragraph identify?", "Staff might focus on raising the figure and neglect the original problem.", ["The coding rules might make the project expensive.", "The published analysis might reveal the identities of participants.", "Readers might reject every alternative measure."], "마지막 두 문장이 수치를 목표로 삼았을 때의 부작용을 설명합니다."),
        ]),
        task("Check the facts", "tf", [
            judge(f"The {team} observed the existing situation before introducing the change.", "True", "첫 문단의 first step 설명이 진술과 일치합니다."),
            judge("The team changed the definition of the recorded events during the study.", "False", "둘째 문단은 도중에 제안이 있었지만 같은 정의를 유지했다고 합니다."),
            judge(f"The published analysis was based on {reported_weeks} weeks of observation.", "True" if weeks == reported_weeks else "False", f"셋째 문단의 실제 관찰 기간은 {weeks}주입니다."),
            judge("The research team received funding from a private foundation.", "Not Given", "연구비 출처는 지문에 나와 있지 않습니다."),
            judge("The final report provided a blank observation sheet.", "True" if published_blank else "False",
                  "마지막 문단 첫 문장에서 관찰 기록지를 포함했다고 설명합니다." if published_blank else
                  "마지막 문단 첫 문장에서 관찰 기록지를 제외했다고 설명합니다."),
        ], "Choose TRUE if the statement agrees with the text, FALSE if it contradicts the text, or NOT GIVEN if the text does not say."),
        task("Complete the study summary", "summary", [
            fill("Trial location: ___", site.removeprefix("a ").removeprefix("an "), f"첫 문단에서 관찰 장소를 {site}(으)로 밝힙니다.", site),
            fill("The main measure was ___.", metric, f"primary measure 뒤의 {metric}이 측정 지표입니다."),
            fill("The figure before the change was ___.", str(before), f"initial figure의 값은 {before}입니다."),
            fill("The comparable figure after the change was ___.", str(after), f"변경 후 대응하는 값은 {after}입니다."),
        ], "Use NO MORE THAN FOUR WORDS AND/OR A NUMBER from the passage for each answer."),
    ])


def reading_b(project, round_no, rng, evidence):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    observed, caution = evidence[topic]
    names = ("Dr Shah", "Prof Evans", "Dr Liang", "Prof Mensah", "Dr Patel")
    person = [names[(round_no + index) % len(names)] for index in range(5)]
    paragraphs = [
        f"A. {problem}. At {site}, the first proposed response was {method}. {mechanism}. {person[0]} argued that the whole project would be difficult to evaluate until the team had agreed on a working definition of success. For example, an improvement for the most frequent users could coexist with a worse outcome for first-time users. The researcher wanted a definition that accounted for both groups before any measurement began.",
        f"B. {person[1]} began with a practical question about access to the data. Some records that would have been useful were stored by other organisations, which could not release them quickly. Rather than postponing the project, the study used {metric} as the primary evidence. This gave the team something it could observe consistently, although it ruled out analyses that required a complete record of what happened in the surrounding area.",
        f"C. According to {person[2]}, one concern was how the schedule might shape the result. The first two sessions were initially planned for the busiest days because that would maximise the number of observations. This approach was abandoned after a technician pointed out that the busiest days brought a different mix of users. Staff instead spread the sessions evenly over a longer period, even though that increased travel costs.",
        f"D. {person[3]} drew attention to a detail worth investigating in the field notes. {observed}. The study compared the feedback of people who had attended once with that of people who came repeatedly. It found that the first group gave more weight to the clarity of instructions, whereas regular visitors talked more about visit length. This review of feedback was separate from the numerical result.",
        f"E. {person[4]} recommended an outside replication before any expansion. {limit}. {caution}. A group working independently might notice details the original team regarded as unimportant. If the same result occurred despite minor variations in the procedure, there would be a better case for applying the approach elsewhere. If a different result appeared, the contrast could help researchers identify which part of the procedure mattered most.",
    ]
    headings = task("Match headings to paragraphs", "headings", [
        match("Paragraph A", "Defining a satisfactory outcome", "두 구성원 집단에 적용될 성공 기준을 먼저 정하자는 내용입니다."),
        match("Paragraph B", "An alternative when records are unavailable", "기관의 기록을 바로 받을 수 없어 관찰 가능한 자료를 선택합니다."),
        match("Paragraph C", "Observing more than one kind of day", "가장 바쁜 날만 조사하는 대신 관찰 일정을 분산합니다."),
        match("Paragraph D", "Different priorities among users", "처음 방문한 사람과 재방문자의 관심사가 다릅니다."),
    ], "Choose the best heading for each paragraph.")
    headings["choices"] = ["Defining a satisfactory outcome", "An alternative when records are unavailable",
                            "Observing more than one kind of day", "Different priorities among users",
                            "Why running costs were reduced", "Recruiting additional observers"]
    rng.shuffle(headings["choices"])
    information = task("Find details in the passage", "information", [
        match("a reason why project costs increased", "C", "C 문단 마지막에서 조사 기간을 늘리면서 이동 비용이 증가했다고 설명합니다."),
        match("a proposal to reproduce the work with an independent team", "E", "E의 outside replication이 외부 팀의 반복 검증입니다."),
        match("the following example from the field notes: " + observed, "D", "D는 field notes를 언급하며 이 사례를 설명합니다."),
        match("an example in which two groups might have opposite outcomes", "A", "A는 단골 이용자의 개선과 첫 방문자의 악화가 함께 일어날 수 있다고 설명합니다."),
    ], "Choose the paragraph, A–E, that contains each detail.")
    information["choices"] = list("ABCDE")
    features = task("Match researchers to ideas", "features", [
        match(prompt, name, f"{chr(65 + index)} 문단에서 {name}의 논점을 확인할 수 있습니다.")
        for index, (name, prompt) in enumerate(zip(person, (
            "Establish in advance what success means.",
            f"Use {metric} rather than wait for other organisations’ records.",
            "Avoid collecting data only on the busiest days.",
            "Investigate this observation further: " + observed,
            "Ask another group to repeat the work.",
        )))
    ], "Choose the researcher associated with each idea.")
    features["choices"] = sorted(person)
    rng.shuffle(features["questions"])
    return passage(f"{topic} · Five research perspectives", paragraphs, [headings, information, features])


def reading_c(project, round_no, rng, evidence):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    observed, caution = evidence[topic]
    checklist = ("audit sheet", "site log", "control form", "field notebook")[round_no % 4]
    person = ("volunteers", "trainees", "supervisors", "research assistants")[round_no % 4]
    board = ("advisory panel", "research committee", "site council", "review board")[round_no % 4]
    lag = ("six months", "one year", "two years", "three months")[round_no % 4]
    paragraphs = [
        f"{problem}. At {site} one possible response is {method}. {mechanism}. In practice the situation can be less straightforward. {observed}. I support a limited trial, but I do not regard one favourable result as enough to justify permanent funding. A trial provides an opportunity to find the weaknesses of a proposal before it is implemented on a larger scale. Its value should be judged partly by whether it brings those weaknesses to light.",
        f"At the outset I would have the {person} describe each observation in a {checklist}. The description should be completed before any totals are calculated. This order matters: a surprising total can lead people to reinterpret ambiguous observations after the event. The team should then combine the records into one dataset. A published figure without the underlying definitions may make it difficult for a reader to understand what has actually changed.",
        f"The team would send its dataset to the {board} for a check of the calculations. The reviewers should be able to reconstruct the headline figure from the records that were collected in the field. They should also explain what the main measure, {metric}, cannot capture. In my view, the report should consider this qualification: {caution}. An intervention might raise the recorded figure yet create an inconvenience for some of the people it is intended to help.",
        f"{limit}. These constraints do not make the original study useless. They simply narrow the conclusion we can safely draw from it. I would repeat the trial after {lag}, using an observation period of the same length. A later result that differs from the original would be valuable evidence, especially if staff could say which local conditions had changed in the meantime. An exact repeat is useful only if the conditions are documented.",
        "The main argument for expansion is that a larger programme might benefit more people. I agree that scale matters, but it should follow evidence about which element of the trial produced the observed effect. Otherwise decision-makers could spend substantial sums repeating a costly element that contributed little. If resources are limited, finding the crucial element is a reasonable priority before the project is extended to new places.",
    ]
    endings = task("Match the sentence endings", "endings", [
        match("The first stage of a trial should reveal…", "weaknesses of the proposal.", "첫 문단에서 시범 운영을 통해 약점을 발견해야 한다고 말합니다."),
        match("The reviewers should be able to reproduce…", "the headline figure from the records.", "셋째 문단에서 현장 기록으로 대표 수치를 재구성할 수 있어야 한다고 합니다."),
        match("A follow-up result that differs can help identify…", "which local conditions may have changed.", "넷째 문단에서 결과 차이와 함께 현장 조건의 변화를 확인할 수 있다고 설명합니다."),
    ], "Choose the correct ending for each sentence.")
    endings["choices"] = ["weaknesses of the proposal.", "the headline figure from the records.", "which local conditions may have changed.",
                          "an unconditional commitment to funding.", "original invoices for all equipment."]
    rng.shuffle(endings["choices"])
    diagram = task("Label the evaluation process", "diagram", [
        fill("Box 1 · Record observations in the ___", checklist, f"기록은 {checklist}에 남깁니다."),
        fill("Box 2 · Forward the dataset to the ___", board, f"자료 검토를 맡는 기관은 {board}입니다."),
    ], "Use NO MORE THAN TWO WORDS from the passage for each label.")
    diagram["visual"] = {"kind": "flow", "labels": ["1 · Field record", "Combine the records", "2 · External check"]}
    return passage(f"{topic} · An argument for staged evaluation", paragraphs, [
        task("Identify the writer’s view", "yn", [
            judge("One positive result is sufficient to justify permanent funding.", "No", "첫 문단에서 긍정적 결과 한 번으로 영구 지원을 결정할 수 없다고 말합니다.", True),
            judge("Descriptions should be written before the team calculates any totals.", "Yes", "둘째 문단에서 집계 전에 관찰 내용을 작성하라고 주장합니다.", True),
            judge(("The records from the project on " + topic.lower() + " should be kept for at least five years.") if round_no % 2 else
                  ("The report on " + topic.lower() + " should acknowledge this point: " + caution + "."),
                  "Not Given" if round_no % 2 else "Yes", "기록 보관 기간에 대한 필자의 견해는 나오지 않습니다." if round_no % 2 else
                  "셋째 문단에서 필자가 이 사항을 검토하라고 권고합니다.", True),
            judge("Decision-makers should investigate what produced the effect before expanding the programme.", "Yes", "마지막 문단에서 효과를 낸 요소를 확인한 뒤 사업을 확대하라고 말합니다.", True),
        ], "Choose YES if the statement agrees with the writer’s view, NO if it contradicts it, or NOT GIVEN if the writer’s view is unclear."),
        endings,
        task("Complete the sentences", "sentence", [
            fill("Individual records would be combined into one ___.", "dataset", "둘째 문단의 one dataset에서 필요한 명사를 찾습니다."),
            fill("The main measure discussed by the writer is ___.", metric, f"셋째 문단에서 주된 측정값을 {metric}(으)로 밝힙니다."),
            fill("The second trial would take place after ___.", lag, f"재실험 시점은 {lag} 뒤입니다."),
        ], "Use NO MORE THAN FOUR WORDS from the passage for each answer."),
        diagram,
        task("Answer briefly", "short", [
            fill("Who would describe each observation at the start?", person, f"둘째 문단에서 관찰 내용을 적을 주체는 {person}입니다.", f"the {person}"),
            fill("What from an expansion might benefit more people?", "a larger programme", "마지막 문단 첫 문장에 규모가 큰 프로그램이 더 많은 사람에게 도움이 될 수 있다고 나옵니다.", "larger programme"),
        ], "Use NO MORE THAN THREE WORDS from the passage for each answer."),
    ])


def reading(round_no, projects, rng, evidence):
    index = round_no - 1
    return [
        reading_a(projects[index], round_no, rng, evidence),
        reading_b(projects[(index + 13) % EXAM_COUNT], round_no, rng, evidence),
        reading_c(projects[(index + 27) % EXAM_COUNT], round_no, rng, evidence),
    ]


def writing_a(project, round_no):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    kind = ("line", "bar", "table", "pie", "flow", "plans")[(round_no - 1) % 6]
    if kind == "flow":
        visual = {"kind": kind, "labels": ["Observe the original site", "Record " + metric,
                    "Introduce " + method, "Repeat the observations", "Compare the two sets of results",
                    "Publish the procedure and findings"]}
        prompt = f"The diagram shows how a team evaluates a project on {topic.lower()} at {site}."
        model = (
            f"The diagram illustrates a six-stage evaluation of a project concerning {topic.lower()}. "
            f"The process begins with an examination of existing conditions at {site} and ends with publication of the method and findings. "
            "Overall, the procedure is organised around a before-and-after comparison. The practical change takes place only after the researchers have established a baseline.\n\n"
            f"In the first stage, staff observe the original site. They then make a record of {metric}, producing the first set of observations. "
            f"Once these records are complete, the team introduces {method}. This is the only stage in which the proposal is actually put into use.\n\n"
            "The researchers then return to observation and carry out the procedure again. They compare the new records with those obtained before the change. "
            "That comparison is followed by publication. In the last stage, the team reports both the findings and the procedure used to obtain them, so readers can distinguish the basis of the evaluation from the result."
        )
    elif kind == "plans":
        previous_rooms = ["Storage", "Display", "Meeting room", "Reception"]
        revised_rooms = ["Workshop", "Display", "Quiet room", "Reception"]
        shift = (round_no // 6) % 4
        before = previous_rooms[shift:] + previous_rooms[:shift]
        after = revised_rooms[shift:] + revised_rooms[:shift]
        directions = ["north-west", "north-east", "south-west", "south-east"]
        storage, display, meeting, reception = [directions[before.index(room)] for room in previous_rooms]
        visual = {"kind": kind, "labels": directions, "before": before, "after": after}
        prompt = f"The plans show {site} before and after a redesign for a public programme on {topic.lower()}."
        model = (
            f"The two plans show how {site} was rearranged for a public programme on {topic.lower()}. "
            "Overall, two of the four rooms were given new uses, while the display and reception retained their previous locations. The plans show a reallocation of existing areas, with the same four positions in both layouts.\n\n"
            f"One change occurred in the {storage} corner. This location originally contained the storage area, but the revised plan shows a workshop in its place. The display, by contrast, remains in the {display} corner. The map therefore identifies the workshop as a new use within an existing space.\n\n"
            f"The former meeting room in the {meeting} was converted into a quiet room, while reception continues to occupy the {reception} corner. "
            "The workshop and quiet room replace different facilities: one takes over a space used for storage, while the other takes over a room previously used for meetings. The plans do not indicate any additional rooms outside this four-room arrangement."
        )
    else:
        labels = ["2021", "2022", "2023", "2024"] if kind in {"line", "table"} else ["North", "East", "South", "West"]
        base = 56 + round_no * 3
        earlier = [base, base + 13, base + 8, base + 28]
        later = [base + 31, base + 24, base + 39, base + 49]
        if kind == "pie":
            a, b, c = 37 + round_no % 7, 25 + round_no % 5, 17 + round_no % 5
            d = 100 - a - b - c
            visual = {"kind": kind, "labels": labels, "series": [{"name": "Share of participants (%)", "values": [a,b,c,d]}]}
            prompt = f"The chart shows the percentage distribution of participants in a programme on {topic.lower()} across four districts."
            model = (
                f"The chart compares the shares of participants in a programme on {topic.lower()} from four districts. Overall, North accounted for the largest share, "
                f"followed by East, while neither South nor West contributed as much as one quarter of the total. No district accounted for half the participants.\n\n"
                f"North represented {a}% of the total, compared with {b}% for East. This put North {a-b} percentage points ahead of East. "
                f"Taken together, the two districts supplied {a+b}% of participants, which was considerably more than the combined share of the other two districts.\n\n"
                f"The remaining participants came from South and West, with shares of {c}% and {d}% respectively. These two districts together made up {c+d}% of the total. "
                + (f"The combined figure was the same as North’s share alone. " if c+d == a
                   else f"Compared with North alone, this combined figure was {abs(a-c-d)} percentage points {'higher' if c+d > a else 'lower'}. ") +
                f"The shares of South and West differed by {abs(c-d)} percentage points. "
                "The figures therefore show a concentration of participation in North and East rather than an even distribution across the four districts shown in the chart."
            )
        else:
            visual = {"kind": kind, "labels": labels, "series": [
                {"name": "Introductory sessions", "values": earlier}, {"name": "Follow-up sessions", "values": later},
            ]}
            prompt = f"The {'table' if kind == 'table' else 'chart'} shows attendance at introductory and follow-up sessions on {topic.lower()}."
            model = (
                f"The {'table' if kind == 'table' else 'chart'} compares attendance at introductory and follow-up sessions on {topic.lower()} across four categories. "
                f"Overall, attendance was higher at the follow-up sessions in all four cases. Both series recorded their highest figure in {labels[3]}, though the size of the difference between the two series varied.\n\n"
                f"In {labels[0]}, introductory attendance was {earlier[0]}, against {later[0]} for follow-up sessions. The corresponding figures in {labels[1]} were {earlier[1]} and {later[1]}. "
                f"The gap there was {later[1]-earlier[1]}, the smallest of the four, compared with a difference of {later[0]-earlier[0]} in {labels[0]}.\n\n"
                f"Attendance in {labels[2]} reached {earlier[2]} for introductory sessions and {later[2]} for follow-up sessions. The difference of {later[2]-earlier[2]} matched that in {labels[0]}. "
                f"Finally, in {labels[3]}, the figures reached {earlier[3]} and {later[3]} respectively, the highest individual values shown. Thus, although the final category had the highest turnout, the largest gap was shared by two other categories. "
                f"The lowest figure for follow-up sessions, {min(later)}, was higher than even the highest figure for introductory sessions, {max(earlier)}."
            )
    return lesson("Task 1 · Visual information", type="task-1", prompt=prompt +
                  "\n\nSummarise the information by selecting and reporting the main features, and make comparisons where relevant. Write at least 150 words.",
                  visual=visual, model=model, check=["핵심 특징을 한눈에 보여 주는 개요가 있나요?",
                   "수치·방향·순서를 정확히 비교했나요?", "자료에 근거 없는 해석을 덧붙이지 않았나요?"], minimum=150)


def writing_b(project, round_no, evidence):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    observed, caution = evidence[topic]
    variants = (
        (f"Some people think governments should {policy}. To what extent do you agree or disagree?",
         "I support the proposal where there is a clear public benefit, although it should be introduced in stages."),
        (f"Some people argue that the public sector should {policy}. Others prefer to leave the decision to individuals and organisations. Discuss both views and give your opinion.",
         "There is a case for both approaches, but I favour public coordination combined with scope for local decisions."),
        (f"Governments in some places intend to {policy}. Do the advantages of this approach outweigh the disadvantages?",
         "On balance, the advantages outweigh the disadvantages when the policy is evaluated before being made permanent."),
        (f"Some governments are considering whether to {policy}. What problem could this policy address, and how should its success be assessed?",
         "The policy could address a practical barrier, and its success should be judged using evidence about both results and access."),
    )
    prompt, stance = variants[(round_no - 1) % len(variants)]
    model = (
        f"Whether governments should {policy} depends on what can be achieved collectively and what can reasonably be left to local organisations. {stance}\n\n"
        f"The strongest argument for public involvement concerns the problem itself. {problem}. A single participant can see the immediate inconvenience, "
        "but may lack the resources to change the arrangements that cause it. Public bodies can coordinate organisations that would otherwise act separately. "
        f"For instance, a small trial at {site} could introduce {method}. {mechanism}. "
        f"An example illustrates why local observation matters. {observed}. This is something a small trial could document directly.\n\n"
        "There are, however, costs to deciding centrally. A national rule may be too rigid for places with different needs, and a funded programme can continue long after the original benefit has disappeared. "
        "Local organisations are often better placed to detect those changes. They may also be able to test a cheaper alternative. "
        "Giving them discretion over delivery would preserve that advantage, provided that they collect enough evidence for outsiders to compare outcomes.\n\n"
        f"In this case, one practical measure would be {metric}. It would be sensible to record this under the existing arrangements and again after a trial. "
        "Feedback from people who could not participate would supplement the figures, because high participation among existing users says little about whether access has improved for others. "
        f"{caution}. A second trial under different conditions would make the eventual decision more defensible.\n\n"
        "In conclusion, I would test the proposal locally and publish the results before committing to wider implementation. "
        "Where the evidence shows a durable improvement that individual action could not deliver, public support is justified."
    )
    return lesson("Task 2 · Essay", type="task-2", prompt=prompt +
                  "\n\nGive reasons for your answer and include relevant examples. Write at least 250 words.",
                  model=model, check=["질문의 모든 요구에 답했나요?", "서론과 결론에서 입장이 일관되나요?",
                  "각 본문 문단의 주장에 이유와 구체적인 사례를 붙였나요?"], minimum=250)


def speaking(project, round_no):
    topic, problem, method, mechanism, limit, metric, site, policy = project
    everyday = (
        ("Do you often try new activities near where you live?",
         "I do occasionally. I tend to go to short events on a Saturday afternoon because I can see whether I like an activity before signing up for a full course."),
        ("What kind of place do you like to visit in your free time?",
         "I like small exhibitions. They’re usually quiet, and I can look closely at something without feeling I have to follow a group."),
        ("Have you ever taken a class outside a school or university?",
         "Yes, I took a short photography class in a library. It was useful because we went outside and tried the techniques straight away."),
        ("How do you usually hear about events in your neighbourhood?",
         "Usually a friend tells me about them. I also check the noticeboard at the library when I return a book."),
        ("What did you enjoy learning when you were younger?",
         "I liked learning how things fitted together. I didn’t always understand the instructions, but I enjoyed trying again when the first attempt failed."),
        ("Do you normally make plans for the weekend in advance?",
         "I make one plan in advance and leave the rest open. That way I have something to look forward to without filling every hour."),
        ("Do you prefer organised tours or visiting places on your own?",
         "I prefer going on my own unless the place is very unfamiliar. A guide is helpful when there are details I would otherwise walk past."),
        ("Do you ever ask other people to show you how to do something?",
         "Yes, particularly if I need to use unfamiliar equipment. A short demonstration saves me time and gives me a chance to ask about safety."),
    )
    part_1 = [
        everyday[(round_no - 1) % len(everyday)],
        ("How do you usually learn about a new topic?",
         "I start with a brief explanation and write down one thing I still don’t understand. Then I look for a practical example, which gives me something more concrete to remember."),
        ("Do you prefer learning alone or with other people?",
         "I usually read by myself first, so I can go at my own pace. Afterwards I like discussing what I found because other people often notice details I missed."),
        (f"If you could visit {site}, what would you want to learn there?",
         f"I’d ask what staff are doing about {topic.lower()}. Seeing how the work is done would be more helpful than simply reading another description."),
    ]
    cue = (f"Describe a practical idea you heard about related to {topic.lower()}.\n\n"
           "You should say:\n• where you heard about it\n• what problem it aimed to solve\n"
           "• how the idea works\n\nand explain why you found it memorable.")
    part_2 = (
        f"I’d like to describe an idea I heard about during a visit to {site}. I was interested in {topic.lower()}, but at first I didn’t know which part of the subject the staff were working on. "
        f"A member of the team started by explaining a practical problem. {problem}. I could see why people might notice the inconvenience without knowing what caused it.\n\n"
        f"The idea was to try {method}. The staff member explained it quite simply. {mechanism}. What I liked was that the idea involved a change people could see or try for themselves. "
        "It wasn’t necessary to understand every technical detail before forming an opinion about whether it might be helpful.\n\n"
        f"The team also wanted to keep a record of {metric}. That part of the visit stuck with me because I had assumed they would simply ask whether people liked the change. "
        "Recording what happened gives them another way to compare the new arrangement with the old one. I remember the idea mainly because the explanation connected a familiar difficulty to a practical response, then showed how the result could be checked."
    )
    part_3 = [
        (f"Who should decide whether a project about {topic.lower()} is worth funding?",
         f"I think an organisation responsible for the budget should make the final decision, but it should hear from people who use the service. For instance, a trial at {site} could reveal problems that are invisible in a funding application."),
        ("What are the advantages and disadvantages of testing a change on a small scale?",
         "The advantage is that staff can correct a mistake before it affects many people. The disadvantage is that a small group may be unusually enthusiastic. The results are more convincing when a second trial includes people with different needs."),
        ("Can measuring an outcome change the way people work?",
         f"It can. If the figure for {metric} becomes the only measure of success, staff may focus on the number and give less attention to things that are harder to count. I would combine records with feedback so the measure does not become the whole objective."),
        ("When might a successful local scheme fail in another place?",
         f"It might fail where the original conditions are absent. One uncertainty in this example is worth considering. {limit}. Before transferring it, I’d find out whether that difference could affect how the scheme works."),
    ]
    return [
        lesson("Part 1 · Interview", type="part-1", prompt="Answer four short questions about a familiar topic.",
               speaking=[{"question": question, "model": model} for question, model in part_1],
               check=["질문에 먼저 답하고 이유나 예를 덧붙였나요?", "한 질문에 지나치게 길게 답하지 않았나요?"]),
        lesson("Part 2 · Long turn", type="part-2", prompt=cue, model=part_2,
               check=["1분 동안 핵심 단어만 메모했나요?", "카드의 모든 항목을 다루고 마지막에 기억에 남은 이유를 설명했나요?",
                      "말을 멈추지 않고 2분 이내로 이어 갔나요?"]),
        lesson("Part 3 · Discussion", type="part-3", prompt="Discuss the broader questions connected with Part 2.",
               speaking=[{"question": question, "model": model} for question, model in part_3],
               check=["개인 경험을 넘어 일반적인 논점을 설명했나요?", "주장에 근거나 반례를 붙였나요?"]),
    ]


def verify(round_data, round_no):
    for area, expected in (("listening", [10]*4), ("reading", [13, 13, 14])):
        passages = round_data[area]
        counts = [sum(len(group["questions"]) for group in p["groups"]) for p in passages]
        assert counts == expected, (round_no, area, counts)
        assert {g["type"] for p in passages for g in p["groups"]} == set(TYPES[area])
        for p in passages:
            for group in p["groups"]:
                for q in group["questions"]:
                    options = q.get("options", group.get("choices"))
                    assert not options or q["answer"] in options, (round_no, q)
                    assert q["note"]
    for area in ("writing", "speaking"):
        assert tuple(p["type"] for p in round_data[area]) == TYPES[area]
    for exercise in round_data["writing"]:
        assert len(exercise["model"].split()) >= exercise["minimum"], (round_no, exercise["type"])


def main():
    projects = [row.split("|") for row in (ROOT/"_authoring/projects.txt").read_text(encoding="utf-8").splitlines()
                if row and not row.startswith("#")]
    evidence = {topic: (observed, caution) for topic, observed, caution in
                (row.split("|") for row in (ROOT/"_authoring/evidence.txt").read_text(encoding="utf-8").splitlines()
                 if row and not row.startswith("#"))}
    assert len(projects) == len({row[0] for row in projects}) == EXAM_COUNT
    assert set(evidence) == {row[0] for row in projects}
    target = ROOT / "rounds"
    target.mkdir(exist_ok=True)
    counts = {area: dict.fromkeys(keys, 0) for area, keys in TYPES.items()}
    for number, project in enumerate(projects, 1):
        rng = random.Random(9100 + number)
        data = {
            "listening": listening(number, project, rng, evidence),
            "reading": reading(number, projects, rng, evidence),
            "writing": [writing_a(project, number), writing_b(projects[(number + 10) % EXAM_COUNT], number, evidence)],
            "speaking": speaking(project, number),
        }
        verify(data, number)
        for area, lessons in data.items():
            for exercise in lessons:
                if "groups" in exercise:
                    for group in exercise["groups"]:
                        counts[area][group["type"]] += len(group["questions"])
                else:
                    counts[area][exercise["type"]] += 1
        (target / f"{number:02}.json").write_text(
            "{\n" + ",\n".join(
                f'  "{area}": [\n' + ",\n".join("    " + json.dumps(item, ensure_ascii=False) for item in lessons) + "\n  ]"
                for area, lessons in data.items()
            ) + "\n}\n", encoding="utf-8",
        )
    (ROOT / "counts.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    print({area: sum(values.values()) for area, values in counts.items()})


if __name__ == "__main__":
    main()
