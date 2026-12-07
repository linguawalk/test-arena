"""Generate JLPT practice banks from the local authoring files and Japanese vocabulary."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parent
RNG = random.Random(10804)
AREAS = (
    ("kanji", "writing", "formation", "context", "paraphrase", "usage"),
    ("form", "order", "text"),
    ("short", "medium", "long", "compare", "theme", "search"),
    ("task", "point", "summary-listen", "utterance", "quick", "integrated"),
)
BLUEPRINT = {
    "N5": ((7, 5, 0, 6, 3, 0), (9, 4, 4), (2, 2, 0, 0, 0, 1), (7, 6, 0, 5, 6, 0)),
    "N4": ((7, 5, 0, 8, 4, 4), (13, 4, 4), (3, 3, 0, 0, 0, 2), (8, 7, 0, 5, 8, 0)),
    "N3": ((8, 6, 0, 11, 5, 5), (13, 5, 5), (4, 6, 4, 0, 0, 2), (6, 6, 3, 4, 9, 0)),
    "N2": ((5, 5, 5, 7, 5, 5), (12, 5, 5), (5, 9, 0, 2, 3, 2), (5, 6, 5, 0, 12, 4)),
    "N1": ((6, 0, 0, 7, 6, 6), (10, 5, 5), (4, 9, 4, 3, 4, 2), (5, 6, 5, 0, 11, 3)),
}
CEFR = {"N5": ("a1",), "N4": ("a2", "a1"), "N3": ("b1", "a2"),
        "N2": ("b2", "b1"), "N1": ("c1", "c2")}


def rows(name):
    return [line.split("|") for line in (ROOT / name).read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]


def question(prompt, answer, wrong, note, source=""):
    options = [answer, *wrong]
    assert len(options) in (3, 4) and len(set(options)) == len(options), (prompt, options)
    return dict(prompt=prompt, answer=answer, options=options, note=note, source=source)


def read_lexicon(path):
    buckets = {}
    for level in {band for bands in CEFR.values() for band in bands}:
        terms = {}
        for f in sorted((path / level).glob("*.json")):
            for row in json.loads(f.read_text(encoding="utf-8-sig")).get("vocab", []):
                term, reading = row.get("t", ""), row.get("read", "")
                example = row.get("ex", {}).get("t", "")
                if (2 <= len(term) <= 8 and re.fullmatch(r"[一-龯々ぁ-ん]+", term)
                        and re.search(r"[一-龯]", term) and re.fullmatch(r"[ぁ-んー]+", reading)
                        and example.count(term) == 1 and row.get("ko")):
                    terms.setdefault(term, [term, reading, row["ko"], example, row.get("pos", "")])
        buckets[level] = list(terms.values())
    return buckets


def vocab_questions(level, lexicon):
    words = {item[0]: item for band in CEFR[level][::-1] for item in lexicon[band]}
    for term, reading, meaning, example, pos in words.values():
        candidates = [item for item in words.values() if item[0] != term and item[1] != reading]
        RNG.shuffle(candidates)
        choices = sorted(candidates, key=lambda item: abs(len(item[1]) - len(reading)) +
                         2 * (item[1][:1] != reading[:1]))
        sounds = list(dict.fromkeys(item[1] for item in choices))[:3]
        spellings = sorted(candidates, key=lambda item: abs(len(item[0]) - len(term)) +
                           2 * (item[0][:1] != term[:1]))
        marked = example.replace(term, "【" + term + "】")
        note = f"{term}（{reading}）은 문장에서 ‘{meaning}’을 뜻합니다."
        yield "kanji", question(marked, reading, sounds, note)
        yield "writing", question(example.replace(term, "【" + reading + "】"), term,
                                  [item[0] for item in spellings[:3]], note)
        others = [item for item in candidates if item[4] == pos and item[2] != meaning]
        # Same part of speech for vocabulary-in-context. Keep the usage blanks
        # attached to the source example and retain the replacement in the note.
        if len(others) >= 3:
            decoys = [item[0] for item in others[:3]]
            yield "context", question(example.replace(term, "＿＿"), term, decoys,
                                      f"‘{meaning}’에 해당하는 표현입니다. 완성 문장: {example}")
        if pos == "noun" and not re.search("물|우유|음료|커피|차$|주스|신발|운동화|부츠|양말|샌들|요리|밥|빵|과일|음식|반찬|라면|수프|고기|식사", meaning):
            yield "usage", question(f"「{term}」の使い方が正しいものはどれですか。", example,
                                    [f"十分な{term}をコップに注いで飲んだ。",
                                     f"道が混んだので、{term}を履いて駅へ向かった。",
                                     f"電子レンジで{term}を温めてから昼ご飯にした。"],
                                    f"{term}（{meaning}）의 의미에 맞는 실제 쓰임은 「{example}」입니다.")


FORMATIONS = (
    ("【み】完成", "未", "아직 완성되지 않은 상태입니다."), ("【み】登録", "未", "등록이 아직 이루어지지 않았습니다."),
    ("【み】確認", "未", "아직 확인하지 않았습니다."), ("【み】解決", "未", "아직 해결되지 않았습니다."),
    ("【み】公開", "未", "아직 공개하지 않았습니다."), ("【み】定", "未", "아직 결정되지 않았습니다."),
    ("【む】料", "無", "요금이 없다는 뜻입니다."), ("【む】関係", "無", "관계가 없다는 뜻입니다."),
    ("【む】許可", "無", "허가가 없다는 뜻입니다."), ("【む】記名", "無", "이름을 적지 않은 상태입니다."),
    ("【む】制限", "無", "제한을 두지 않았다는 뜻입니다."), ("【む】効", "無", "효력이 없다는 뜻입니다."),
    ("【ひ】公開", "非", "공개하지 않는 방침을 나타냅니다."), ("【ひ】会員", "非", "회원이 아닌 사람입니다."),
    ("【ひ】常勤", "非", "상근이 아닌 형태입니다."), ("【ひ】対面", "非", "서로 마주 보지 않는 방식입니다."),
    ("【ふ】適切", "不", "적절하지 않습니다."), ("【ふ】十分", "不", "충분하지 않습니다."),
    ("【ふ】可能", "不", "가능하지 않습니다."), ("【ふ】便", "不", "편리하지 않습니다."),
    ("【ふ】安定", "不", "안정적이지 않습니다."), ("【ふ】正確", "不", "정확하지 않습니다."),
    ("【さい】検討", "再", "다시 검토한다는 뜻입니다."), ("【さい】発行", "再", "다시 발행한다는 뜻입니다."),
    ("【さい】開", "再", "중단한 일을 다시 시작한다는 뜻입니다."),
    ("【ぜん】会場", "全", "모든 행사장을 뜻합니다."), ("【ぜん】日程", "全", "전체 일정을 뜻합니다."),
    ("【ぜん】参加者", "全", "참가자 전원을 뜻합니다."),
    ("【きゅう】会場", "旧", "이전에 쓰던 행사장입니다."), ("【きゅう】制度", "旧", "이전 제도입니다."),
    ("【きゅう】校舎", "旧", "이전에 쓰던 교사입니다."),
)


def word_formation():
    for token, numeral, note in FORMATIONS:
        options = [other for other in ("未", "無", "非", "不", "再", "全", "旧") if other != numeral]
        yield question(f"「{token}」の【 】に入る漢字はどれですか。", numeral, options[:3], note)
        # Reverse the exercise to diagnose confusion among prefixes.
        word = re.sub(r"【.*?】", numeral, token)
        other = [re.sub(r"【.*?】", c, token) for c in options[2:5]]
        yield question(f"適切な表記を選びなさい。（{token.replace('【', '').replace('】', '')}）",
                       word, other, note)


DATES = ("月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日")
TIMES = ("九時", "十時", "十一時", "十二時", "午後一時", "午後二時", "午後三時", "午後四時")


def context(i, row):
    event, site, backup, thing, reason, method, purpose, limit = row
    hour = i % (len(TIMES) - 1)
    return dict(event=event, site=site, backup=backup, thing=thing, reason=reason,
                method=method, purpose=purpose, limit=limit, day=DATES[i % len(DATES)],
                old=DATES[(i + 2) % len(DATES)], time=TIMES[hour], late=TIMES[hour + 1])


def contextual_questions(level, data, other, i):
    event, site, backup, thing, reason, method, purpose, limit, day, old, time, late = data.values()
    easy = level in {"N5", "N4"}
    advanced = level in {"N2", "N1"}
    place_wrong = [site, *[p for p in (other["site"], other["backup"], "市役所")
                           if p not in (site, backup)]][:3]
    day_wrong = [old, DATES[(i + 3) % len(DATES)], DATES[(i + 5) % len(DATES)]]
    time_wrong = [late, *[value for value in TIMES if value not in {time, late}]][:3]
    things = [value for value in (other["thing"], "腕時計", "切符", "消しゴム") if value != thing][:3]
    reason_wrong = [value for value in (other["reason"], "係の人の欠席", "申し込みの不足", "予算の変更") if value != reason][:3]
    intro = f"{event}のお知らせです。"
    if level == "N5":
        venue = f"{site}ではありません。{backup}に来てください。"
        date = f"{old}ではなく、{day}に行います。{time}に始まります。"
        packing = f"{thing}を持って来てください。忘れたら、受付の人に言ってください。"
    elif level == "N4":
        venue = f"{reason}があるので、{site}から{backup}に場所を変えます。"
        date = f"{old}の予定でしたが、都合により{day}の{time}に変わりました。前に予約した人もそのまま参加できます。"
        packing = f"始まる前に{thing}を用意しておいてください。忘れたときは受付で相談できます。"
    elif level == "N3":
        venue = f"{reason}のため、予定していた{site}は使えません。会場を{backup}に変更します。"
        date = f"開催日も{old}から{day}に変更し、{time}から始めます。すでに予約している方は手続きし直す必要はありません。"
        packing = f"当日は{thing}を持参してください。準備が間に合わなければ、受付でそのことを伝えてください。"
    elif level == "N1":
        venue = f"{reason}を受け、{site}での実施を見合わせることとなりました。代替会場として{backup}を確保済みです。"
        date = f"当初お伝えした{old}ではなく、{day}の{time}からの開催となります。変更に伴う再申し込みは不要です。"
        packing = f"ご持参いただくものは{thing}です。持参が難しい場合に限り、当日受付でその旨をお伝え願います。"
    else:
        venue = f"{reason}に伴い、当初予定していた{site}を使用できなくなりました。会場は{backup}へ変更となります。"
        date = f"当初の{old}から{day}へ日程を変更し、開始時刻は{time}です。変更前の情報でお申し込みの方も、改めて登録する必要はありません。"
        packing = f"当日は{thing}をご持参ください。用意できない場合に限り、受付で担当者にお申し出ください。"
    for prompt, answer, wrong, note, source in (
        (f"{event}はどこで行いますか。", backup, place_wrong, "변경 전의 장소와 최종 장소를 구분합니다.", intro + venue),
        (f"{event}は何曜日ですか。", day, day_wrong, "기존 요일 대신 최종 요일을 답합니다.", intro + date),
        (f"{event}に何を持って来ますか。", thing, things, "지참을 요청하는 문장의 목적어를 찾습니다.", intro + packing),
    ):
        yield "short", question(prompt, answer, wrong, f"{note} 정답 근거: {answer}", source)
    medium = intro + venue + "\n\n" + date + packing
    if not easy:
        medium += f"\n\n今回の{event}では、{method}。ねらいは、{purpose}ことにあります。ただし、{limit}。検討の際には、この点を忘れないでください。"
    yield "medium", question(f"{event}の開始時刻はいつですか。", time, time_wrong, f"최종 안내의 시작 시각은 {time}입니다.", medium)
    yield "medium", question(f"{event}の持ち物は何ですか。", thing, things, f"안내의 지참물은 {thing}입니다.", medium)
    yield "medium", question(f"{event}ではどの会場へ行きますか。", backup, place_wrong, f"최종 장소는 {backup}입니다.", medium)
    if not easy:
        yield "medium", question(f"{event}では何を目指していますか。", purpose, [other["purpose"], other["method"], "準備をすべて参加者に任せる"],
                                 f"ねらい 다음이 직접적인 목표입니다. {purpose}。", medium)
    long_text = (f"{event}の実施に向け、運営側は最初、当日参加した人数を評価に使うつもりだった。"
                 f"しかし、人数が増えたからといって、参加者に必要なことが伝わったとは限らない。そこで、{method}ことにした。"
                 f"\n\nこの方法には、{purpose}というねらいがある。単に印象を聞くだけでは、どの要素が結果に影響したのかが見えにくい。"
                 f"一方で、{limit}。観察できた範囲と、まだ判断できない部分を分けて記録しなければ、数字が一人歩きしてしまう。"
                 "\n\n企画の評価に使う記録は、成功を示すためだけの資料ではない。どの条件で得られた結果なのかを明らかにしておけば、"
                 "次に同じ企画を行う人が、方法を続けるか変更するかを考える助けになる。運営者は、その判断に必要な情報を次の担当者に手渡したいと考えている。")
    if level == "N1":
        long_text = (f"{event}の記録を引き継いだとき、私が初めに確認したのは、前回の成果がどう定義されていたかということだった。"
                     f"参加人数は公表されていたが、それだけでは{purpose}という目的に照らして結果を評価できない。"
                     f"そこで次回は、{method}ことにした。測りやすい数値につられて調査の目的を変えてしまわないためである。"
                     f"\n\nこの変更で、以前は見えなかった事柄も検討できるようになる。一方で、{limit}。こうした制約は、報告書の末尾に形式的に添えるだけでは伝わらない。"
                     "何について結論を出せるかを示す箇所で、その結論をどの条件まで適用できるかも合わせて書くべきだ。"
                     "\n\n数字を受け取る側も、昨年より増えたかどうかだけを問うのであれば、記録を十分に活かせない。"
                     "得られた結果と未確認の範囲を分けて引き継ぐことによって、次の担当者は、何を直し、何をそのまま用いるかを判断できる。")
    yield "long", question(f"{event}で採用された方法は何ですか。", method,
                           [other["method"], "参加した人数だけを数える", "当日の印象だけを聞く"], f"そこで 뒤에 실제 채택한 방법이 나옵니다. {method}。", long_text)
    yield "long", question(f"筆者は{event}の結果について、どのような注意が要ると考えていますか。", limit,
                           [other["limit"], "参加者が多ければ条件の違いは無視できる", "記録さえあればどの状況でも同じ結果が出る"], f"一方で 뒤에 해석상 한계가 제시됩니다. {limit}。", long_text)
    yield "theme", question(f"{event}を例に筆者が最も伝えたいことは何ですか。",
                            "結果を得た条件と未確認の範囲を記録し、次の判断に役立てる。",
                            ["参加人数だけで事業の価値を判断する。", "失敗した記録は後の担当者に見せない。", "企画が変わっても同じ基準を例外なく使う。"],
                            "마지막 문단에서 기록의 목적을 다음 담당자의 판단에 필요한 근거를 전달하는 것으로 밝힙니다.", long_text)
    compare = (f"Ａ　{event}では{method}方法がよい。{purpose}ことが目的だからである。比較の条件を事前に記録しておけば、結果が変わったときに原因を調べやすい。"
               f"\n\nＢ　{event}の結果は参考になるが、{limit}。評価を確定する前に、元の条件を明記した上で別の条件でも調べ直す必要がある。")
    yield "compare", question(f"{event}について、ＡとＢに共通する考えは何ですか。", "調査した条件を記録に残す。",
                              ["観察の条件を参加者ごとに変える。", "別の条件での調査は不要である。", "人数のみを結果として公表する。"],
                              "A와 B 모두 조사한 조건을 기록하자는 입장이며, B는 다른 조건에서의 추가 조사도 제안합니다.", compare)
    slots = [(day, time, "要予約"), (day, late, "予約不要"), (old, time, "予約不要"), (old, late, "要予約")]
    RNG.shuffle(slots)
    listing = event + "　参加枠\n" + "\n".join(
        f"{label}　{when} {hour}　{reservation}" for label, (when, hour, reservation) in zip("ＡＢＣＤ", slots))
    label = "ＡＢＣＤ"[slots.index((day, late, "予約不要"))]
    yield "search", question(f"{day}の{late}に予約なしで{event}に参加できます。どの枠を選びますか。", label,
                             [item for item in "ＡＢＣＤ" if item != label], f"{day}・{late}・예약 불필요가 모두 해당되는 것은 {label}입니다.", listing)
    a1 = {
        "N5": f"男：{event}の会場は{site}ですか。／女：そこではありません。{backup}に行ってください。",
        "N4": f"男：{event}で{site}へ行くところです。／女：場所が変わりましたよ。{backup}で会いましょう。",
        "N3": f"女：{event}は{site}でしたよね。／男：その案内は古いです。{reason}のため、{backup}へ変更になりました。",
        "N2": f"男：{event}は当初の{site}に行けばよいでしょうか。／女：{reason}で使えなくなりました。お手数ですが、{backup}までお越しください。",
        "N1": f"女：{event}の会場の件、{site}だと伺っておりますが。／男：その予定でしたが、{reason}を受けて変更しました。{backup}へのご案内をお願いします。",
    }[level]
    a2 = f"女：{event}の準備物についてです。{packing}資料と飲み物はこちらで用意します。／男：分かりました。"
    for frame, correct, wrong, sound in (
        (f"{event}に出る人はどこへ行きますか。", backup, place_wrong, a1),
        (f"{event}に出る人は何を持ってきますか。", thing, things, a2),
    ):
        yield "task", question(frame, correct, wrong, f"기존 계획이나 제공되는 물건과 달리 실제 해야 할 행동은 {correct}입니다.", sound)
    for prompt, answer, wrong, sound in (
        (f"{event}は何曜日に変わりましたか。", day, day_wrong, intro + date),
        (f"{event}は結局何時に始まりますか。", time, time_wrong,
         f"女：{event}は{late}からですね。／男：それは二回目です。最初の回は{time}からです。最初の回に来てください。"),
        (f"{event}で会場を変えた理由は何ですか。", reason, reason_wrong,
         f"男：{event}、人が多いから会場を変えたんですか。／女：人数は同じですよ。{venue}実際の理由は{reason}です。"),
    ):
        yield "point", question(prompt, answer, wrong, f"질문에 맞는 정보를 듣습니다. 실제 답은 {answer}입니다.", sound)
    speech = (f"{event}の話です。最初は参加人数を増やすことばかり考えていました。ただ、今回重視しているのは、"
              f"{purpose}ことです。そのために、{method}ことにしました。{limit}という点には注意が必要ですが、まずはこの目的に集中します。")
    yield "summary-listen", question(f"{event}について、話し手が最も重視しているのは何ですか。", purpose,
                                      [other["purpose"], "参加者の人数を増やす", "会場の設備を更新する"],
                                      f"今回重視しているのは 다음에서 강조점 {purpose}를 확인합니다.", speech)
    yield "summary-listen", question(f"{event}の報告について、話し手は何を伝えたいのですか。", limit,
                                      [other["limit"], "参加者の反応が分からなくても結論を出してよい", "別の企画の結果を代用できる"],
                                      f"화자가 보고서에도 명시하자는 해석상의 제약은 {limit}입니다.",
                                      f"{event}では、{method}ことにしました。比較するには役立ちますが、ここからすべてを判断できるわけではありません。{limit}。その点を報告書でも明記しておきたいと思います。")
    yield "utterance", question(f"{event}の会場へ行きたいですが、道が分かりません。係の人に何と言いますか。",
                                 f"{backup}へはどう行けばいいですか。",
                                 [f"{backup}には行きません。", f"{backup}から来たんですか。"],
                                 "목적지까지 가는 길을 묻는 ～へはどう行けばいいですか가 적절합니다.")
    yield "utterance", question(f"{event}の受付で、持ってきた{thing}を置く場所を聞きたいです。何と言いますか。",
                                 f"{thing}はどこに置けばいいですか。",
                                 [f"{thing}はいつ買いましたか。", f"{thing}を持って帰りました。"],
                                 "어디에 두어야 할지 묻는 표현인 ～はどこに置けばいいですか를 고릅니다.")
    if advanced:
        quick = [
            (f"{event}の案内、{day}に変更した旨をお伝えいただけますか。", f"承知しました。{day}に変更になったと伝えておきます。", ["おかげさまで、読み終えたそうです。", "はい、そちらには伺わなかったそうです。"]),
            (f"{site}の入口が使えないという件、ご存じでしたか。", "いいえ、今初めて聞きました。", ["では、代金はもう受け取りました。", "お待ちしていませんでしたから。"]),
            (f"念のため、{event}の参加者に{thing}のことをもう一度お知らせしましょうか。", "そうしてもらえると助かります。", ["いいえ、先ほど持ち帰られたそうです。", "はい、道が混みやすいそうです。"]),
            (f"{event}は{time}からと伺っていましたが、変更はありませんか。", f"ええ、予定どおり{time}からです。", ["時間をお貸ししますよ。", "ええ、初めて参加したんですね。"]),
        ]
    else:
        quick = [
            (f"{event}は何曜日ですか。", f"{day}です。", [f"{time}です。", f"{backup}です。"]),
            (f"{backup}はどこですか。", "駅のとなりです。", ["明日は休みです。", f"{time}に始まります。"]),
            (f"{event}に{thing}を持っていきますか。", f"はい、{thing}を持っていきます。", ["いいえ、駅の前です。", f"ええ、{day}になりました。"]),
            (f"{event}にはもう申し込みましたか。", "いいえ、これから申し込みます。", ["はい、駅の前にあります。", "いいえ、雨は降りません。"]),
        ]
    for audio, answer, wrong in quick:
        yield "quick", question("質問や発話に合う返事を選びます。", answer, wrong, f"발화가 요구하는 정보나 요청에 자연스럽게 답합니다. {answer}", audio)
    integrated = (f"女：{event}にはＡ、Ｂ、Ｃ、Ｄの枠があります。Ａは{old}、Ｂは{day}の{time}です。"
                  f"／男：{day}の{late}で、予約がいらない枠はありますか。"
                  f"／女：ＣとＤは{day}の{late}です。Ｃは自由に入れますが、Ｄは先に予約が必要です。")
    yield "integrated", question(f"{event}で、男の人はどの枠を選びますか。", "Ｃ", ["Ａ", "Ｂ", "Ｄ"],
                                 f"{day}·{late}·예약 불필요 세 조건을 모두 충족하는 것은 C입니다.", integrated)
    integrated2 = (f"男：{event}に出す資料は、土曜日までに用意できて、印刷できるものが必要です。写真も付けたいです。"
                   f"／女：{event}の資料Ａは土曜までに用意できますが、写真がありません。Ｂは全条件を満たします。Ｃは印刷できません。Ｄは日曜に届きます。")
    yield "integrated", question(f"{event}で使える資料はどれですか。", "Ｂ", ["Ａ", "Ｃ", "Ｄ"],
                                 "토요일까지 준비·인쇄 가능·사진 포함을 모두 만족하는 것은 B입니다.", integrated2)


def grammar_questions(level, data, patterns):
    event, site, backup, thing, reason, _, purpose, limit, day, *_ = data.values()
    for _, prompt, correct, *rest in patterns:
        yield "form", question(prompt.format(**data), correct, rest[:3], rest[3])
    orders = (
        (f"{event}は、＿＿ ＿＿ ★ ＿＿。", ["駅の", "近くに", "ある会場で", "行います"]),
        (f"{event}で使う＿＿ ＿＿ ★ ＿＿。", [thing + "を", "持って", "来て", "ください"]),
    ) if level in {"N5", "N4"} else (
        (f"{event}の参加者には、＿＿ ＿＿ ★ ＿＿。", ["会場が", "変わった", "ことを", "知らせます"]),
        (f"{event}には、＿＿ ＿＿ ★ ＿＿。", [thing + "を", "家に", "置いた", "まま来てしまった"]),
        (f"{event}では、＿＿ ＿＿ ★ ＿＿。", [f"{site}に", "来ることが", "できない方に", "別の会場を案内する"]),
    )
    for prompt, parts in orders:
        yield "order", question(prompt, parts[2], [parts[0], parts[1], parts[3]],
                                "올바른 배열은 " + " → ".join(parts) + "입니다.")
    texts = [(
        f"{event}は{site}で行う予定でした。【１】、{reason}で使えません。新しい場所は{backup}です。",
        "でも", ["たとえば", "つまり", "さらに"], "예정과 달리 사용할 수 없다는 전환이므로 でも입니다."),
        (f"{event}は{day}に行います。【１】、雨なら中止します。朝までに会場へ電話で確認してください。",
         "ただし", ["そのため", "それから", "たとえば"], "기본 일정을 제시한 뒤 예외 조건을 덧붙이므로 ただし입니다."),
    ] if level in {"N5", "N4"} else [
        (f"{event}の結果を解釈するときは、{limit}。【１】、今回の結果が無意味だということではない。調査した条件で何が分かったかをまず明確にしよう。",
         "もっとも", ["したがって", "たとえば", "同様に"], "앞에서 한계를 인정한 뒤 그 의미를 제한하는 보충에는 もっとも가 맞습니다."),
        (f"{site}が使えなくなった。【１】、{event}を{backup}で実施することにした。参加者には今日中に連絡する。",
         "そこで", ["すなわち", "それでもなお", "たとえば"], "문제가 발생해 대안을 선택했다는 흐름이므로 そこで입니다."),
        (f"{event}の評価では、{purpose}ことに重点を置いた。【１】、参加者の人数そのものは評価の基準にしなかった。",
         "そのため", ["それにもかかわらず", "たとえば", "ところが"], "앞의 방침에 따른 결과를 나타내는 そのため입니다."),
    ]
    for text, answer, wrong, note in texts:
        yield "text", question(f"{event}について、【１】に入るものはどれですか。", answer, wrong, note, text)


def paraphrases(level, scenarios):
    pairs = [row[1:] for row in rows("paraphrases.txt") if row[0] == level]
    for index, (term, meaning, note) in enumerate(pairs):
        candidates = [other[1] for other in pairs if other[0] != term]
        for offset in range(5):
            event, place = scenarios[(offset * 8 + index) % len(scenarios)][:2]
            frames = (f"「{term}」と近い意味のものはどれですか。",
                      f"{event}のメモに「{term}」とある。意味が最も近いものはどれですか。",
                      f"{place}で聞いた「{term}」を言い換えるとどうなりますか。",
                      f"説明の「{term}」はどういう意味ですか。",
                      f"{event}の話で出た「{term}」に一番近い表現を選びます。")
            yield question(frames[offset], meaning, RNG.sample(candidates, 3), note)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--extract-lexicon", type=Path, help="Japanese data directory in Lingua Arena")
    args = parser.parse_args()
    lexicon_path = ROOT / "lexicon.json"
    if args.extract_lexicon:
        lexicon = read_lexicon(args.extract_lexicon)
        lexicon_path.write_text(json.dumps(lexicon, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    else:
        lexicon = json.loads(lexicon_path.read_text(encoding="utf-8"))
    scenarios = rows("scenarios.txt")
    sample = defaultdict(list)
    for level, kind, prompt, answer, a, b, c, note, *source in rows("bank.txt"):
        sample[level, kind].append(question(prompt, answer, [o for o in (a,b,c) if o], note,
                                            source[0].replace("\\n", "\n") if source else ""))
    target = ROOT / "practice"
    target.mkdir(exist_ok=True)
    manifest = {}
    for level, groups in BLUEPRINT.items():
        pool = defaultdict(list)
        for kind, item in vocab_questions(level, lexicon):
            pool[kind].append(item)
        pool["paraphrase"].extend(paraphrases(level, scenarios))
        if level == "N2":
            pool["formation"].extend(word_formation())
        patterns = [row for row in rows("grammar-patterns.txt") if row[0] == level]
        for i, row in enumerate(scenarios):
            schedule = i + (5 - int(level[1])) * 3
            data = context(schedule, row)
            other = context(schedule + 13, scenarios[(i + 13) % len(scenarios)])
            for kind, item in (*contextual_questions(level, data, other, schedule), *grammar_questions(level, data, patterns)):
                pool[kind].append(item)
        manifest[level] = {}
        for kinds, quantities in zip(AREAS, groups):
            for kind, count in zip(kinds, quantities):
                if not count:
                    continue
                original = sample[level, kind]
                seen = {(q["prompt"], q["source"]) for q in original}
                candidates = pool[kind]
                RNG.shuffle(candidates)
                items = original.copy()
                for item in candidates:
                    if len(items) == count * 10:
                        break
                    signature = item["prompt"], item["source"]
                    if signature not in seen:
                        seen.add(signature)
                        items.append(item)
                assert len(items) == count * 10, (level, kind, len(items), count * 10)
                for item in items:
                    RNG.shuffle(item["options"])
                manifest[level][kind] = len(items)
                content = ",\n".join(json.dumps(q, ensure_ascii=False, separators=(",", ":")) for q in items)
                (target / f"{level}-{kind}.json").write_text("[\n" + content + "\n]\n", encoding="utf-8")
        totals = [sum(manifest[level].get(kind, 0) for kind in area) for area in AREAS]
        print(level, totals, sum(totals))
    (ROOT / "counts.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
