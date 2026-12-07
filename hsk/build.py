"""Build the HSK 3.0 practice bank from the original scenario notes."""

import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
RNG = random.Random(3013)


def rows(name):
    return [line.split("|") for line in (ROOT / name).read_text(encoding="utf8").splitlines() if not line.startswith("#") and line]


def mc(kind, prompt, answer, wrong, note, *, source="", audio=(), images=None):
    options = [answer, *wrong]
    assert len(set(options)) == len(options), (prompt, options)
    RNG.shuffle(options)
    return dict(type=kind, prompt=prompt, source=source, audio=audio, options=options,
                answer=answer, note=note, images=images)


def response(kind, prompt, model, note, *, audio=(), images=(), source="", minimum=0, exact=False, chart=None):
    return dict(type=kind, prompt=prompt, model=model, exact=exact, note=note, audio=audio,
                source=source, images=images, minimum=minimum, chart=chart)


def decoys(answer, *options, n=3):
    return list(dict.fromkeys(option for option in options if option != answer))[:n]


def beginners(level, cards):
    listening, reading, writing = [], [], []
    n = int(level)
    for i in range(10):
        person, old, place, first, time, item, pinyin, icon, reason, action = cards[i + (n - 1) * 10]
        others = [cards[(i + (n - 1) * 10 + offset) % len(cards)] for offset in (4, 13, 19)]
        images = {row[5]: row[7] for row in [cards[i + (n - 1) * 10], *others]}
        distract = decoys(item, *(row[5] for row in others), n=2)
        where = decoys(place, old, "邮局", "饭店", "商店", n=2)
        when = decoys(time, first, "六点", "八点", "九点", n=2)
        dialogue = [f"你{first}去{old}吗？", f"不，{reason}。我们{time}在{place}见。"]
        if i < (2 if n == 1 else 3):
            sound = [item] if n == 1 else [f"你带了什么？", f"我带了{item}。"]
            good = f"들은 단어는 {item}（{pinyin}）입니다."
            listening.append(mc("picture", "请选择与听到的内容相符的图示。", item, distract, good, audio=sound, images=images))
        elif n == 1 and i < 4:
            listening.append(mc("reply", "请选择最合适的回答。", f"{time}见。", ["我姓周。","很好喝。"],
                                "几点는 시각을 묻습니다.", audio=[f"{person}，我们几点见？"]))
        elif n in (1, 3) and i < 6:
            if i == 4:
                dialog_picture = ["你买了什么水果？", "我买了三个苹果。"]
                answer, wrong, visual = "苹果", ["香蕉", "花"], {"苹果":"🍎","香蕉":"🍌","花":"💐"}
            else:
                dialog_picture = ["外面下雨了吗？", "下雨了，你出去要带伞。"]
                answer, wrong, visual = "雨伞", ["鞋", "书"], {"雨伞":"☂️","鞋":"👟","书":"📘"}
            if n == 1:
                listening.append(mc("dialogue-picture", "听对话，选择符合内容的图示。", answer, wrong,
                                    f"대화 끝에서 {answer}을(를) 언급합니다.", audio=dialog_picture, images=visual))
            else:
                listening.append(mc("dialogue", "他们约在哪里见面？", place, where, f"변경된 약속 장소는 {place}입니다.", audio=dialogue))
        elif n == 3:
            listening.append(mc("monologue", f"{person}为什么改时间？", reason, ["他找不到车票", "朋友决定取消活动"],
                                f"변경 이유는 「{reason}」입니다.", audio=[f"{person}原来打算{first}出门。可是{reason}，所以他把时间改到了{time}。地点没有变。"]))
        elif n == 2 and i >= 7:
            listening.append(mc("long-dialogue", "他们最后决定在哪儿见面？", place, where,
                f"동의하는 마지막 발화 「就在{place}见」에서 최종 장소를 확인하세요.",
                audio=[*dialogue, f"好，就在{place}见。我要带什么？", f"带上{item}就行。"]))
        elif i % 2:
            listening.append(mc("dialogue", "他们几点见面？", time, when, f"처음 제시된 {first}와 실제 시각 {time}을 구분합니다.", audio=dialogue))
        else:
            listening.append(mc("dialogue", "他们在哪儿见面？", place, where, f"두 번째 화자가 만날 곳을 {place}로 바꿉니다.", audio=dialogue))
        if n < 3 and i < 2:
            reading.append(mc("picture", "请选择与句子相符的图示。", item, distract,
                              f"문장 속의 {item}（{pinyin}）에 맞는 그림입니다.", source=f"{person}买了{item}。", images=images))
        elif i < (5 if n == 3 else 6):
            if (i % 2 == 0) or (n == 3 and i < 3):
                reading.append(mc("match", "请选择能接在这句话后面的回答。", f"在{place}。", ["还没吃饭。","这个八块钱。"],
                                  "在哪儿는 장소를 묻습니다.", source=f"{person}在哪儿等我们？"))
            else:
                reading.append(mc("fill", "请选择合适的词语。", "但是", ["因为","或者"],
                                  "사려고 하지만 돈을 두고 왔으므로 대조를 나타내는 但是입니다.", source=f"我想买{item}，＿＿我忘了带钱。"))
        else:
            src = f"{person}本来想{first}去{old}。可是{reason}，所以改成{time}去{place}。"
            if n == 3:
                src += f"他把新安排告诉了朋友，还提醒朋友带上{item}。他们决定到了以后先{action}。"
            reading.append(mc("comprehension", "根据这段话，他最后去哪儿？", place, where,
                              f"改成 다음에 최종 장소 {place}가 나옵니다.", source=src))
        if n == 1:
            continue
        if n == 2 or i < 5:
            if n == 2 and i < 5:
                writing.append(response("characters", f"请根据拼音写汉字：{pinyin}", item,
                                        f"{pinyin}의 표기는 {item}입니다.", exact=True))
            elif n == 2:
                writing.append(response("fill-characters", f"她去商店买了＿＿（{pinyin}）。请写出汉字。", item,
                                        f"빈칸의 병음 {pinyin}에 대응하는 한자는 {item}입니다.", exact=True))
            else:
                writing.append(response("fill-characters", f"{person}说，他已经把＿＿（{pinyin}）准备好了。", item,
                                        f"목적어 자리에 {pinyin}에 해당하는 {item}을 씁니다.", exact=True))
        else:
            writing.append(response("picture-sentence", f"请看图，并用“{item}”写一句话。", f"{person}把{item}放在桌子上了。",
                                    "제시어를 넣고 그림의 물건이 어떻게 쓰이는지 완전한 문장으로 나타내세요.", images=[icon]))
    result = dict(listening=listening, reading=reading)
    if writing:
        result["writing"] = writing
    return result


STORIES = [
    ("🌧️ 🚲 🏠", "🧰 👩‍🔧", "🚲 ✅", "☀️ 🚲 🌳"),
    ("🏞️ 🥤", "🧤 🗑️", "♻️ 📦", "🏞️ ✨"),
    ("📚 📦", "🏫 🧑‍🤝‍🧑", "📖 🔄", "🏠 📖"),
    ("🪴 💧", "☀️ 🌱", "🌧️ 🌿", "🌻 📷"),
    ("🧳 🚌", "📱 🔍", "🚏 🧳", "🤝 😊"),
]


def advanced(level, projects, cards):
    n = int(level) if level != "7-9" else 7
    start = (n - 4) * 10
    listening, reading, writing = [], [], []
    for i in range(10):
        project = projects[(start + i) % len(projects)]
        topic, issue, change, observation, limit, next_step, keyword = project
        other = projects[(start + i + 13) % len(projects)]
        alternate = projects[(start + i + 21) % len(projects)]
        if i < 4:
            listening.append(mc("dialogue", "说话人建议先做什么？", change, [other[2], alternate[2], "停止收集资料"],
                f"두 번째 화자가 我建议先 뒤에 제안한 행동은 「{change}」입니다.", audio=[f"关于{topic}，有人反映{issue}。我们现在怎么办？", f"我建议先{change}。先试一段时间，再根据实际情况决定是否扩大。"]))
        elif n >= 6 and i < 7:
            listening.append(mc("interview", "受访者为什么反对立即推广？", limit, [other[4], alternate[4], "试点没有任何反馈"],
                f"인터뷰에서 관찰 결과를 먼저 인정하고, 적용을 제한하는 근거로 「{limit}」를 듭니다.", audio=[f"有人说，{topic}的试点有了结果，是不是可以立即推广？",
                f"我们确实看到{observation}。但事情还不能这么快下结论，毕竟{limit}。", "那接下来准备怎么做？", f"我们打算{next_step}，再决定推广范围。"]))
        else:
            script = f"我们首先注意到{issue}。为此采取的措施是{change}。试行以后，{observation}。这一变化值得记录，不过{limit}。下一步将{next_step}。"
            if n == 7 and i >= 8:
                listening.append(response("listen-short", "请概括材料提到的一项限制。", limit,
                    "핵심 제약이 포함됐는지 확인하세요. 원문과 같은 표현을 사용할 필요는 없습니다.", audio=[script]))
            else:
                listening.append(mc("monologue", "下一步将做什么？", next_step, [other[5], alternate[5], "不再观察任何变化"],
                    f"下一步 뒤에 나오는 후속 계획은 「{next_step}」입니다.", audio=[script]))
        article = f"关于{topic}，过去的主要问题是：{issue}。为此，工作人员决定{change}。一段时间之后，{observation}。不过，{limit}。为避免把试点的效果说得过于确定，他们建议{next_step}。"
        if i < 3:
            context = next((sentence for sentence in (change, observation, next_step, issue) if keyword in sentence), None)
            if context:
                reading.append(mc("fill", "请选择最合适的词语。", keyword,
                    decoys(keyword, other[6], alternate[6], "期限", "费用", "温度"),
                    f"문단의 주제와 결합이 맞는 표현입니다. 완성 문장: {context}。",
                    source=f"{topic}遇到的情况是：{issue}。相关记录：{context.replace(keyword, '＿＿', 1)}。"))
            else:
                reading.append(mc("fill", "请选择最合适的连接词。", "因此", ["尽管","除非","即使"],
                    "앞에 제시된 문제의 결과로 팀이 대책을 선택했으므로 因此가 적절합니다.",
                    source=f"{issue}。＿＿，工作人员决定{change}。"))
        elif n == 5 and i < 6:
            paragraphs = [f"起初出现了这样的情况：{issue}。", f"为解决上述问题，团队决定{change}。",
                          f"这一措施实施后，{observation}。"]
            labels = list("ABC")
            RNG.shuffle(labels)
            answer = "—".join(labels)
            wrong = ["—".join([labels[a], labels[b], labels[c]]) for a,b,c in [(1,0,2),(2,1,0),(0,2,1)]]
            ordered_options = "\n".join(f"{tag}　{line}" for tag, line in sorted(zip(labels, paragraphs)))
            reading.append(mc("ordering", "请按上下文确定三段话的顺序。", answer, wrong,
                "起初는 문제를 소개하고, 为解决上述问题가 조치, 这一措施实施后가 관찰 결과를 이어 줍니다.",
                source=ordered_options))
        elif n in (4, 6, 7) and i < 6:
            reading.append(mc("insert", "请为画线处选择合适的句子。", f"不过，{limit}。", [f"这说明{other[3]}。",f"原来的问题是{alternate[1]}。","结果已经能够适用于所有地方。"],
                f"뒤의 추가 조사는 범위를 넓히기 위한 것이므로 그에 앞서는 문장은 관찰의 한계인 「{limit}」입니다.",
                source=f"{topic}的负责人表示，他们采用的办法是{change}。实行以后，{observation}。＿＿\n正因为这一限制，他们建议{next_step}。"))
        elif n == 7 and i >= 8:
            reading.append(response("read-short", "请用自己的话说明试点结果为什么不能直接推广。", limit,
                "본문의 한계를 먼저 밝히고 그것이 결과의 적용 범위에 어떤 영향을 주는지 설명하세요.", source=article))
        else:
            reading.append(mc("comprehension", "从文章可以知道什么？", observation, [other[3], alternate[3], "所有问题都已得到解决"],
                f"실행 뒤 실제로 확인한 사실은 「{observation}」입니다.", source=article))

        if n == 4 and i < 5:
            person, _, place, _, _, item, _, icon, _, action = cards[i + 20]
            writing.append(response("picture-sentence", f"请看图，用“{item}”写一句话。", f"{person}到了{place}才发现自己忘了带{item}。",
                "제시어를 넣어 그림과 관련 있는 상황을 명확한 한 문장으로 설명하세요.", images=[icon]))
        elif n == 4:
            model = (f"上个月，我在网上看到一则关于{topic}的消息，便约朋友一起去看看。到了以后，我们发现{issue}。"
                     f"工作人员一边向我们解释原因，一边介绍他们的办法：{change}。离开之前，我们把看到的变化写在本子上。"
                     "这次经历让我明白，遇到困难时，先了解大家真正的需要，往往比马上提出答案更重要。")
            writing.append(response("short-essay", f"请写一篇不少于80字的短文，介绍你参加与“{topic}”有关的一次活动。写清经过和感想。", model,
                "시간·장소와 사건의 전개, 느낀 점을 포함하세요.", minimum=80))
        elif n == 5 and i < 5:
            narratives = [
                "出门前突然下起了雨，小林发现自行车的刹车也不灵了。他没有勉强上路，而是请隔壁会修车的阿姨帮忙。阿姨先让他自己找问题，再一步一步教他检查。雨停后，他试了几次，终于能稳稳地骑车。周末，他骑着修好的车去了公园，也把学到的办法告诉了朋友。",
                "几位同学到河边散步，却看见草地上有很多空瓶。他们回家取了手套和袋子，再回来分头捡拾。起初大家把东西放在一个袋子里，后来发现分类更便于回收，于是把瓶子和纸分别装好。傍晚离开时，河边变干净了。他们商量以后每月再来做一次。",
                "周末前，班里的同学把已经读完的书装进纸箱，带到学校的交换会上。他们原来以为只要把书摆出来就行，却发现很多同学不知道该选哪一本。于是每个人都在自己的书上写了一句推荐语。活动结束后，小陈带着交换来的书回家，第一次读到了自己平时不会挑的故事。",
                "春天，小林把一株花种在窗边，每天上学前都给它浇水。连着几天晴天，新叶长出来了，后来又下了一场雨，小林发现花长得更快。她便把浇水时间和天气一起记了下来。等花终于开了，她拍了一张照片，把照片连同自己的观察记录送给了送她花苗的朋友。",
                "放假那天，周明提着行李上了公交车。到了车站，他才发现手里只剩下手机，行李箱不见了。他先给车队打电话，说清楚自己在哪一站下车。司机在终点站找到了那个箱子，请他到服务台来取。周明拿回箱子以后，当面向工作人员道谢，也提醒自己以后下车前要回头看看。",
            ]
            writing.append(response("picture-story", "请根据四格图示写一个不少于100字的故事。交代人物遇到的问题、采取的办法和最后的结果。",
                narratives[i], "네 장면을 순서대로 연결하고 인물의 행동 이유를 설명하세요.", images=STORIES[i], minimum=100))
        elif n == 6 and i < 5:
            model = (f"关于开展{topic}试点的通知\n\n为了解居民的实际需要，我们准备开展一次小范围试点。当前需要解决的问题是{issue}。"
                     f"试点期间，工作人员将{change}，并在现场向参加者解释每个步骤。活动拟于下周六上午九点开始，请有意参加的居民在周四前到服务台登记。"
                     f"请在登记时留下联系方式，方便接收临时调整通知。结束后，欢迎把遇到的困难和建议写在反馈表上。后续我们打算{next_step}。"
                     "如果无法到场，也可在开放时间内到服务台领取说明，这不会影响您的普通服务资格。")
            writing.append(response("practical", f"请以社区工作人员的身份，写一则关于“{topic}”试点的通知。说明目的、参加方式和反馈途径，不少于150字。",
                model, "제목, 대상, 시간, 신청 방법, 문의 및 피드백 방법을 명확히 제시하세요.", minimum=150))
        elif n == 7 and i < 5:
            a, b, c = 29 + i * 5, 46 + i * 4, 57 + i * 6
            chart = dict(title=f"{topic}：试点参加人数", labels=["第一周", "第二周", "第三周"], values=[a,b,c])
            model = (f"图表显示{topic}试点开始后三周的参与情况。共有三次统计，参加人数分别为{a}、{b}和{c}。"
                     f"从第一周到第三周共增加了{c-a}人，三周中第三周人数最多。"
                     f"前两次统计相差{b-a}人，后两次相差{c-b}人，因此不能只用最初的变化推断以后每周的增幅。"
                     "此外，数据只表示参与规模，无法反映不同人参加的原因，也无法说明参加者是否提出了有用的反馈。"
                     f"结合试点背景，后续可考虑{next_step}，以了解变化是否能够持续。")
            writing.append(response("chart", f"请根据下表分析{topic}的试点情况。概括趋势，比较两个阶段的变化，并说明数据不能回答的问题。",
                model, "단위와 수치를 정확하게 사용하고 자료만으로 인과를 단정하지 마세요.", chart=chart))
        else:
            minimum = {5:200,6:300,7:600}[n]
            prompt = f"围绕“{topic}”，谈谈一个改进方案是否应该推广。请说明立场，分析至少一个限制，并提出下一步建议。写不少于{minimum}字。"
            model = (f"【开头示例】我赞成先试行{topic}的改进方案，再决定是否全面推广。当前的问题是{issue}，这不仅影响眼前的使用者，也可能让一些人今后不愿参与。"
                     f"【论据】一种可行的办法是{change}。它把笼统的目标变成了具体行动。试行时，{observation}，因此值得继续观察。"
                     f"【反面与限制】不过，{limit}。如果直接把结果套到其他场所，可能会忽略对象和条件的变化。"
                     f"【结论方向】下一步可{next_step}。只有在不同条件下得到相近的结果，才有更充分的理由扩大实施范围。")
            writing.append(response("essay", prompt, model, "이 예시는 논지의 구성과 표현 예입니다. 구체적 근거, 반론에 대한 응답, 적용 조건을 각 문단에 보강하세요.", minimum=minimum))
    return dict(listening=listening, reading=reading, writing=writing)


SPEAKING_PICTURES = [("📚 🏫","两位同学在学校整理准备交换的书。"),
                     ("🚲 🔧","一个人正在检查自行车的车轮。"),
                     ("🌧️ ☂️","外面在下雨，人们打着伞过马路。"),
                     ("🚉 🧳","一位旅客带着行李去站台找自己的车。"),
                     ("🌳 💧","有人正在给公园里的小树浇水。")]


def speaking(level, everyday, projects):
    n = int(level) if level != "7-9" else 7
    result = []
    for i in range(10):
        topic, issue, change, observation, limit, next_step, keyword = projects[((n - 3) * 7 + i) % len(projects)]
        person, _, place, _, time, item, _, icon, _, action = everyday[((n - 3) * 7 + i) % len(everyday)]
        if n == 3 and i < 4:
            sentence = f"{person}{time}去{place}，出门前别忘了带{item}。"
            result.append(response("repeat", "听一句话，然后尽量完整地重复。", sentence,
                                   "사람, 시각, 장소, 준비물을 모두 말했는지 확인하세요.", audio=[sentence]))
        elif n in (4, 5, 6) and i < 4:
            script = f"关于{topic}，有居民提出：{issue}。负责人员没有马上公布结论，而是先{change}。一段时间后，{observation}。他们计划下一步{next_step}。"
            result.append(response("retell", "请听材料，再用自己的话复述。", f"这段材料介绍了{topic}的一次尝试。为了解决问题，工作人员{change}。随后，{observation}。他们还会{next_step}。",
                                   "문제, 대응, 결과, 다음 계획을 순서대로 전달하세요.", audio=[script]))
        elif n != 7 and i < 7:
            picture, text = SPEAKING_PICTURES[(i + n) % len(SPEAKING_PICTURES)]
            result.append(response("describe", "请看图示，说说发生了什么，并补充一个合理的细节。", text,
                                   "그림에 표현된 사람이나 사물, 행동, 장소를 짚고 자연스러운 세부 묘사를 하나 덧붙이세요.", images=[picture]))
        elif n == 7 and i < 3:
            result.append(response("read-speak", "读完这则简报后，请面向第一次听说此事的人转述。", f"项目要解决的问题是{issue}。试点拟采取的办法是{change}。组织方也提醒大家：{limit}。",
                                   "듣는 사람이 배경을 모른다고 가정하고 목적, 조치, 제한을 짧게 전달하세요.",
                                   source=f"{topic}项目简报：{issue}。试点期间拟{change}。须注意，{limit}。"))
        elif n == 7 and i < 7:
            result.append(response("listen-answer", "听完之后，请回答：提出的办法是什么？为什么还要继续观察？", f"目前的办法是{change}。由于{limit}，结果还不能代表所有情况，因此应当{next_step}。",
                                   "조치와 추가 관찰이 필요한 이유를 하나씩 언급하세요.", audio=[f"{topic}的情况是：{issue}。目前的办法是{change}。虽然{observation}，但{limit}。接下来会{next_step}。"]))
        else:
            if n == 3:
                prompt = f"你愿意和朋友一起去{place}吗？你们会做什么？为什么？"
                model = f"我愿意和朋友一起去{place}。我们可以先{action}，然后找个地方聊聊天。我喜欢和朋友一起出门，因为有人可以一起商量。"
            else:
                prompt = f"关于{topic}，你支持先做小范围试点，还是直接推广？为什么？"
                model = f"我支持先做小范围试点。比如，可以先{change}，看看会发生什么。即使{observation}，也要注意{limit}。我会建议{next_step}，然后再决定是否扩大范围。"
            result.append(response("answer", prompt, model, "첫 문장에 입장을 밝힌 뒤 이유와 구체적인 예를 들어 마무리하세요."))
    return result


def translation():
    pairs = [
        ("The library will keep one counter open after six so that readers can collect their reserved books after work.",
         "为了方便读者下班后领取预约的图书，图书馆将在六点以后保留一个开放的服务窗口。"),
        ("The figures look similar, but the two surveys used different definitions of a regular visitor.",
         "这些数字看起来相近，但两项调查对经常到访者采用了不同的定义。"),
        ("The workshop attracted more participants than expected. The organisers therefore arranged a second session rather than increasing the size of the first group.",
         "参加培训的人数超出预期，因此组织者另加了一场，而没有扩大第一组的规模。"),
        ("When the old photographs were digitised, the team recorded uncertain dates separately instead of guessing when the pictures had been taken.",
         "旧照片数字化时，项目组把存疑的日期单独记录下来，没有擅自猜测照片的拍摄时间。"),
        ("Although the average waiting time fell, the report did not show whether people with mobility difficulties benefited from the change.",
         "尽管平均等候时间缩短了，报告却没有说明行动不便的人是否从这项变化中受益。"),
        ("Please use the entrance on the east side until the work at the main gate is finished.",
         "正门的工程完工之前，请使用东侧的入口。"),
        ("If you cannot attend on Friday, let us know before noon tomorrow so that someone else can take your place.",
         "如果您周五不能参加，请在明天中午之前通知我们，以便把名额留给其他人。"),
        ("We can make the report public, provided that we first remove the details that could identify individual participants.",
         "只要先删除可能暴露参与者身份的信息，我们就可以公开这份报告。"),
        ("The route is shorter on the map, but older visitors may need more time to cross the square safely.",
         "地图上的这条路线更短，但年长的访客可能需要更多时间才能安全穿过广场。"),
        ("To understand why the results changed, we need to know which days were included and how the measurements were made.",
         "要了解结果为什么发生变化，我们需要知道调查包含了哪些日期，以及数据是如何测量的。"),
    ]
    return [response("written-translation" if i < 5 else "oral-translation",
        "다음 영어를 중국어 글로 번역하세요." if i < 5 else "영어 자료를 듣고 중국어로 옮겨 말하세요.", model,
        "원문의 조건과 시점, 인과관계를 유지하면서 자연스러운 중국어로 옮기세요.",
        source=text if i < 5 else "", audio=[text] if i >= 5 else ()) for i, (text, model) in enumerate(pairs)]


def main():
    everyday, projects = rows("everyday.txt"), rows("projects.txt")
    assert len(everyday) == len(projects) == 30
    data = {}
    for level in ("1", "2", "3", "4", "5", "6", "7-9"):
        groups = beginners(level, everyday) if level in {"1", "2", "3"} else advanced(level, projects, everyday)
        if level not in {"1", "2"}:
            groups["speaking"] = speaking(level, everyday, projects)
        if level == "7-9":
            groups["translation"] = translation()
        for key, exercises in groups.items():
            assert len(exercises) == 10, (level, key)
            assert len({(q["prompt"], q["source"], tuple(q["audio"]), tuple(q.get("images") or ())) for q in exercises}) == 10, (level, key)
        data[level] = groups
    assert sum(len(items) for areas in data.values() for items in areas.values()) == 260
    content = ",\n".join(
        f'  "{level}": {{\n' + ",\n".join(f'    "{area}": [\n' + ",\n".join(
            "      " + json.dumps(q, ensure_ascii=False) for q in items) + "\n    ]" for area, items in groups.items()) + "\n  }"
        for level, groups in data.items()
    )
    (ROOT / "bank.json").write_text("{\n" + content + "\n}\n", encoding="utf8")
    print({level: sum(map(len, groups.values())) for level, groups in data.items()})


if __name__ == "__main__":
    main()
