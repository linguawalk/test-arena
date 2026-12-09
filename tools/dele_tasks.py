"""Production tasks (writing / speaking) for DELE-style practice. Per topic, per level."""
from dele_text import a_, analysis, cap, de

# Each entry: (slug, Korean label, builder(s, other) -> (prompt, target, self-check))
def T(slug, label, fn):
    return slug, label, fn

CHECK = {
    "basic": "과제 요건을 모두 다뤘는가 · 짧고 정확한 문장 · 인사와 맺음말 · 시간·장소·금액 정보",
    "mid": "순서와 이유를 연결했는가 · 시제 사용 · 연결어(porque, aunque, además) · 요구 분량",
    "high": "입장이 분명한가 · 근거와 반론 · 격식 있는 어휘와 접속법 · 문단 구조",
    "top": "자료를 재구성했는가 · 뉘앙스와 완곡 표현 · 논지의 일관성 · 정확한 어휘",
}

LEVELS = {
    "A1": {
        "write": [
            T("form", "양식 작성", lambda s, o: (f"Usted quiere inscribirse en {s[1]}. Complete el formulario: nombre, edad, nacionalidad, teléfono, correo y la actividad que le interesa ({s[9]}).", "Unas 30 palabras.", CHECK["basic"])),
            T("invite", "초대 메시지", lambda s, o: (f"Escriba un mensaje a un amigo. Invítele a {s[1]} {s[2]}. Dígale el lugar ({s[3]}), el precio ({s[4]}) y qué debe llevar.", "Entre 30 y 40 palabras.", CHECK["basic"])),
        ],
        "speak": [
            T("introduce", "자기소개", lambda s, o: (f"Preséntese ante el examinador: nombre, edad, país, profesión y por qué le interesa {s[1]}.", "1 a 2 minutos.", CHECK["basic"])),
            T("ask", "질문 주고받기", lambda s, o: (f"Usted llama a {s[1]}. Haga tres preguntas sobre el horario, el precio y el lugar ({s[3]}).", "Preguntas cortas y claras.", CHECK["basic"])),
            T("roleplay", "신청 역할극", lambda s, o: (f"Usted está en {s[1]} y quiere inscribirse. El examinador es el empleado. Pregunte cómo hacerlo ({s[6]}) y confirme la fecha ({s[2]}).", "Diálogo de 2 minutos.", CHECK["basic"])),
            T("describe", "일상 묘사", lambda s, o: (f"Describa un día normal y diga cuándo y con quién va a {s[1]}.", "Frases sencillas.", CHECK["basic"])),
        ],
    },
    "A2": {
        "write": [
            T("experience", "경험 서술", lambda s, o: (f"Escriba un correo a un amigo y cuente su última visita a {s[1]}: cuándo fue, qué hizo y qué le gustó.", "Entre 60 y 70 palabras.", CHECK["mid"])),
            T("reply", "메시지 답장", lambda s, o: (f"Un amigo le escribe: «¿Vienes a {s[1]} {s[2]}?» Responda: acepte, proponga otro lugar y explique el motivo ({s[8]}).", "Entre 60 y 70 palabras.", CHECK["mid"])),
            T("note", "안내문 쓰기", lambda s, o: (f"Escriba una nota para los vecinos: informe del cambio en {s[1]} ({s[8]}) y diga la alternativa ({s[7]}).", "Entre 60 y 70 palabras.", CHECK["mid"])),
        ],
        "speak": [
            T("introduce", "자기소개", lambda s, o: (f"Hable de su rutina y diga qué actividades de ocio le gustan. Mencione {s[1]}.", "2 minutos.", CHECK["mid"])),
            T("monologue", "경험 독백", lambda s, o: (f"Cuente una visita a {s[1]}: qué pasó, con quién fue y si volvería.", "2 a 3 minutos.", CHECK["mid"])),
            T("roleplay", "일정 변경 역할극", lambda s, o: (f"Usted debe cambiar su cita ({s[2]}) en {s[1]}. Llame, explique el motivo y busque otra solución.", "Diálogo de 3 minutos.", CHECK["mid"])),
            T("photo", "상황 묘사", lambda s, o: (f"Describa la imagen de una persona que llega a {s[1]} con {s[5]} y diga qué hace después.", "1 a 2 minutos.", CHECK["mid"])),
        ],
    },
    "B1": {
        "write": [
            T("opinion", "의견과 제안 쓰기", lambda s, o: (f"En un foro se discute «{s[10]}». Escriba su opinión, dé dos razones y proponga una mejora ({s[13]}).", "Entre 150 y 180 palabras.", CHECK["mid"])),
            T("letter", "공식 서신", lambda s, o: (f"Escriba una carta formal a {s[1]}: exprese su queja por «{s[8]}» y pida una solución.", "Entre 150 y 180 palabras.", CHECK["mid"])),
        ],
        "speak": [
            T("interview", "안내 질문에 답하기", lambda s, o: (f"Responda a la pregunta del examinador: «¿Cómo ayuda {s[1]} a {s[11]}?» Dé ejemplos.", "3 minutos.", CHECK["mid"])),
            T("negotiate", "상황 협상", lambda s, o: (f"Usted quiere que {s[1]} aplique «{s[10]}». Convenza al responsable y responda a su duda: {s[12]}.", "Diálogo de 3 minutos.", CHECK["mid"])),
            T("viewpoint", "관점 발표", lambda s, o: (f"Presente su punto de vista sobre «{s[9]}» con ventajas, inconvenientes y una conclusión.", "3 a 4 minutos.", CHECK["mid"])),
            T("experience", "경험 이야기", lambda s, o: (f"Cuente una experiencia relacionada con «{s[9]}» y diga qué aprendió.", "2 a 3 minutos.", CHECK["mid"])),
        ],
    },
    "B2": {
        "write": [
            T("argument", "논증문 작성", lambda s, o: (f"Escriba un artículo para el periódico local: ¿debe aplicarse «{s[10]}»? Defienda su postura y responda a este riesgo: {s[12]}.", "Entre 200 y 250 palabras.", CHECK["high"])),
            T("report", "보고서 작성", lambda s, o: (f"Redacte un informe para la dirección de {s[1]}: resuma la situación, compare {s[10]} con otra opción y recomiende {s[13]}.", "Entre 200 y 250 palabras.", CHECK["high"])),
        ],
        "speak": [
            T("presentation", "자료 기반 발표", lambda s, o: (f"Presente en 3 minutos el tema «{s[9]}»: un dato favorable ({s[15]}), un límite ({s[16]}) y su recomendación.", "3 minutos y preguntas.", CHECK["high"])),
            T("debate", "반론 대응", lambda s, o: (f"El examinador defiende lo contrario: «{s[12]}». Argumente y matice su posición sobre «{s[10]}».", "Debate de 3 a 4 minutos.", CHECK["high"])),
            T("compare", "두 안 비교", lambda s, o: (f"Compare «{s[10]}» con «{o[10]}» ({de(o[1])}) y diga cuál sería más útil para {s[11]}.", "3 minutos.", CHECK["high"])),
        ],
    },
    "C1": {
        "write": [
            T("synthesis", "자료 종합문", lambda s, o: (f"Con el texto sobre «{s[10]}», escriba una síntesis crítica: público, límites de los datos, riesgo y calendario de revisión.", "Entre 220 y 250 palabras.", CHECK["high"])),
            T("argument", "자료 기반 논증문", lambda s, o: (f"A partir del texto, defienda o rechace «{s[10]}» con argumentos matizados y una propuesta alternativa ({s[17]}).", "Entre 220 y 250 palabras.", CHECK["high"])),
        ],
        "speak": [
            T("presentation", "자료 기반 발표", lambda s, o: (f"Presente el texto sobre «{s[9]}»: tesis, método de seguimiento ({s[14]}) y su valoración.", "3 minutos.", CHECK["high"])),
            T("discussion", "심사위원 질문 대응", lambda s, o: (f"Responda a las objeciones del examinador sobre «{s[10]}» y sobre este límite: {s[16]}.", "Conversación de 4 minutos.", CHECK["high"])),
            T("debate", "관점 방어", lambda s, o: (f"Defienda una postura propia sobre «{s[9]}» frente a quienes temen que {s[12]}.", "3 a 4 minutos.", CHECK["high"])),
        ],
    },
    "C2": {
        "written": [
            T("summary", "자료 요약문", lambda s, o: (f"Resuma las ideas centrales del texto sobre «{s[10]}» sin copiar frases, conservando matices y cautelas.", "Entre 200 y 250 palabras.", CHECK["top"])),
            T("dossier", "자료 기반 보고서", lambda s, o: (f"Escriba un informe que integre el texto y la propuesta {s[13]}; valore sus condiciones de comparación.", "Entre 250 y 300 palabras.", CHECK["top"])),
            T("opinion", "기고문", lambda s, o: (f"Redacte un artículo de opinión sobre «{s[9]}» con una tesis clara, una objeción y su respuesta.", "Entre 250 y 300 palabras.", CHECK["top"])),
            T("letter", "청원서", lambda s, o: (f"Escriba una carta al comité de {s[1]} pidiendo que revise «{s[10]}» y fije una fecha de balance.", "Entre 200 y 250 palabras.", CHECK["top"])),
        ],
        "oral": [
            T("restate", "음성 자료 재진술", lambda s, o: (f"Después de escuchar el texto, reformule en 2 minutos sus ideas principales sobre «{s[10]}».", "2 minutos.", CHECK["top"])),
            T("viewpoint", "개인 논지 전개", lambda s, o: (f"Desarrolle una tesis personal sobre «{s[9]}» sin leer, con ejemplos y concesiones.", "4 minutos.", CHECK["top"])),
            T("debate", "심사위원과 토론", lambda s, o: (f"El tribunal sostiene que «{s[16]}». Responda con precisión y cuestione su alcance.", "Debate de 4 minutos.", CHECK["top"])),
        ],
    },
}


def source_for(level, area, s):
    if level in ("C1",):
        return "\n\n".join(analysis(s)[:3])
    if level == "C2":
        return "\n\n".join(analysis(s))
    return ""
