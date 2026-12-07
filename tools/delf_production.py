"""DELF/DALF writing and speaking prompts and source dossiers."""

from html import escape

from delf_comprehension import analysis


def corpus(topic, other, key):
    a, b = analysis(topic), analysis(other)
    parts = {
        "write": (a[:7], b[:7]),
        "speak": (a[:5], b[:5], a[10:14]),
        "written": (a[:9], b[:9], a[15:] + b[15:19]),
    }[key]
    documents = []
    for index, text in enumerate(parts):
        content = french_paragraphs(text)
        documents.append(f'<h4 lang="fr">Document {chr(65 + index)}</h4><blockquote>{content}</blockquote>')
    return "".join(documents)


def production_prompts(level, s, other, examples):
    if level == "A1":
        write = [
            (f"Pour vous inscrire à {s[1]}, remplissez une fiche : nom fictif, prénom, nationalité, adresse, téléphone.", "양식 작성"),
            (f"Invitez un ami à {s[1]}. Indiquez le jour et l’heure ({s[2]}), le lieu ({s[3]}) et ce qu’il faut apporter.", "최소 40단어"),
        ]
        oral = ["Présentez-vous. Parlez de votre famille et de votre ville.",
                "Posez des questions sur les vacances, la musique, les amis, le dimanche et les transports.",
                f"Vous voulez vous inscrire à {s[1]}. Demandez l’heure et le prix, puis confirmez."]
    elif level == "A2":
        write = [
            (f"Racontez votre visite à {s[1]}. Dites ce que vous avez fait et ce que vous avez apprécié.", "최소 60단어"),
            (f"Un ami vous invite à {other[1]}. Remerciez-le, expliquez votre absence et proposez une autre sortie.", "최소 60단어"),
        ]
        oral = ["Présentez-vous et parlez de vos loisirs.",
                f"Racontez une sortie liée à « {s[0]} ». Avec qui étiez-vous ? Qu’avez-vous fait ?",
                f"Vous devez changer la réservation : {other[8]}. Demandez une solution et convenez d’une date."]
    elif level == "B1":
        write = [(examples["write"][0], "최소 160단어")]
        oral = ["Présentez une activité que vous pratiquez et expliquez votre motivation.",
                f"Votre partenaire veut abandonner « {other[10]} ». Négociez un compromis.",
                f"Point de départ : {s[15]}. Présentez votre avis sur « {s[9]} » avec un exemple."]
    elif level == "B2":
        write = [(examples["write"][0], "최소 250단어")]
        oral = [f"Point de départ : {other[15]}. Pourtant, {other[16]}. Dégagez une problématique et défendez une position.",
                f"Le jury oppose le risque suivant : {other[12]}. Débattez et précisez dans quel cas vous changeriez d’avis."]
    else:
        write = [("Rédigez une synthèse objective qui rapproche les idées communes et les divergences.", "200~240단어"),
                 (f"Rédigez un texte argumenté pour le conseil municipal : quelle politique recommandez-vous sur « {s[9]} » ?", "최소 250단어")]
        oral = [f"Construisez un exposé à partir des documents sur « {s[9]} ». Hiérarchisez les arguments et défendez un point de vue.",
                "Entretien : que changerait un résultat défavorable ? Quels publics ont été insuffisamment représentés ?"]
    return write, [(prompt, "") for prompt in oral]


def integrated_prompts(s):
    oral = [
        ("Restituez la thèse du document sonore et le rôle des réserves exprimées.", ""),
        (f"Développez votre position sur « {s[10]} » en explicitant vos critères et en donnant un exemple.", ""),
        ("Débattez avec le jury : une expérimentation risque-t-elle de retarder une décision urgente ?", ""),
    ]
    written = [(
        "Traitez un seul des deux sujets. Exploitez le dossier et ajoutez vos propres arguments et exemples.\n\n"
        f"Sujet A — Rédigez un rapport destiné au conseil municipal sur « {s[9]} ». Comparez les documents et précisez les conditions de mise en œuvre.\n\n"
        f"Sujet B — Rédigez une tribune pour le journal local. Défendez le maintien du service actuel tant que ce risque n’est pas maîtrisé : {s[12]}. Répondez à une objection.",
        "두 주제 중 하나를 선택해 최소 700단어 작성",
    )]
    return oral, written


def french_paragraphs(text):
    return "".join(f'<p lang="fr">{escape(p)}</p>' for p in text)
