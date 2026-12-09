"""Original Spanish practice text for DELE-style exercises, generated from dele/scenarios.json."""
from random import Random

# Item counts per task group, following the DELE structure (about 12x the official item count
# once the short source-check exercises are added).
FORMATS = {
    "A1": {"listen": (5, 5, 6, 6), "read": (5, 5, 6, 6)},
    "A2": {"listen": (5, 5, 5, 6, 6), "read": (5, 5, 5, 6, 6)},
    "B1": {"listen": (5, 5, 5, 6, 6), "read": (5, 5, 5, 6, 6)},
    "B2": {"listen": (5, 5, 5, 6, 6), "read": (8, 8, 8, 9)},
    "C1": {"listen": (6, 7, 7, 7), "read": (7, 7, 7, 8, 8)},
    "C2": {"listen": (8, 8), "read": (6, 6, 6)},
}

BASIC = (
    (2, "¿Cuándo es la cita?"), (3, "¿Adónde hay que ir?"), (4, "¿Qué precio se indica?"),
    (5, "¿Qué hay que llevar?"), (6, "¿Dónde hay que inscribirse?"),
    (7, "¿Qué otra solución se propone?"), (8, "¿Cuál es el motivo del cambio?"),
)
ADVANCED = (
    (10, "¿Qué medida se examina?"), (11, "¿A qué público se dirige sobre todo?"),
    (15, "¿Qué observación respalda la medida?"), (16, "¿Qué dato obliga a matizar el balance?"),
    (12, "¿Qué riesgo hay que vigilar?"), (13, "¿Qué ajuste se plantea?"),
    (14, "¿Qué habría que hacer para evaluar la medida?"),
    (17, "¿Qué vía adicional se anuncia?"), (9, "¿Sobre qué tema trata el proyecto?"),
)
C1_ANALYSIS = (
    ("¿Con qué hay que comparar el resultado inicial?", "Con una situación de partida descrita con el mismo método.", "Con una previsión calculada después del ensayo.", "Solo con la opinión de los responsables."),
    ("¿Por qué dos observaciones aparentemente opuestas pueden ser compatibles?", "Pueden referirse a públicos distintos.", "Usan necesariamente la misma unidad.", "Las hizo la misma persona."),
    ("¿Por qué conviene combinar cifras y entrevistas?", "Aclaran, respectivamente, las tendencias y las razones individuales.", "Hacen imposible el desacuerdo.", "Permiten evitar la descripción del método."),
    ("¿Qué significa el silencio de algunas personas?", "No permite inferir que estén de acuerdo.", "Demuestra que aprueban la medida.", "Muestra que no han oído hablar de ella."),
    ("¿Qué permite una fecha de revisión?", "Adaptar el dispositivo a la luz de los hechos.", "Aplazar la recogida de datos hasta el final.", "Garantizar que la medida seguirá vigente."),
    ("¿Qué principio recorre el análisis?", "Un beneficio medio debe contrastarse con las condiciones reales de acceso.", "Una medida debe adoptarse en cuanto haya un primer resultado favorable.", "Las dificultades individuales hacen inútil cualquier medida."),
)


def cap(text):
    return text[:1].upper() + text[1:]


def de(noun):
    return "del " + noun[3:] if noun.startswith("el ") else "de " + noun


def a_(noun):
    return "al " + noun[3:] if noun.startswith("el ") else "a " + noun


def short_source(s, listening, genre, basic):
    venue = s[1]
    if basic:
        if listening and genre == 1:
            lead = "— Hola, ¿hablo con " + venue + "? — Sí, dígame. — ¿Ha cambiado la cita? — Sí."
        elif listening:
            lead = f"Hola, este es un aviso {de(venue)}. Atención, por favor."
        elif genre == 1:
            lead = f"Correo {de(venue)} — Su reserva está confirmada."
        else:
            lead = f"{cap(venue)} — Información práctica"
        return (f"{lead} La cita es {s[2]}. El lugar es {s[3]}. El precio es de {s[4]}. Lleve {s[5]}. "
                f"Para inscribirse, consulte {s[6]}. Otra posibilidad: {s[7]}. "
                f"El programa ha cambiado por este motivo: {s[8]}.")
    lead = (f"— ¿Por qué este debate sobre «{s[9]}»? — Estamos examinando «{s[10]}»."
            if listening else f"El debate sobre «{s[9]}» se centra en una medida concreta: «{s[10]}».")
    return (f"{lead} El dispositivo se dirige sobre todo a {s[11]}. Un primer resultado es alentador: {s[15]}. "
            f"Un dato limita su alcance: {s[16]}. Persiste un riesgo: {s[12]}. "
            f"El comité propone {s[13]} y recomienda {s[14]}. Por último, plantea otra vía: {s[17]}.")


def analysis(s):
    return (
        f"El proyecto «{s[10]}» responde al problema de «{s[9]}». Se dirige sobre todo a {s[11]}. Definir el público es una decisión de fondo: el servicio debe saber qué obstáculo quiere eliminar, en qué circunstancias aparece y quién puede dar testimonio de él. Un objetivo como «atender mejor al público» no basta para orientar la acción. Hay que explicar las situaciones a las que debe responder la medida y las que requieren otros medios.",
        f"Los responsables invocan una observación: {s[15]}. Esta evolución justifica el examen del proyecto, pero no establece su origen. Una campaña informativa puede explicar parte del resultado. El calendario, la disponibilidad del personal o un cambio de precio también pueden modificar los usos. Hay que comparar el resultado con una situación de partida descrita con el mismo método; de lo contrario, se confunde el efecto de la acción con el del contexto.",
        f"Un segundo dato matiza el análisis: {s[16]}. Las dos observaciones pueden ser compatibles si se refieren a públicos distintos. Un promedio favorable no garantiza que mejore el acceso de las personas a las que se dirigía la medida. Hay que examinar el reparto del beneficio y también el caso de quienes renuncian antes de aparecer en las cifras. Su ausencia es un problema de observación y no demuestra que no necesiten el servicio.",
        f"La decisión debe prever también una dificultad práctica: {s[12]}. Un dispositivo vive de las tareas ordinarias que se encomiendan a los equipos: responder a las solicitudes, explicar las condiciones y señalar los incidentes. Si nadie sabe quién debe realizarlas, unos pocos voluntarios pueden compensar provisionalmente la falta de organización. El resultado depende entonces de personas concretas y corre el riesgo de desaparecer cuando cambian de destino.",
        f"Una primera respuesta sería {s[13]}. Un ensayo limitado permite graduar el compromiso. Aun así, hay que definir su duración y sus condiciones de acceso. Un ensayo muy corto atrae sobre todo a los más informados; uno muy largo corre el riesgo de volverse permanente sin discusión. El calendario del experimento forma parte, pues, de la decisión y debería anunciarse con tanta claridad como el objetivo inicial.",
        f"El comité propone {s[14]}. Este indicador ofrece una base común, siempre que el método de recogida sea estable y conocido. Una variación aparente puede deberse a un cambio en la forma de contar. Antes de comparar periodos, el equipo debe describir las solicitudes excluidas del cálculo, los cambios de organización y las situaciones en que el servicio tuvo que funcionar de otro modo. La comparabilidad es una condición del juicio.",
        f"Se plantea otra vía: {s[17]}. Si se aplica a la vez que todas las demás modificaciones, puede hacer imposible distinguir sus efectos. Las etapas deben ser lo bastante largas para que aparezca un resultado, pero lo bastante distintas para permitir una comparación. Esta elección obliga a aceptar un avance menos espectacular. A cambio, hace que las decisiones sean más fáciles de explicar y de revisar.",
        "Las observaciones cifradas y las entrevistas cumplen funciones distintas. Las cifras identifican una tendencia; la palabra de un usuario ayuda a comprender las razones de una elección individual. Un ejemplo llamativo no informa sobre la frecuencia de un obstáculo. Un promedio, a su vez, no dice por qué algunas personas dudan. El balance debe precisar, por tanto, qué información se ha verificado y cuál sigue siendo una hipótesis.",
        "La consulta selecciona a sus participantes. Las personas que disponen de tiempo o ya conocen los servicios toman la palabra con más facilidad. El silencio de otras no permite inferir su acuerdo. Diversificar los horarios y los medios de expresión puede corregir parte del sesgo, a condición de reconocer los casos que siguen siendo difíciles de alcanzar. Una consulta honesta indica dónde ilumina la decisión y dónde no basta.",
        "La evaluación debe considerar también el coste más allá de la compra inicial. El seguimiento exige tiempo, herramientas e interlocutores a los que los equipos puedan acudir. Estos gastos no son accesorios si condicionan el acceso prometido. Corresponde a los responsables explicar qué medios se dedican al dispositivo y qué se detendrá si no es posible mantenerlos.",
        "La fecha de revisión debe fijarse antes del lanzamiento. De lo contrario, una medida provisional puede instalarse por costumbre. En esa fecha, los responsables deberían publicar un balance comprensible, dar a los usuarios tiempo para reaccionar e indicar qué modificaciones son posibles. La revisión reduce la incertidumbre de los beneficiarios y conserva la posibilidad de adaptar la decisión a la luz de los hechos.",
        f"La conclusión debe ser proporcionada a las pruebas. Un beneficio medio debe contrastarse con las condiciones reales de acceso, con los esfuerzos realizados y con los efectos para las personas a las que se dirigía. La acción no exige certeza absoluta, pero sí distinguir los resultados establecidos de las promesas. Para el próximo balance sobre «{s[9]}», el comité hará bien en anotar las observaciones, publicar las hipótesis y precisar las condiciones de comparación.",
    )


def shuffled_question(prompt, answer, wrong, rng):
    choices = [answer, *wrong]
    rng.shuffle(choices)
    return prompt, choices, choices.index(answer)


def from_context(prompt, key, context, bank, rng):
    answer = cap(context[key])
    wrong = sorted({cap(other[key]) for other in bank} - {answer})
    return shuffled_question(prompt, answer, rng.sample(wrong, 2), rng)


def groups(level, counts, bank, number, listening):
    """Yield, for each task group, a list of (source text, questions) documents."""
    basic = level in ("A1", "A2")
    long_groups = {"C1": (0, 1) if not listening else (0,), "C2": range(len(counts))}.get(level, ())
    for group, count in enumerate(counts):
        start = (number - 1 + group + 3 * int(listening)) % len(bank)
        pool = [bank[(start + offset * 5) % len(bank)] for offset in range(len(bank))]
        rng = Random(f"{level}-{number}-{listening}-{group}")
        if group in long_groups:
            source = analysis(pool[0])
            text = "\n\n".join(source[:6] if listening else source)
            specs = [(k, p) for k, p in ADVANCED]
            offset = (number + group) % len(specs)
            picked = (specs + specs)[offset:offset + min(count - 2, len(specs))]
            questions = [from_context(p, k, pool[0], bank, rng) for k, p in picked]
            for i in range(count - len(questions)):
                prompt, answer, w1, w2 = C1_ANALYSIS[(number + group + i) % len(C1_ANALYSIS)]
                questions.append(shuffled_question(prompt, answer, (w1, w2), rng))
            yield [(text, questions)]
            continue
        genre = (group + number) % 3
        specs = BASIC if basic else ADVANCED
        offset = (number + group) % len(specs)
        selected = (specs + specs)[offset:offset + min(count, len(specs))]
        context = pool[0]
        questions = [from_context(p, k, context, bank, rng) for k, p in selected]
        if len(questions) < count:  # task groups larger than the question list use a second document
            extra = [from_context(p, k, pool[1], bank, rng) for k, p in (specs + specs)[offset + 2:offset + 2 + count - len(questions)]]
            yield [(short_source(context, listening, genre, basic), questions),
                   (short_source(pool[1], listening, (genre + 1) % 3, basic), extra)]
        else:
            yield [(short_source(context, listening, genre, basic), questions)]


def short_exercise(level, s):
    """A short source with three questions: (source, [(question, answer, hint), ...])."""
    venue, time, place, price, bring, booking = s[1], s[2], s[3], s[4], s[5], s[6]
    if level in ("A1", "A2"):
        listen = (f"Hola, este es un aviso {de(venue)}. La cita es {time}. El precio es de {price}. Lleve {bring}, por favor.",
                  [("¿Cuándo es la cita?", cap(time), "cita 다음에 요일과 시간이 나옵니다."),
                   ("¿Cuánto hay que pagar?", cap(price), "precio 다음의 금액입니다."),
                   ("¿Qué hay que llevar?", cap(bring), "Lleve는 가져오라는 지시입니다.")])
        read = (f"{cap(venue)} — Horario: {time}. Lugar: {place}. Precio: {price}. Inscripción: {booking}.",
                [("¿Dónde es la cita?", cap(place), "Lugar가 장소 항목입니다."),
                 ("¿Qué precio se indica?", cap(price), "Precio에서 요금을 확인합니다."),
                 ("¿Cómo hay que inscribirse?", cap(booking), "Inscripción에서 신청 방법을 확인합니다.")])
        return listen, read
    listen = (f"Al principio, el comité había previsto «{s[10]}». Durante la reunión se planteó un problema: {s[12]}. "
              f"Ahora propone {s[13]}. La decisión definitiva se tomará después del ensayo.",
              [("¿Qué medida estaba prevista?", cap(s[10]), "Al principio가 처음 계획을 표시합니다."),
               ("¿Qué problema se planteó?", cap(s[12]), "un problema 뒤에 우려가 나옵니다."),
               ("¿Cuándo se tomará la decisión definitiva?", "Después del ensayo.", "마지막 문장의 순서에 주목하세요.")])
    read = (f"Los partidarios de «{s[10]}» citan este dato: {s[15]}. Sin embargo, persiste un riesgo: {s[12]}. "
            f"Para estimar el alcance del dispositivo habría que {s[14].replace('comparar', 'comparar').replace('contar', 'contar')}.",
            [("¿Qué beneficio se invoca?", cap(s[15]), "첫 문장이 지지 측의 근거입니다."),
             ("¿Qué limita esta conclusión?", cap(s[12]), "Sin embargo 뒤의 조건이 첫 판단을 제한합니다."),
             ("¿Qué seguimiento se propone?", cap(s[14]), "habría que 뒤에서 제안된 검증 방법을 찾으세요.")])
    return listen, read
