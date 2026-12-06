"""Build ten exam-equivalents of practice for each HSK 3.0 level."""

import json
from collections import defaultdict

from build import ROOT, RNG, rows, mc, response, decoys

LEVELS = ("1", "2", "3", "4", "5", "6", "7-9")
TARGETS = {
    "1": {"listening": {"picture":50,"reply":50,"dialogue-picture":50,"dialogue":50},
          "reading":{"picture":50,"match":50,"fill":50,"comprehension":50}},
    "2": {"listening":{"picture":50,"dialogue":100,"long-dialogue":100},
          "reading":{"picture":50,"fill":50,"match":100,"comprehension":50},
          "writing":{"characters":50,"fill-characters":50}},
    "3": {"listening":{"picture":100,"dialogue":100,"monologue":100},
          "reading":{"match":100,"fill":100,"comprehension":100},
          "writing":{"fill-characters":50,"picture-sentence":50},
          "speaking":{"repeat":80,"describe":50,"answer":20}},
    "4": {"listening":{"dialogue":140,"monologue":180},
          "reading":{"fill":100,"comprehension":150,"insert":70},
          "writing":{"picture-sentence":50,"short-essay":10},
          "speaking":{"retell":20,"describe":10,"answer":20}},
    "5": {"listening":{"dialogue":190,"monologue":160},
          "reading":{"fill":100,"ordering":100,"comprehension":150},
          "writing":{"picture-story":10,"essay":10},
          "speaking":{"retell":20,"describe":10,"answer":20}},
    "6": {"listening":{"dialogue":80,"monologue":200,"interview":120},
          "reading":{"fill":100,"insert":100,"comprehension":200},
          "writing":{"practical":10,"essay":10},
          "speaking":{"retell":20,"describe":10,"answer":20}},
    "7-9": {"listening":{"dialogue":100,"monologue":90,"interview":150,"listen-short":60},
            "reading":{"fill":30,"comprehension":180,"insert":50,"read-short":140},
            "writing":{"chart":10,"essay":10},
            "speaking":{"read-speak":10,"listen-answer":30,"answer":10},
            "translation":{"written-translation":20,"oral-translation":20}},
}
NUM = "一二三四五六七八九"
HOURS = ("上午八点","上午九点","上午十点","上午十一点","中午十二点") + tuple(f"下午{hour}点" for hour in NUM[:5])
OBJECTS = (
    ("苹果","píngguǒ","个","🍎"), ("香蕉","xiāngjiāo","根","🍌"),
    ("梨","lí","个","🍐"), ("西瓜","xīguā","个","🍉"),
    ("橙子","chéngzi","个","🍊"), ("鸡蛋","jīdàn","个","🥚"),
    ("书","shū","本","📕"), ("铅笔","qiānbǐ","支","✏️"),
    ("雨伞","yǔsǎn","把","☂️"), ("帽子","màozi","顶","🧢"),
    ("球","qiú","个","⚽"), ("自行车","zìxíngchē","辆","🚲"),
    ("汽车","qìchē","辆","🚗"), ("花","huā","朵","🌷"),
    ("钥匙","yàoshi","把","🔑"), ("手机","shǒujī","部","📱"),
    ("杯子","bēizi","个","🥤"), ("背包","bēibāo","个","🎒"),
    ("瓶子","píngzi","个","🫙"), ("相机","xiàngjī","台","📷"),
    ("钟","zhōng","个","🕰️"), ("信","xìn","封","✉️"),
    ("桌子","zhuōzi","张","🪑"), ("箱子","xiāngzi","个","📦"),
    ("地图","dìtú","张","🗺️"), ("风筝","fēngzheng","个","🪁"),
    ("蛋糕","dàngāo","个","🎂"), ("面包","miànbāo","块","🍞"),
    ("西红柿","xīhóngshì","个","🍅"), ("冰淇淋","bīngqílín","个","🍦"),
    ("书包","shūbāo","个","🎒"), ("手表","shǒubiǎo","只","⌚"),
    ("眼镜","yǎnjìng","副","👓"), ("篮球","lánqiú","个","🏀"),
    ("电影票","diànyǐngpiào","张","🎟️"), ("报纸","bàozhǐ","份","📰"),
    ("毛巾","máojīn","条","🏊"), ("手套","shǒutào","副","🧤"),
    ("衣服","yīfu","件","👚"), ("鞋","xié","双","👟"),
    ("火车","huǒchē","辆","🚆"), ("飞机","fēijī","架","✈️"),
    ("船","chuán","条","🚢"), ("吉他","jítā","把","🎸"),
    ("电脑","diànnǎo","台","💻"), ("橡皮","xiàngpí","块","🧽"),
    ("盒子","hézi","个","📦"), ("梳子","shūzi","把","🪮"),
    ("灯","dēng","盏","💡"), ("茶杯","chábēi","个","☕"),
    ("叉子","chāzi","把","🍴"), ("米饭","mǐfàn","碗","🍚"),
    ("饺子","jiǎozi","盘","🥟"), ("葡萄","pútao","串","🍇"),
    ("太阳镜","tàiyángjìng","副","🕶️"), ("尺子","chǐzi","把","📏"),
    ("剪刀","jiǎndāo","把","✂️"), ("镜子","jìngzi","面","🪞"),
    ("椅子","yǐzi","把","🪑"), ("扫帚","sàozhou","把","🧹"),
)


def answer(q, correct, wrong, note, *, kind, area, source="", audio=(), images=None):
    return area, mc(kind,q,correct,wrong,note,source=source,audio=audio,images=images)


def spoken(kind, prompt, model, note, **options):
    return "speaking", response(kind,prompt,model,note,**options)


def known(value, *others, n=2):
    return decoys(value,*others,"九点","机场","星期一","公园",n=n)


def picture_bank(level):
    for i, (word, reading, classifier, icon) in enumerate(OBJECTS):
        if word in {"桌子","毛巾","橡皮"}:
            continue
        for quantity in range(1, 5):
            count = "两" if quantity == 2 else NUM[quantity-1]
            good = count + classifier + word
            next_count = quantity % 4 + 1
            alt_count = ("两" if next_count==2 else NUM[next_count-1])+classifier+word
            foil = next(o for o in OBJECTS[i+1:]+OBJECTS[:i] if o[3]!=icon and o[0] not in {"桌子","毛巾","橡皮"})
            far = count+foil[2]+foil[0]
            choices = {good:icon*quantity,alt_count:icon*next_count,far:foil[3]*quantity}
            clue=f"수량과 물건을 함께 확인하세요. 「{good}」에 해당합니다."
            text = f"这是{good}。" if level=="1" else f"桌边一共有{good}。" if level=="2" else f"我们一开始只拍了一张照片，后来又拍了{good}。"
            if level=="3":
                text=f"你一共准备了多少？／我已经准备了{good}。这次不用再添了。"
            yield answer("请选择与录音相符的图示。",good,[alt_count,far],clue,kind="picture",area="listening",audio=text.split("／"),images=choices)
            if level=="1":
                yield answer("请选择与对话相符的图示。",good,[alt_count,far],clue,kind="dialogue-picture",area="listening",
                             audio=[f"你们一共带了多少{word}？",f"我们带了{good}。"],images=choices)
            yield answer("请选择与句子相符的图示。",good,[alt_count,far],clue,kind="picture",area="reading",
                         source=f"请帮我数一数，这里有{good}。",images=choices)
        if level=="2":
            yield "writing", response("characters",f"请根据拼音写汉字：{reading}",word,f"{reading}의 한자 표기는 {word}입니다.",exact=True)
        if level in ("2","3"):
            yield "writing", response("fill-characters",f"请在横线上写汉字：他们把＿＿（{reading}）带来了。",word,
                                      f"목적어 위치에 {reading}에 해당하는 {word}를 씁니다.",exact=True)
        if level in ("3","4"):
            source = f"活动结束以后，记得把{word}收好。" if level=="4" else f"这是我今天带来的{word}。"
            yield "writing", response("picture-sentence",f"请看图，并用“{word}”写一句话。",source,
                                      "그림의 물건과 관련 있는 행동을 써서 문장을 완성하세요.",images=[icon])
        if level=="3":
            yield spoken("describe",f"请说说图里的东西是什么、平时怎么用。",f"图里有一{classifier}{word}。我平时也见过这样的{word}，它在生活中很常见。",
                         "대상과 수량을 밝히고, 어디서 보거나 어떻게 사용하는지 말하세요.",images=[icon],source=f"提示：{reading}")


def basic_bank(level, cards):
    for i,(person,old,place,first,time,item,pinyin,icon,reason,action) in enumerate(cards):
        nearby = cards[(i+11)%len(cards)]
        # Two departures are represented by explicit, distinct clock times.
        clock=HOURS[i%len(HOURS)]
        other_clock=HOURS[(i+5)%len(HOURS)]
        details = (
            (f"{person}最后去了哪里？",place,known(place,old,nearby[2]), [f"{person}现在还在{old}吗？",f"不，他已经去了{place}。"]),
            (f"他们几点见面？",time,known(time,first,nearby[4]), [f"我们{first}见，好吗？",f"{first}我没空。{time}可以。"]),
            (f"{person}忘了带什么？",item,known(item,nearby[5],"鞋","杯子"), [f"你买到东西了吗？",f"还没有，我把{item}忘在家里了，得先回去拿。"]),
            (f"{person}为什么改了计划？",reason,known(reason,nearby[8],"他不想出门","他没有钱"), [f"你不是说要{first}去吗？",f"原来是这样想的。不过{reason}，所以我改了计划。"]),
            (f"{person}准备做什么？",action,known(action,nearby[9],"去银行","看电视"), [f"{person}，你现在有空吗？",f"等一下，我先去{place}。我打算在那里{action}。"]),
        )
        for j,(q,correct,wrong,lines) in enumerate(details):
            note=f"들어야 할 핵심은 「{correct}」입니다. 마지막 발화의 확정 정보를 확인하세요."
            if level=="1":
                listening_lines=lines
            elif level=="2":
                listening_lines=[lines[0],f"是这样的，{lines[-1]}"]
            else:
                listening_lines=[f"我想再核对一下。{lines[0]}",f"别按之前的消息了。{lines[-1]}"]
            yield answer(q,correct,wrong,note,kind="dialogue",area="listening",audio=listening_lines)
            branch=(f"那我{clock}可以找你吗？",f"我{clock}之前会一直在那儿，之后请给我发消息。")
            if level=="2":
                yield answer(q,correct,wrong,note,kind="long-dialogue",area="listening",audio=[*lines,*branch])
            if level=="3":
                sound=(f"昨天，{person}发来一条语音。他是这样说的：「{lines[-1]}」"
                       f"如果还不清楚，可以直接问{person}。")
                yield answer(q,correct,wrong,note,kind="monologue",area="listening",audio=[sound])
            read_text = (f"{person}发来的消息：{lines[-1]}" if level=="1" else
                         f"{person}留了一张纸条：{lines[-1]} 请按这个安排，不用再等我的电话。" if level=="2" else
                         f"{person}在群里重新发了一条消息：「{lines[-1]}」\n过了一会儿，有人问这条消息是不是最终安排。他回复说大家可以照着做，不必再等另一个通知。")
            yield answer(q,correct,wrong,f"근거는 이 글에 직접 제시된 「{correct}」입니다.",kind="comprehension",area="reading",source=read_text)
        exchanges = (
            (f"你在哪儿等我？",f"我在{place}等你。",["我姓周。","我很累。"],"哪儿는 장소를 묻습니다."),
            (f"什么时候见{person}？",f"{clock}见。",["在楼下站着。","我不喜欢这本书。"],"什么时候는 시각을 묻습니다."),
            (f"桌上有谁的{item}？",f"那是{person}的。",["在十点半。","我明天不喝咖啡。"],"谁的는 소유자를 묻습니다."),
            (f"{person}今天想做什么？",f"他想{action}。",["那边三个人。","放在左边。"],"做什么는 할 일을 묻습니다."),
            (f"可以在{place}等我吗？",f"可以，我{other_clock}到。",["我比他大三岁。","那是红色的。"],"可以…吗는 가능 여부나 요청을 표현합니다."),
        )
        for q,correct,wrong,note in exchanges:
            yield answer("听问题，选择合适的回答。",correct,wrong,note,kind="reply",area="listening",audio=[q])
            yield answer("请选择与上句搭配的答句。",correct,wrong,note,kind="match",area="reading",source=q)
        cloze = (
            (f"我想去{place}，＿＿今天那里不开门。","但",["从","比"],"원하는 행동과 실제 상황이 대조되므로 但입니다."),
            (f"{person}＿＿去过{old}，今天是第一次。","没",["又","最"],"경험 过의 부정은 没…过입니다."),
            (f"请把{item}带＿＿，我们都在这里等你。","来",["次","得"],"화자가 있는 쪽으로 오는 방향은 来입니다."),
            (f"＿＿{reason}，所以我们改了计划。","因为",["如果","虽然"],"因为…所以는 원인과 결과를 나타냅니다."),
            (f"{person}回家＿＿，先把{item}放在桌上了。","以后",["一共","还是"],"돌아온 뒤의 행동이므로 以后가 들어갑니다."),
        )
        for source,correct,wrong,note in cloze:
            yield answer("请选择填空的词语。",correct,wrong,note,kind="fill",area="reading",source=source)
        for sent in (f"{person}{time}以后才有空，请别来得太早。",f"请带好{item}，然后在{place}门口等我。",f"我昨天没有去{old}，今天准备去{place}。"):
            yield spoken("repeat","请听一句话，再准确地说一遍。",sent,"원문과 같은 단어와 순서로 말했는지 확인하세요.",audio=[sent])
        yield spoken("answer",f"你愿意去{place}和朋友见面吗？见面以后你们会做什么？",
                     f"我愿意去{place}见朋友。我们可以一起{action}，时间够的话，还能聊聊这一周的事。",
                     "선택을 먼저 밝히고, 함께 할 행동과 이유를 덧붙이세요.")


def project_text(level, topic, issue, change, observation, limit, next_step):
    if level == "4":
        return f"我们最近调查了{topic}。原来，{issue}。工作人员想了一个办法，就是{change}。试了几个星期以后，发现{observation}。不过，{limit}。所以他们还想{next_step}。"
    if level == "5":
        return (f"{topic}成为社区会议的一项议题，起因是{issue}。会上有人希望马上解决，也有人主张先在小范围内观察。"
                f"最后采用的办法是{change}。\n\n试点结束后，工作人员记录到{observation}。这说明有一些变化确实值得关注，不过{limit}。"
                f"因此负责人建议{next_step}。他们希望下一次公布结果时，大家既能了解变化，也能知道还有什么没弄清楚。")
    if level == "6":
        return (f"关于{topic}，最初引起讨论的并非投入多少，而是{issue}。为了解具体情况，相关人员先记录了现有做法，再试行一项变化：{change}。"
                f"\n\n初步记录显示，{observation}。然而，{limit}。如果忽略这一点，读者可能把局部结果当作普遍规律。"
                f"工作人员建议{next_step}。在资料充分之前，此次观察宜作为进一步调查的依据。")
    return (f"围绕{topic}，项目组需要回答的核心问题是如何应对这样的现状：{issue}。团队把试点与正式推广区分开来，"
            f"试点只执行一项措施，即{change}。\n\n报告中记录的直接变化是{observation}。对此，项目负责人提醒：{limit}。"
            f"倘若把观察范围的边界省去，读者很容易高估证据的适用性。\n\n报告提出的后续安排是{next_step}。"
            "这一步的用途是验证现有结论，不是把尚待证实的效果当作扩大项目的承诺。")


def advanced_bank(level, projects):
    for i,(topic,issue,change,observation,limit,next_step,term) in enumerate(projects):
        other = projects[(i+17)%len(projects)]
        alternate = projects[(i+38)%len(projects)]
        article = project_text(level,topic,issue,change,observation,limit,next_step)
        evidence = (
            ("最初是什么情况引起了讨论？",issue,1,"조사에 착수하기 전에 겪었던 문제입니다."),
            ("工作人员采用了什么办法？",change,2,"시범 운영에서 실제로 적용한 조치입니다."),
            ("试点期间记录到了什么结果？",observation,3,"실행 뒤에 관찰한 결과입니다."),
            ("报告在哪一点上保留了判断？",limit,4,"보고서에서 결론의 적용 범위를 제한한 내용입니다."),
            ("工作人员建议下一步做什么？",next_step,5,"앞으로 검증하겠다고 제안한 조치입니다."),
        )
        dialogues = [
            [f"我们为什么要讨论{topic}？",f"办公室收到的主要意见是：{issue}。"],
            [f"关于{topic}，听说办法已经定下来了。具体要怎么做？",f"现在确定的方案是{change}。其他方案暂时放在一边。"],
            [f"{topic}试行以后，你们实际看到什么变化？",f"目前记录的是{observation}。我们没有声称问题已经彻底解决。"],
            [f"{topic}的结果能不能直接应用到其他地方？",f"还要小心。毕竟{limit}。我们会先把这个限制写进报告。"],
            [f"{topic}的材料写完以后，还有什么计划？",f"下一步要{next_step}。等有了新资料，我们再决定怎么向公众解释。"],
        ]
        closing = (
            f"关于{topic}，请各位先了解下面的背景：{issue}。这正是我们启动观察的原因。",
            f"有人问{topic}到底采用了哪项措施。经过多轮讨论，我们先{change}。有些方案还在研究，暂时没有实施。",
            f"今天公布{topic}的初步进展。经过一段时间的观察，{observation}。这就是目前能够确认的实际变化。",
            f"不能只听到{topic}取得进展，就认为所有情况都已说明白。我们发现，{limit}。这点需要对读者说清楚。",
            f"关于{topic}，目前的资料先保留。接下来安排的工作是{next_step}。做完这一步，再考虑是否改动现在的办法。",
        )
        framing = {
            "4": ("你能再说一遍吗？","好，我把最重要的事再说明一下。","这是我从现场了解到的情况。"),
            "5": ("报告有一项细节还需要确认。","目前能确定的是这一点。","这次说明只谈已有的材料。"),
            "6": ("请把现有证据和推测分开说一下。","这里给出的是有记录可查的信息。","在作出进一步判断之前，需要先弄清下列事实。"),
            "7-9": ("这项说法的适用范围是什么？","我先回应与现有记录直接相关的问题。","下列说明旨在交代结论成立的条件。"),
        }[level]
        for j,(q,correct,k,note) in enumerate(evidence):
            wrong = [other[k],alternate[k],["现有情况不必再关注","调查结束后不采取措施","此前没有任何记录","所有条件完全相同","在各地立即推广"][j]]
            if level=="4":
                read_question=q
            else:
                read_question=f"根据关于{topic}的材料，{q}"
            exp=f"{note} 근거는 「{correct}」입니다."
            yield answer(read_question,correct,wrong,exp,kind="comprehension",area="reading",source=article)
            first,second=dialogues[j]
            yield answer(q,correct,wrong,exp,kind="dialogue",area="listening",audio=[first+framing[0],framing[1]+second])
            yield answer(q,correct,wrong,exp,kind="monologue",area="listening",audio=[framing[2]+closing[j]])
            interview=[f"欢迎收听。我们今天请负责人谈谈{topic}。为什么会有这项试点？",
                       f"起初我们关注的是{issue}。后来决定{change}。",
                       "试点做完以后，结果是不是已经很清楚了？",
                       f"只能确认{observation}。还需要注意的是，{limit}。",
                       "您认为报告发表以后还应该做什么？",
                       f"我们准备{next_step}。在更充分的资料出来以前，不宜作太宽泛的判断。"]
            if level=="7-9":
                interview.extend(("这份报告能直接作为拨款依据吗？","它可以说明试点的情况，但如果决定扩大投入，还需要比较新旧方案的成本及不同使用者的反馈。"))
            yield answer(q,correct,wrong,exp,kind="interview",area="listening",audio=interview)
            if level=="7-9" and j in (0,2,3,4):
                yield "reading", response("read-short",read_question,correct,
                        f"{note} 예시와 표현이 달라도 핵심 내용이 같으면 됩니다.",source=article)
                yield "listening", response("listen-short",q,correct,f"{note} 핵심 사실을 듣고 중국어로 짧게 적으세요.",audio=[closing[j]])
            if j in (1,3,4):
                yield spoken("listen-answer",q,correct,f"{note} 완전한 중국어 문장으로 답하세요.",audio=interview)
        inference = (f"从{topic}的材料中，最适合得出哪项判断？",
                     "当前观察有参考价值，仍需检验其适用范围。",
                     ["试点只要有一项结果，就应立即在其他地方照搬。","如果暂时不能推广，就不必保留现在的记录。","后续调查与这次发现的局限无关。"])
        yield answer(*inference,"글은 관찰된 성과를 인정하면서 한계와 추가 확인이 필요하다고 설명합니다.",
                     kind="comprehension",area="reading",source=article)
        for frame,correct,wrong,note in (
            (f"{issue}。＿＿，工作人员决定{change}。","因此",["尽管","况且","否则"],"因此는 문제에 대응한 결과를 잇습니다."),
            (f"{observation}，＿＿{limit}，需要进一步了解真实情况。","但是",["因此就能证明","换句话说一定","于是不用考虑"],"관찰 결과 뒤에 제한을 제시하므로 但是입니다."),
            (f"为了让读者了解{topic}的具体变化，工作人员先＿＿试点前的情况，再记录实施后的结果。","记录",["捐赠","耽误","阻拦"],"실행 전후를 비교하려면 먼저 실행 전 상황을 记录해야 합니다."),
            (f"在{topic}的报告中，作者把事实和推测分开写，以免读者将二者＿＿。","混淆",["运输","偿还","删除"],"사실과 추측을 혼동하지 않게 하려는 문맥이므로 混淆입니다."),
        ):
            yield answer("请选择最合适的词语或表达。",correct,wrong,note,kind="fill",area="reading",source=frame)
        for lead,missing,end,wrong,note in (
            (f"{event_intro(topic)}{issue}。",f"为了解决这个问题，决定{change}。",f"办法实施之后，{observation}。",
             [f"另一个团队研究了{other[0]}。","因此，从来没有人提出办法。","这里不再讨论任何变化。"],"빈칸은 제기한 문제와 관찰 결과를 연결하는 조치입니다."),
            (f"团队试行的方式是{change}。结果显示{observation}。",f"不过，{limit}。",f"由于这个限制，报告建议{next_step}。",
             [f"此前曾在其他地方{other[2]}。","目前的数据足以说明任何场所都有效。","不需要了解试点的具体条件。"],"뒤의 这个限制가 가리키는 한계가 빈칸에 들어갑니다."),
        ):
            yield answer("请选择适合填入横线的句子。",missing,wrong,note,kind="insert",area="reading",source=lead+"\n＿＿\n"+end)
        for variant,parts in enumerate((
            [f"关于{topic}，起初发现{issue}。",f"为解决刚才提到的问题，决定{change}。",f"措施实施之后，{observation}。",f"但还应注意，{limit}。",f"基于这一限制，下一步拟{next_step}。"],
            [f"讨论{topic}的试点时，主持人先介绍结果：{observation}。",f"紧接着有人提出异议，因为{limit}。","主持人请负责调查的人回答这个疑问。",f"负责人回应说，接下来会{next_step}。","会议随后决定将上述安排写进纪要。"],
        )):
            labels=list("ABCDE")
            RNG.shuffle(labels)
            opts=["—".join(labels[k] for k in p) for p in ((1,0,2,3,4),(0,2,1,3,4),(0,1,3,2,4))]
            correct="—".join(labels)
            listing="\n".join(f"{tag}　{line}" for tag,line in sorted(zip(labels,parts)))
            yield answer("请排列各段，组成连贯短文。",correct,opts,
                         "문단 사이의 지시어와 시간 순서를 확인하세요. 배열: "+correct,kind="ordering",area="reading",source=listing)
        yield spoken("retell","请听完材料，用自己的话说出事情的发展过程。",
                     f"材料谈的是{topic}。工作人员为解决问题，先{change}。观察到{observation}以后，他们仍提醒大家，{limit}。",
                     "배경, 조치, 관찰 결과와 남은 한계를 차례대로 말하세요.",audio=[article.replace("\n"," ")])
        yield spoken("answer",f"如果请你负责{topic}，你会优先解决什么？为什么？",
                     f"我会先解决这个问题：{issue}。比如，先{change}，然后用实际记录检验效果。这样就有依据决定是否继续。",
                     "우선순위를 밝히고, 근거와 실행 방법을 하나씩 포함하세요.")
        yield spoken("read-speak","看完这则项目说明，请向一位刚加入团队的同事介绍试点及它的限制。",
                     f"我们正在做{topic}的试点。主要措施是{change}。有了初步结果，不过{limit}。下一步要{next_step}。",
                     "새로 들어온 동료가 배경을 모른다고 가정하고, 조치와 한계를 풀어서 말하세요.",source=article)


def event_intro(topic):
    return f"关于{topic}，组织方收到了这样一项反馈："


NEW_STORIES = (
    (["🧳 🚉","📱 ❌","👮 🗣️","🧳 ✅"], "小陈乘火车到外地看朋友。下车时他接了一个电话，一不留神把行李箱留在座位旁。走出站以后才想起来，他马上回到服务台，说出车次、座位号和箱子的颜色。工作人员核实信息后，联系了列车上的同事。等箱子送回来时，小陈先检查了证件，再向工作人员道谢。他决定以后把重要东西放进随身背包里。"),
    (["🥛 🛒","🧾 🔍","📱 ☎️","🛒 🔄"], "李阿姨在超市买了几瓶牛奶。回到家打开袋子，她发现其中一瓶没有盖紧。她先找出收据，核对购买时间，接着打电话问能不能换货。服务台请她带着牛奶和收据来店里。到了以后，工作人员查看了瓶口，很快换了一瓶新的。李阿姨回家后告诉家人，遇到问题时先把事实说清楚，往往更容易解决。"),
    (["📚 📦","🚲 🌧️","🏫 🧻","📚 🧑‍🤝‍🧑"], "同学们提前把要交换的书装进纸箱，打算骑车送到学校。半路下了雨，雨水溅到纸箱底部，几本书的封面被打湿了。他们赶到教室后，没有急着把书放回箱子，而是用干纸巾擦去水，再把书分开放好。后来，同学们把干了的书摆到桌上，向来参加的人说明情况。交换会照常举行，大家还商量下次带一个能防水的箱子。"),
    (["🚌 ⏰","🚧 ↪️","🗺️ 🚶","🏛️ 🎫"], "周末，几个朋友坐公交车去看展览。快到终点时，司机告诉大家前面在修路，车要绕到另一条街。他们下车后查看地图，发现步行到展馆只需要十分钟。大家便沿着较宽的人行道走，在路口按指示过街。虽然比原计划晚到了一会儿，工作人员仍帮他们换了下一场的票。他们学会了出发前同时了解交通和入场规定。"),
    (["🍎 🛍️","🏠 🍎","🧺 🤝","🗒️ ✅"], "班里的志愿者为活动买了两袋苹果。回到学校才发现，本来报名的人比预计少，水果买得太多。他们先把没有碰过的苹果单独放好，问附近的助餐点愿不愿意接收。负责人确认水果完好后，带走了一袋。活动结束时，志愿者把实际人数写在记录里，准备下次按报名情况确定数量，尽量避免浪费。"),
)

PICTURE_SCENES = (
    ("🚏 ☔ 🚌","等车的人撑着雨伞站在公交站旁。公交车已经进站，有人准备先收伞再上车。"),
    ("📚 🧒 🧑‍🏫","老师在教孩子们怎样把借来的书放回正确的书架。有个孩子拿着书，正在看书架上的号码。"),
    ("🚲 🔧 🪛","两个人在检查自行车。其中一个扶住车身，另一个用工具调节车轮旁边的部件。"),
    ("🌳 💧 🧤","几位居民戴着手套给树苗浇水。他们把水分到不同的小桶里，再慢慢倒在树根附近。"),
    ("🏪 🍎 ⚖️","顾客在水果店里挑选苹果。店员把苹果放上秤，顾客抬头看着标价。"),
    ("🧳 🚆 🕰️","旅客带着箱子在站台等火车。有人看着时间，好像担心列车会晚到。"),
    ("🧑‍🍳 🍲 🥣","一群人在学习做汤。厨师先把材料放在桌上，再请参加者按步骤操作。"),
    ("🧱 🖼️ 📏","展厅里的工作人员在测量墙面。他们想先确定合适的高度，再把画挂上去。"),
    ("🏟️ 👟 🧃","几个人刚在运动场跑完步，到旁边喝水休息。有人低头重新系好了鞋带。"),
    ("🌊 🪧 🚶","游客在海边停下来阅读一块提示牌。一位游客转向身后的同伴，似乎在商量接下来走哪条路。"),
)


def essay_model(topic, issue, action, observation, limit, followup, minimum):
    paragraphs = [
        f"我认为{topic}的改进值得试行，但是否应当推广，必须根据经过检验的结果决定。首先要明确我们试图解决什么：{issue}。只有把这点写清楚，才有可能判断投入是否真的改善了服务。",
        f"一种可行的做法是{action}。已有记录表明，{observation}。这是继续调查的理由，因为它说明现有做法并非没有改变的余地。但是，这个变化只能说明特定条件下发生了什么，还不能代替对其他场所的观察。",
        f"有一个需要特别说明的限制：{limit}。如果忽略这点，只在总结时写一句项目效果良好，其他负责人就难以判断自己面对的是不是同一种问题。因此我建议{followup}，并将观察条件与结果一同公布。",
        "管理者还要同时关心两项事实：参加者觉得是否方便，以及没有参加的人为什么没有来。前者关系到当前使用体验，后者则可能暴露项目仍然没有解决的问题。把两种资料放在一起讨论，可以避免把积极参与者的感受当作所有人的意见。",
        "在资源有限的情况下，可以先为后续调查安排固定时段，保留原有服务，再确定何时作第一次比较。这样，如果试点没有取得预期结果，工作人员也能找到该调整的是执行办法、通知方式，还是最初选错了要处理的问题。",
        "有人担心额外的调查会拖慢工作。这种担心有道理，但也要考虑仓促推广会带来的返工。一个明确的复查期限能够限制调查的成本。与其一直等待完美的数据，不如确定哪些结果一旦出现就足以支持下一步行动。",
        "另一个办法是让两个条件相近的场所分阶段采用新方案。先实施的一方记录遇到的困难，后实施的一方核对这些困难是否也可能发生。这样做仍不能保证得到完全相同的结果，却能帮助我们判断哪些环节可以复制，哪些必须按当地情况处理。",
        "如果最终决定扩大范围，还应公开一个可以追问的联系人，并说明发现问题后如何重新审查方案。公众能够提出不同意见，工作人员也能在保留有效做法的同时改正失误。我赞成的推广，是有依据、有复查安排的推广。",
    ]
    ending = "总而言之，应先判断改进有没有解决原来的困难，再用范围更广的资料检验这个判断；如果条件尚不成熟，就应明确下一步要查什么。"
    chosen = []
    for paragraph in paragraphs:
        chosen.append(paragraph)
        if sum(len(x) for x in chosen) >= minimum + 35:
            break
    return "\n\n".join([*chosen, ending])


def production(level, projects):
    start = LEVELS.index(level) * 5
    for i, (scene, sample) in enumerate(PICTURE_SCENES):
        if level in ("4","5","6"):
            yield spoken("describe","请根据图示描述主要活动，并说明你认为接下来可能发生什么。",sample,
                         "예시로 관찰 내용을 점검한 뒤, 앞으로 일어날 일과 그 근거를 한 문장 더 말하세요.",images=[scene])
    if level=="5":
        for scene, sample in NEW_STORIES:
            yield "writing", response("picture-story","请按四格图示的顺序写一篇不少于100字的故事。",sample,
                                      "그림 단서를 순서대로 연결하고 사건의 해결 과정까지 쓰세요.",images=scene,minimum=100)
    for i,(topic,issue,action,observation,limit,followup,term) in enumerate(projects[start:start+20]):
        if level=="4":
            model=(f"上周我参加了一个关于{topic}的活动。工作人员先请大家说出在生活里遇到的困难。"
                   f"有人提到{issue}。听完以后，我们讨论了一个简单的办法：{action}。"
                   "活动结束时，我把自己记下的问题交给了工作人员。这次经历让我懂得，办法是否好用，要看实际使用的人遇到了什么困难。")
            yield "writing", response("short-essay",f"写一篇不少于80字的短文，记述一次与{topic}有关的活动。",model,
                                      "발생한 일, 자신이 한 행동, 배운 점을 차례대로 쓰세요.",minimum=80)
        if level in ("5","6","7-9"):
            minimum={"5":200,"6":300,"7-9":600}[level]
            yield "writing", response("essay",f"围绕{topic}写一篇不少于{minimum}字的文章。先表明你的立场，再讨论已有成效和可行的后续安排。",
                    essay_model(topic,issue,action,observation,limit,followup,minimum),
                    "입장을 제시하고, 어떤 근거가 충분한지와 어떤 조건을 추가로 검증할지 구분하세요.",minimum=minimum)
        if level=="6":
            model=(f"{topic}试点征求意见通知\n\n为了了解居民在日常生活里遇到的困难，社区拟于下周启动一项试点。"
                   f"本次试点将重点解决以下问题：{issue}。工作人员计划{action}，并在现场记录出现的变化。"
                   "请愿意参与的居民在周五下午五点前到社区服务台报名，留下可用的联系方式。"
                   f"活动结束后，我们将{followup}，并把结果公示在服务台。不能到场的居民也可以提交书面意见。"
                   "如果发现通知中有看不清楚的地方，请与值班人员联系，以便及时补充说明。")
            yield "writing", response("practical",f"请写一份关于{topic}试点的通知，不少于150字。说明目的、参与方式、截止时间及结果发布方式。",model,
                                      "공지가 필요한 이유, 대상, 마감, 연락 방법과 결과 게시 위치를 빠뜨리지 마세요.",minimum=150)
        if level=="7-9":
            values = [23+i, 35+i*2, 32+i*2, 40+i*3]
            chart=dict(title=f"{topic}的咨询人数",labels=["第一周","第二周","第三周","第四周"],values=values)
            model=(f"表格比较了{topic}试点开始后四周的咨询人数，分别为{values[0]}、{values[1]}、{values[2]}和{values[3]}人。"
                   f"第一周到第四周增加了{values[3]-values[0]}人，最后一周达到最高值。"
                   f"不过，人数并非连续增加：第三周比第二周少了{values[1]-values[2]}人，第四周才重新上升。"
                   "这提示我们应关注不同周次的实际条件。咨询总量无法说明来访者为什么咨询，也无法判断他们使用服务后是否满意。"
                   f"如果要解释数据背后的原因，后续可以{followup}，再把咨询记录与有关资料对照。")
            yield "writing", response("chart",f"分析{topic}的咨询数据。比较各周人数，说明整体趋势和一次例外，并指出还需怎样的资料。",model,
                                      "수치 변화와 그 원인에 대한 추정을 구분하세요.",chart=chart)


def allocation(original, candidates, target):
    signature=lambda q:(q["prompt"],q["source"],tuple(q["audio"]),
                        json.dumps(q.get("images"),ensure_ascii=False,sort_keys=True),
                        json.dumps(q.get("chart"),ensure_ascii=False,sort_keys=True))
    seen={signature(q) for q in original}
    items=original.copy()
    RNG.shuffle(candidates)
    for q in candidates:
        if len(items)==target:
            break
        key=signature(q)
        if key not in seen:
            seen.add(key)
            items.append(q)
    return items


def main():
    baseline=json.loads((ROOT/"bank.json").read_text(encoding="utf8"))
    projects=rows("projects.txt")+rows("expansion-projects.txt")
    cards=rows("everyday.txt")
    output=ROOT/"practice"
    output.mkdir(exist_ok=True)
    manifest={}
    for level in LEVELS:
        candidates=defaultdict(list)
        existing=defaultdict(list)
        for area, items in baseline[level].items():
            for q in items:
                existing[area,q["type"]].append(q)
        generators=[picture_bank(level)]
        if level in ("1","2","3"):
            generators.append(basic_bank(level,cards))
        else:
            rotated=projects[LEVELS.index(level)*7:]+projects[:LEVELS.index(level)*7]
            generators.extend((advanced_bank(level,rotated),production(level,projects)))
        for generator in generators:
            for area,q in generator:
                candidates[area,q["type"]].append(q)
        if level=="7-9":
            for i,(text,model) in enumerate(rows("expansion-translation.txt")):
                kind="written-translation" if i<15 else "oral-translation"
                q=response(kind,"다음 영어를 중국어로 번역하세요." if i<15 else "영어 음성을 듣고 중국어로 옮겨 말하세요.",
                    model,"원문의 시간, 조건, 원인과 결과를 유지하면서 자연스러운 중국어로 옮겼는지 점검하세요.",
                    source=text if i<15 else "",audio=() if i<15 else [text])
                candidates["translation",kind].append(q)
        by_type={}
        for area,targets in TARGETS[level].items():
            by_type[area]={}
            for kind,target in targets.items():
                items=allocation(existing[area,kind],candidates[area,kind],target)
                assert len(items)==target,(level,area,kind,len(items),target)
                by_type[area][kind]=items
        assert all(kind in by_type[area] for area,kind in existing if existing[area,kind])
        for area,types in by_type.items():
            for kind,items in types.items():
                path=output/f"{level}-{area}-{kind}.json"
                path.write_text("[\n"+",\n".join(json.dumps(q,ensure_ascii=False,separators=(",",":")) for q in items)+"\n]\n",encoding="utf8")
        manifest[level]={area:{kind:len(items) for kind,items in types.items()} for area,types in by_type.items()}
        print(level,{area:sum(types.values()) for area,types in manifest[level].items()})
    assert sum(sum(sum(types.values()) for types in areas.values()) for areas in manifest.values())==5150
    (ROOT/"counts.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
