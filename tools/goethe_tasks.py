"""Production tasks (Schreiben / Sprechen) for Goethe-style practice, per topic and level."""
from goethe_text import analysis, cap, dat, nom


def T(slug, label, fn):
    return slug, label, fn


CHECK = {
    "basic": "과제 요건을 모두 다뤘는가 · 짧고 정확한 문장 · 인사와 맺음말 · 시간·장소·금액 정보",
    "mid": "순서와 이유를 연결했는가 · 시제 사용 · 접속사(weil, denn, deshalb) · 요구 분량",
    "high": "입장이 분명한가 · 근거와 반론 · 격식 있는 어휘와 접속법 II · 문단 구조",
    "top": "자료를 재구성했는가 · 뉘앙스와 완곡 표현 · 논지의 일관성 · 정확한 어휘",
}

LEVELS = {
    "A1": {
        "write": [
            T("form", "양식 작성", lambda s, o: (f"Sie möchten sich bei {dat(s)} anmelden. Füllen Sie das Formular aus: Name, Alter, Land, Telefon, E-Mail und die Aktivität, die Sie interessiert ({s[9]}).", "Etwa 30 Wörter.", CHECK["basic"])),
            T("message", "짧은 메시지", lambda s, o: (f"Schreiben Sie eine Nachricht an einen Freund. Laden Sie ihn zu {dat(s)} ein ({s[2]}). Nennen Sie den Ort ({s[3]}), den Preis ({s[4]}) und was er mitbringen soll.", "30 bis 40 Wörter.", CHECK["basic"])),
        ],
        "speak": [
            T("introduce", "자기소개", lambda s, o: (f"Stellen Sie sich vor: Name, Alter, Land, Beruf und warum Sie sich für {nom(s)} interessieren.", "1 bis 2 Minuten.", CHECK["basic"])),
            T("ask", "질문 주고받기", lambda s, o: (f"Sie rufen bei {dat(s)} an. Stellen Sie drei Fragen zu Uhrzeit, Preis und Ort ({s[3]}).", "Kurze, klare Fragen.", CHECK["basic"])),
            T("request", "부탁·요청", lambda s, o: (f"Sie sind bei {dat(s)} und möchten sich anmelden. Bitten Sie den Mitarbeiter um Hilfe und bestätigen Sie den Termin ({s[2]}).", "Dialog von 2 Minuten.", CHECK["basic"])),
        ],
    },
    "A2": {
        "write": [
            T("experience", "경험 서술 메일", lambda s, o: (f"Schreiben Sie eine E-Mail an einen Freund und erzählen Sie von Ihrem letzten Besuch bei {dat(s)}: wann, was Sie gemacht haben und was Ihnen gefallen hat.", "60 bis 70 Wörter.", CHECK["mid"])),
            T("reply", "초대 답장", lambda s, o: (f"Ein Freund fragt: „Kommst du zu {dat(s)} ({s[2]})?“ Antworten Sie: sagen Sie zu, schlagen Sie einen anderen Ort vor und nennen Sie einen Grund ({s[8]}).", "60 bis 70 Wörter.", CHECK["mid"])),
        ],
        "speak": [
            T("introduce", "자기소개", lambda s, o: (f"Erzählen Sie von Ihrem Alltag und Ihrer Freizeit. Erwähnen Sie {nom(s)}.", "2 Minuten.", CHECK["mid"])),
            T("question", "질문 만들기", lambda s, o: (f"Stellen Sie einer Partnerin oder einem Partner Fragen zum Thema „{s[9]}“ und antworten Sie auf ihre Fragen.", "Kurze Dialoge.", CHECK["mid"])),
            T("plan", "함께 계획하기", lambda s, o: (f"Sie planen gemeinsam einen Besuch bei {dat(s)}. Einigen Sie sich auf Zeit ({s[2]}), Treffpunkt und was Sie mitnehmen ({s[5]}).", "Dialog von 3 Minuten.", CHECK["mid"])),
        ],
    },
    "B1": {
        "write": [
            T("informal", "비공식 메일", lambda s, o: (f"Ein Freund möchte wissen, was Sie von „{s[10]}“ halten. Schreiben Sie ihm: Ihre Meinung, zwei Gründe und ein Vorschlag ({s[13]}).", "Etwa 80 Wörter.", CHECK["mid"])),
            T("forum", "포럼 글", lambda s, o: (f"In einem Forum wird über „{s[9]}“ diskutiert. Schreiben Sie Ihre Meinung mit Beispielen aus Ihrem Alltag.", "Etwa 80 Wörter.", CHECK["mid"])),
            T("formal", "공식 메일", lambda s, o: (f"Schreiben Sie eine formelle E-Mail an {nom(s)}: Beschweren Sie sich über das Problem „{s[8]}“ und bitten Sie um eine Lösung.", "Etwa 40 Wörter.", CHECK["mid"])),
        ],
        "speak": [
            T("presentation", "발표", lambda s, o: (f"Halten Sie einen kurzen Vortrag über „{s[9]}“: Einleitung, eigene Erfahrung, Vor- und Nachteile, Schluss.", "3 bis 4 Minuten.", CHECK["mid"])),
            T("feedback", "발표 후 질의응답", lambda s, o: (f"Beantworten Sie die Fragen der Zuhörer zu Ihrem Vortrag über „{s[10]}“ und begründen Sie Ihre Meinung.", "2 Minuten.", CHECK["mid"])),
            T("plan", "공동 계획", lambda s, o: (f"Planen Sie gemeinsam mit Ihrem Partner eine Aktion bei {dat(s)}. Klären Sie Zeit ({s[2]}), Aufgaben und mögliche Probleme ({s[12]}).", "Dialog von 3 Minuten.", CHECK["mid"])),
        ],
    },
    "B2": {
        "write": [
            T("forum", "포럼 기고문", lambda s, o: (f"In einem Forum wird gefragt, ob „{s[10]}“ eingeführt werden soll. Schreiben Sie einen Beitrag: Position, Argumente und eine Antwort auf dieses Risiko: {s[12]}.", "Etwa 150 Wörter.", CHECK["high"])),
            T("letter", "반공식 서신", lambda s, o: (f"Schreiben Sie einen halbformellen Brief an {nom(s)}: Sie begrüßen „{s[10]}“, nennen zwei Bedenken und bitten um Auskunft.", "Etwa 100 Wörter.", CHECK["high"])),
        ],
        "speak": [
            T("presentation", "자료 기반 발표", lambda s, o: (f"Präsentieren Sie das Thema „{s[9]}“ in 4 Minuten: ein positives Beispiel ({s[15]}), eine Grenze ({s[16]}) und Ihre Empfehlung.", "4 Minuten, danach Fragen.", CHECK["high"])),
            T("discussion", "토론", lambda s, o: (f"Diskutieren Sie mit Ihrem Partner, ob „{s[10]}“ sinnvoll ist. Reagieren Sie auf den Einwand: {s[12]}.", "Diskussion von 5 Minuten.", CHECK["high"])),
        ],
    },
    "C1": {
        "write": [
            T("opinion", "의견문", lambda s, o: (f"Schreiben Sie nach dem Text eine Stellungnahme zu „{s[10]}“: Zielgruppe, Grenzen der Daten, Risiko und Zeitplan der Überprüfung.", "Etwa 220 Wörter.", CHECK["high"])),
            T("formal", "격식 서신", lambda s, o: (f"Verfassen Sie einen formellen Brief an das Komitee von {nom(s)}: Begründen Sie, warum der Weg „{s[17]}“ geprüft werden sollte.", "Etwa 200 Wörter.", CHECK["high"])),
        ],
        "speak": [
            T("talk", "자료 기반 강연", lambda s, o: (f"Halten Sie einen Vortrag zum Text über „{s[9]}“: These, Auswertungsmethode ({s[14]}) und Ihre Bewertung.", "4 Minuten.", CHECK["high"])),
            T("discussion", "심사위원 토론", lambda s, o: (f"Antworten Sie auf Einwände zu „{s[10]}“ und zu dieser Grenze: {s[16]}.", "Gespräch von 5 Minuten.", CHECK["high"])),
        ],
    },
    "C2": {
        "write": [
            T("summary", "자료 요약·평가", lambda s, o: (f"Fassen Sie die zentralen Gedanken des Textes zu „{s[10]}“ zusammen, ohne Sätze zu übernehmen, und bewerten Sie die Argumentation.", "Etwa 250 Wörter.", CHECK["top"])),
            T("essay", "논설문", lambda s, o: (f"Schreiben Sie einen Essay zu „{s[9]}“ mit klarer These, einem Einwand und einer Erwiderung. Beziehen Sie den Vorschlag ein: {s[13]}.", "Etwa 250 Wörter.", CHECK["top"])),
        ],
        "speak": [
            T("talk", "발표", lambda s, o: (f"Halten Sie ohne Manuskript einen Vortrag über „{s[9]}“ mit Beispielen und Zugeständnissen.", "5 Minuten.", CHECK["top"])),
            T("debate", "심사위원과 토론", lambda s, o: (f"Die Prüfer behaupten: „{s[16]}.“ Antworten Sie präzise und stellen Sie die Reichweite dieser Aussage in Frage.", "Diskussion von 5 Minuten.", CHECK["top"])),
        ],
    },
}


def source_for(level, area, s):
    if level == "C1":
        return "\n\n".join(analysis(s)[:3])
    if level == "C2":
        return "\n\n".join(analysis(s)[:5])
    return ""
