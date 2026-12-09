"""TOPIK II 쓰기 tasks (51-54 style) per topic."""
from random import Random

from topik_text import analysis, j, q


def nums(s, n, lo, hi, ordered=None):
    rng = Random(s[0])
    values = [rng.randrange(lo, hi) for _ in range(n)]
    return sorted(values) if ordered == "asc" else values


def practical(s, o):
    prompt = (f"다음은 {s[1]}의 공지입니다. ㉠과 ㉡에 알맞은 말을 각각 쓰십시오.\n\n"
              f"행사 안내: {s[2]}에 {s[3]}에서 (  ㉠  ). 참가를 원하시는 분은 {s[6]}에서 (  ㉡  ).")
    check = ("문맥과 문체(합쇼체/해요체)가 맞는가 · 한 문장씩 완성했는가 · 맞춤법"
             f" · 예시: ㉠ 행사가 열립니다 / ㉡ 신청해 주시기 바랍니다")
    return prompt, "㉠, ㉡ 각각 한 문장.", check


def chart(s, o):
    a, b, c = nums(s, 3, 80, 400)
    prompt = (f"다음은 {s[1]}의 이용자 조사 결과입니다. 표의 내용을 200~300자의 글로 쓰십시오. "
              f"글의 마지막에는 「{s[16]}」을 근거로 한 가지 해석을 덧붙이십시오.\n\n"
              f"[시간대별 월평균 이용자 수] 오전 {a}명 / 오후 {b}명 / 저녁 {c}명")
    top = max((a, "오전"), (b, "오후"), (c, "저녁"))[1]
    check = (f"수치를 정확히 옮겼는가 · 비교 표현(가장 많다, 더 적다) · 원인 해석 · 분량 200~300자 · 예시 핵심: 이용자는 {top}에 가장 많았다.")
    return prompt, "200~300자 (공백 포함).", check


def trend(s, o):
    a, b, c = nums(s, 3, 20, 90, "asc")
    prompt = (f"다음은 {s[1]}의 「{s[10]}」 이후 이용 만족도 변화입니다. 표의 변화를 설명하고, "
              f"변화의 원인을 두 가지 이상 쓰십시오 (참고: {s[15]}).\n\n"
              f"[연도별 만족도] 2022년 {a}% / 2023년 {b}% / 2024년 {c}%")
    check = "수치와 증가 표현 · 원인 2개 이상 · 분석적 문체(-는 것으로 나타났다) · 분량 200~300자"
    return prompt, "200~300자 (공백 포함).", check


def essay(s, o):
    prompt = (f"다음을 주제로 하여 자신의 생각을 600~700자로 쓰십시오. 단, 문제를 그대로 옮기지 마십시오.\n\n"
              f"「{s[10]}」은 「{s[9]}」에 도움이 되는가?\n- 기대되는 효과와 위험({s[12]})은 무엇인가?\n- 위험을 줄이는 방법({s[13]})은 무엇인가?")
    check = "서론·본론·결론 구성 · 입장이 분명한가 · 근거와 반론 · 격식체 · 분량 600~700자 · 문어체 어휘(~에 따르면, ~는 점에서)"
    return prompt, "600~700자 (공백 포함).", check


def T(slug, label, fn):
    return slug, label, fn


LEVELS = {
    "I1": {}, "I2": {},
    "II34": {"write": [T("practical", "실용문 완성 (51·52번)", practical), T("chart", "도표 설명 (53번)", chart)]},
    "II56": {"write": [T("chart", "도표 분석 (53번)", trend), T("essay", "논술 (54번)", essay)]},
}


def source_for(level, area, s):
    return ""
