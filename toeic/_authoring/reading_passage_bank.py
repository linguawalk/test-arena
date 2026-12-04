"""Build Part 7 scenarios with answers derived from the accompanying documents."""

from dataclasses import dataclass
from pathlib import Path
from random import Random


@dataclass(frozen=True)
class Context:
    topic: str
    org: str
    event: str
    room: str
    alt: str
    item: str
    team: str


def contexts():
    source = Path(__file__).with_name("reading_scenarios.txt")
    data = [
        Context(*(field.strip() for field in line.split("|")))
        for line in source.read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    ]
    if len(data) != 24 or len({context.org for context in data}) != len(data):
        raise ValueError("Expected 24 distinct workplace settings")
    return data


def clock(minutes):
    hour, minute = divmod(minutes, 60)
    return f"{hour % 12 or 12}:{minute:02d} {'a.m.' if hour < 12 else 'p.m.'}"


def money(amount):
    return "$" + f"{amount:,}"


def item(prompt, correct, wrong, explanation):
    answer = str(correct)
    choices = (answer, *(str(option) for option in wrong))
    if len(choices) != 4 or len(set(choices)) != 4:
        raise ValueError(f"Duplicate options {choices}: {prompt}")
    return prompt, answer, choices, explanation


def event_notice(c, rng):
    start = rng.choice(range(540, 811, 30))
    lead = rng.choice((10, 15, 20, 25))
    duration = rng.choice((40, 50, 60, 75))
    days = ("Tuesday", "Wednesday", "Thursday", "Friday")
    deadline = rng.choice(days)
    docs = [(f"{c.org} / Participant Notice", [
        f"On Saturday, {c.event} starts at {clock(start)} in {c.room}. It lasts {duration} minutes. Check in with {c.team} at least {lead} minutes before the start. The desk will close at that point so the staff can prepare the room.",
        f"The event is fully booked. If you cannot attend, send a cancellation to {c.team} by {deadline} so they can contact someone on the waiting list. Guests who accepted a place from the waiting list should bring the same confirmation as everyone else.",
    ])]
    return docs, [
        item("When will the check-in desk close?", clock(start-lead), (clock(start), clock(start+lead), clock(start+duration)), f"{clock(start)}보다 {lead}분 전인 {clock(start-lead)}에 접수를 마칩니다."),
        item("Where will the event take place?", c.room, (c.alt, "The main lobby", "The loading dock"), f"첫 문단에 행사 장소로 {c.room}이 명시됩니다."),
        item("When should someone who cannot attend notify the team?", "By " + deadline, ["By " + d for d in days if d != deadline], f"불참 통보 기한은 {deadline}입니다."),
        item("What is indicated about guests from the waiting list?", "They should bring their confirmation.", ("They pay at the loading dock.", "They must wait until the desk closes.", "They can attend without accepting a place."), "대기 명단에서 자리를 받은 사람도 확인서를 가져옵니다."),
    ]


def claims_policy(c, rng):
    limit = rng.choice(range(80, 181, 20))
    paid = limit + rng.choice((12, 18, 24))
    terms = (5, 7, 10, 14)
    days = rng.choice(terms)
    teams = ("Finance", "Accounts Payable", "Employee Services", "Visitor Services")
    department = rng.choice(teams[:3])
    docs = [(f"{c.org} / Intercity Travel Reimbursement", [
        f"Employees of {c.org} who travel between branch offices may claim rail fares up to {money(limit)} per trip. First-class supplements, parking charges, and food are excluded. A standard rail fare of {money(paid)} qualifies, but payment will be reduced to the per-trip limit.",
        f"Send the itemized ticket receipt to {department} within {days} calendar days after travel. Keep the original until the claim appears on your monthly statement.",
    ])]
    return docs, [
        item("How much will be reimbursed for the example ticket?", money(limit), (money(paid), money(paid-limit), money(limit+paid)), f"{money(paid)} 운임은 한도를 넘으므로 실제 지급액은 {money(limit)}입니다."),
        item("Which expense can an employee claim?", "A standard intercity rail fare", ("A first-class upgrade", "Parking at the station", "Lunch during the trip"), "첫 문단은 표준 열차 운임을 허용하고 나머지 세 항목을 제외합니다."),
        item("Where should the receipt be sent?", department, [t for t in teams if t != department], f"영수증 제출처는 {department}입니다."),
        item("How long does an employee have to send the receipt?", f"{days} calendar days", [f"{n} calendar days" for n in terms if n != days], f"출장 후 달력 기준 {days}일 이내입니다."),
    ]


def room_quote(c, rng):
    seats = rng.choice(range(40, 65, 5))
    need = seats - rng.choice((3, 6, 9))
    base = rng.choice(range(60, 130, 10))
    fee = rng.choice((12, 18, 24, 36))
    hours = rng.choice((2, 3, 4))
    times = ("Wednesday afternoon", "Thursday morning", "Friday afternoon", "Saturday morning")
    when = rng.choice(times)
    charge = base*hours + fee
    docs = [
        (f"{c.org} / Room Hire", [
            f"{c.room}: {seats-12} seats, {money(base-20)} per hour, screen included. {c.alt}: {seats} seats, {money(base)} per hour, screen available for a one-time fee of {money(fee)}.",
            "Both rooms can be booked for two or more hours. The quoted prices exclude refreshments.",
        ]),
        ("Organizer Email / Booking Request", [
            f"Please reserve a room for {c.event} on {when} for {hours} hours. We expect {need} guests and need a display screen. We will bring our own refreshments.",
        ]),
    ]
    return docs, [
        item("Which room meets the organizer’s requirements?", c.alt, (c.room, "Either room", "Neither room"), f"{need}명에게 {seats-12}석인 방은 작고 {c.alt}의 {seats}석은 충분합니다."),
        item("What is the total cost of the required booking?", money(charge), (money(base*hours), money(charge+fee), money((base-20)*hours)), f"시간당 {money(base)}에 {hours}시간을 곱하고 화면 사용료 {money(fee)}를 더합니다."),
        item("When does the organizer want the room?", when, [t for t in times if t != when], f"예약 요청에서 {when}라고 명시합니다."),
        item("What distinguishes the larger room?", "Its screen costs extra.", ("It cannot be hired for two hours.", "It has fewer seats.", "It includes refreshments."), "큰 방의 화면에는 별도 고정 요금이 붙습니다."),
        item("What will the organizers supply themselves?", "Refreshments", ("The display screen", "An extra room", "All lighting"), "구매 담당자는 음료와 간식을 가져오겠다고 밝혔습니다."),
    ]


def shipment(c, rng):
    qty = rng.choice((9, 12, 15, 18))
    remaining = rng.choice((2, 3, 4))
    ready = qty-remaining
    unit = rng.choice((8, 11, 14, 17))
    fee = rng.choice((5, 7, 9))
    docs = [
        (f"{c.org} / Order Record", [
            f"Order {qty} {c.item}, {money(unit)} each. Standard delivery is quoted at {money(fee)} per shipment. Items are invoiced only as they ship.",
        ]),
        ("Supplier Email / Partial Shipment", [
            f"We have {ready} matching items in stock and can send them today. The balance will not be available until next week. If you accept this plan, we will charge delivery only on the first shipment. We cannot substitute another design without your approval.",
        ]),
    ]
    return docs, [
        item("How many items can the supplier ship today?", ready, (qty, remaining, ready+1), f"오늘 발송 가능한 재고는 {ready}개입니다."),
        item("How many items will remain after the first shipment?", remaining, (ready, qty, qty+1), f"전체 {qty}개에서 먼저 보낼 {ready}개를 뺍니다."),
        item("If the customer accepts, what is the first invoice total?", money(ready*unit+fee), (money(ready*unit), money(qty*unit+fee), money(remaining*unit+fee)), f"첫 배송 상품 {ready}개 값에 배송비 {money(fee)}를 더합니다."),
        item("What requires customer approval?", "Substituting a different design", ("Invoicing shipped items", "Checking the warehouse inventory", "Stating the standard delivery fee"), "다른 디자인으로 대체하려면 구매자가 먼저 승인해야 합니다."),
        item("What will happen to the second delivery fee?", "It will not be charged.", ("It will be twice the standard fee.", "It must be paid before the first dispatch.", "It will appear in both invoices."), "공급업체는 최초 발송에만 배송료를 부과합니다."),
    ]


def appointment(c, rng):
    start = rng.choice((540, 570, 600, 630))
    lead = rng.choice((30, 45, 60))
    fees = (10, 15, 20, 25)
    fee = rng.choice(fees)
    room, other = rng.sample((c.room, c.alt), 2)
    docs = [
        (f"{c.org} / Appointment Policy", [
            f"Bring photo ID. Arrive {lead} minutes before the start if you need to complete a new registration. A {money(fee)} fee applies only to appointments missed without notice. One change is allowed at no cost if requested a day ahead.",
        ]),
        ("Visit Confirmation", [
            f"Your appointment regarding {c.event} is on Friday at {clock(start)} in {room}. This is your first visit and you must register. Staff at {other} can give directions, but appointments do not take place there.",
        ]),
    ]
    return docs, [
        item("When should the recipient arrive?", clock(start-lead), (clock(start), clock(start+lead), clock(start-10)), f"첫 방문이므로 {lead}분 전인 {clock(start-lead)}까지 도착합니다."),
        item("Where is the appointment booked?", room, (other, "The main entrance", "The loading ramp"), f"예약 장소는 {room}이며 {other}는 길 안내를 하는 곳입니다."),
        item("What must the recipient bring?", "Photo ID", ("A manager’s signature", "Proof of a previous visit", "A printed map"), "예약 정책에서 사진이 있는 신분증을 지참하라고 안내합니다."),
        item("When does the missed-appointment fee apply?", "When a customer fails to attend without notice", ("When the date is changed a day ahead", "When a new registration is completed", "When the receptionist gives directions"), "연락 없이 불참할 때에만 요금이 붙습니다."),
        item("How much is the missed-appointment fee?", money(fee), [money(x) for x in fees if x != fee], f"이용 정책에 {money(fee)}라고 명시합니다."),
    ]


def restock(c, rng):
    stock = rng.choice((12, 16, 21, 24))
    remaining = rng.choice((5, 7, 9))
    goal = stock + remaining
    north = rng.choice((8, 10, 13, 16))
    south = north + rng.choice((2, 3, 4))
    fee = rng.choice((6, 12, 18))
    total = stock*north + remaining*south + fee
    docs = [
        (f"{c.org} / Requisition", [f"Obtain {goal} matching {c.item} for {c.event} by Friday morning. Two suppliers have been approved."]),
        ("Supplier Stock and Prices / Thursday", [f"North Depot: {stock} units at {money(north)} each. More arrive Monday. South Depot: {goal} units at {money(south)} each. South charges {money(fee)} for Friday delivery. Collection at North is free."]),
        ("Buyer Email / Final Decision", ["Collect all available units from North today. Request Friday delivery from South for just the balance. Both suppliers have confirmed that their items are identical."]),
    ]
    return docs, [
        item("How many units should the buyer order from South?", remaining, (stock, goal, remaining+1), f"필요한 {goal}개에서 North의 재고 {stock}개를 빼면 {remaining}개입니다."),
        item("What is the total cost of the buyer’s plan?", money(total), (money(total-fee), money(goal*south+fee), money(goal*north)), f"North 상품값 {money(stock*north)}, South 상품값 {money(remaining*south)}, South 배송료 {money(fee)}의 합입니다."),
        item("What should happen to the units bought at North?", "They should be collected on Thursday.", ("They should arrive from South on Friday.", "They should be held until Monday.", "They should be shipped at an added fee."), "목요일 이메일에서 North 재고를 오늘 직접 수령하라고 지시합니다."),
        item("Why does the buyer use both suppliers?", "North lacks enough stock to meet the deadline.", ("South sells a different type of item.", "North charges a higher unit price.", "The request prohibits using one supplier."), "North는 저렴하지만 나머지 물량이 마감 후인 월요일에 들어옵니다."),
        item("What has been confirmed about the two suppliers’ items?", "They are identical.", ("They have the same price.", "They have different specifications.", "Both can be collected free from South."), "최종 이메일에서 두 회사 제품이 동일하다고 확인합니다."),
    ]


def changes(c, rng):
    start = rng.choice((570, 600, 630, 660))
    shift = rng.choice((30, 45, 60))
    advance = rng.choice((10, 15, 20))
    revised = advance + 10
    changed = start + shift
    old, new = rng.sample((c.room, c.alt), 2)
    docs = [
        (f"{c.org} / Published Schedule", [f"{c.event.capitalize()} starts at {clock(start)} in {old}. Other sessions will proceed as printed. Reserve added equipment through {c.team}."]),
        ("Participant Email / Initial Confirmation", [f"Your place is confirmed. Bring photo ID and collect a badge {advance} minutes before the scheduled start. Use the entrance next to the event room."]),
        ("Event-day Update", [f"A maintenance issue affects {old}. Move to {new}. The event starts at {clock(changed)}. Collect your badge {revised} minutes before the new start. Existing confirmations still apply."]),
    ]
    return docs, [
        item("Where is the event now taking place?", new, (old, "The public lobby", "The equipment office"), f"최신 공지에서 장소를 {new}로 바꿨습니다."),
        item("When should participants now collect a badge?", clock(changed-revised), (clock(start-advance), clock(changed), clock(changed-advance)), f"새 시작 시각 {clock(changed)}에서 새 접수 여유 {revised}분을 뺍니다."),
        item("By how much has the start moved?", f"{shift} minutes later", (f"{shift} minutes earlier", f"{shift+15} minutes later", "It has not changed"), f"기존 {clock(start)}에서 새 {clock(changed)}로 {shift}분 늦어졌습니다."),
        item("What is stated about the initial confirmations?", "They remain valid.", ("They must be renewed.", "They are needed only for other sessions.", "They do not cover the moved event."), "최신 안내에서 기존 확인서는 계속 유효하다고 밝힙니다."),
        item("Why is the original venue unavailable?", "A maintenance issue affects it.", ("No projector was ordered for any session.", "Participants wanted more seats.", "The event already ended."), "유지보수 문제가 장소 변경 이유입니다."),
    ]


def service(c, rng):
    inspection = rng.choice((18, 22, 26))
    cleaning = rng.choice((24, 30, 36))
    repair = rng.choice((40, 45, 50))
    spent = inspection+cleaning
    final = spent+repair
    limit = spent+rng.choice((8, 12, 16))
    pickup = rng.choice((840, 870, 900, 930))
    docs = [
        (f"{c.org} / Equipment Service Rates", [f"Inspection {money(inspection)}. Cleaning {money(cleaning)}. Cable replacement {money(repair)}. Obtain approval before undertaking work that would exceed the customer’s limit."]),
        ("Intake Record", [f"Inspection and cleaning authorized. Total spending limit: {money(limit)}. Contact by text for approval above that limit. Collection is scheduled for {clock(pickup)}."]),
        ("Technician Text", [f"The inspection and cleaning are complete, but we found a worn cable. Replacing it would bring the bill to {money(final)}. Reply to this message to approve the extra work. If you decline, your original collection time still applies."]),
    ]
    return docs, [
        item("What is the charge for completed work?", money(spent), (money(inspection), money(limit), money(final)), f"점검 {money(inspection)}과 청소 {money(cleaning)}만 완료했습니다."),
        item("How much would the proposed total exceed the limit?", money(final-limit), (money(repair), money(limit-spent), money(final+1)), f"제안 총액 {money(final)}에서 승인 한도 {money(limit)}를 뺍니다."),
        item("How does the customer approve the additional work?", "By replying to the text", ("By calling the original venue", "By paying at collection", "By writing on the price board"), "접수 기록의 문자 연락 지시와 최신 문자의 회신 요청이 근거입니다."),
        item("When can the customer collect the item if they decline?", clock(pickup), (clock(pickup-30), clock(pickup+30), clock(pickup+60)), f"추가 수리를 거절해도 원래 예약 시각인 {clock(pickup)}은 유지됩니다."),
        item("What prompted the technician’s message?", "A worn cable was found.", ("The customer changed the collection time.", "The inspection was canceled.", "The equipment could not be cleaned."), "최신 문자는 마모된 케이블을 발견해 교체를 승인받으려는 것입니다."),
    ]


PATTERNS = (
    (1, "일정과 접수 공지", "시간과 기한을 구별합니다.", event_notice),
    (1, "비용 청구 정책", "허용 범위와 제출 조건을 대조합니다.", claims_policy),
    (2, "회의실 요금과 예약 요청", "필수 사양과 추가 요금을 교차 확인합니다.", room_quote),
    (2, "주문 기록과 부분 발송", "발송 수량과 청구 범위를 연결합니다.", shipment),
    (2, "예약 정책과 방문 확인", "정책과 개인의 방문 조건을 연결합니다.", appointment),
    (3, "조달 요청과 재고·결정", "수량, 업체별 비용과 최종 지시를 종합합니다.", restock),
    (3, "일정표와 예약·변경", "최신 공지에서 장소와 시각의 변경 사항을 찾습니다.", changes),
    (3, "수리 가격과 접수·승인", "승인 한도, 완료 내역, 추가 조치를 교차 확인합니다.", service),
)


def practice_sets(settings):
    for group, (size, title, guide, build) in enumerate(PATTERNS, 1):
        for serial, context in enumerate(settings, 1):
            slug = f"applied-{group:02}-{serial:02}"
            rng = Random(slug)
            documents, questions = build(context, rng)
            rng.shuffle(questions)
            expected = 4 if size == 1 else 5
            if len(documents) != size or len(questions) != expected:
                raise ValueError(f"{slug}: wrong passage structure")
            yield slug, f"{title} · {context.topic}", guide, size, title, documents, questions
