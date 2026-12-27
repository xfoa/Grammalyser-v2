RESOURCE_VERSION = "fi-reviewed-spike-0.1.0"
RESOURCE_SOURCE = "mockup/src/lib/data/sentences.ts"


def frozen_features(features: dict[str, str]) -> tuple[tuple[str, str], ...]:
    return tuple(features.items())


def note(text: str, minimum: str = "beginner", maximum: str | None = None) -> dict:
    result = {"text": text, "min": minimum}
    if maximum is not None:
        result["max"] = maximum
    return result


GLOSS_RECORDS = [
    ("minä", {"Case": "Ade"}, "at me; the possessor"),
    ("minä", {"Case": "Nom"}, "I"),
    ("sinä", {"Case": "Par"}, "you (object form)"),
    ("hän", {"Case": "Nom"}, "he / she"),
    ("kissa", {"Case": "Par"}, "cat (with a number)"),
    ("kissa", {"Case": "Nom"}, "cat"),
    ("kauppa", {"Case": "Ill"}, "to the shop"),
    ("kauppa", {"Case": "Ine"}, "in the shop"),
    ("koulu", {"Case": "Ill"}, "to school"),
    ("Helsinki", {"Case": "Ill"}, "to Helsinki"),
    ("asia", {"Case": "Ela"}, "about the matter"),
    ("mennä", {"Number": "Sing", "Person": "3"}, "he / she goes"),
    ("mennä", {"Number": "Sing", "Person": "1"}, "I go / I am going"),
    ("mennä", {"Number": "Plur", "Person": "3"}, "they go"),
    ("tulla", {"Number": "Sing", "Person": "1"}, "I come / I will come"),
    ("odottaa", {"Number": "Sing", "Person": "1"}, "I wait / I am waiting"),
    ("ottaa", {"Number": "Sing", "Person": "1"}, "I take"),
    ("olla", {"Number": "Sing", "Person": "3"}, "is / there is"),
    ("olla", {"Number": "Sing", "Person": "1"}, "I am"),
    ("nukkua", {"Number": "Sing", "Person": "3"}, "sleeps / is sleeping"),
    ("ymmärtää", {}, "understand"),
    ("ei", {"Number": "Sing", "Person": "1"}, "I do not"),
    ("kaksi", {}, "two"),
    ("huomenna", {}, "tomorrow"),
    ("pian", {}, "soon"),
    ("väsynyt", {}, "tired"),
    ("kiire", {}, "hurry / rush"),
]
GLOSSES = {(lemma, frozen_features(required)): value for lemma, required, value in GLOSS_RECORDS}

GRAMMAR = {
    "Ade": "case",
    "Par": "partitive",
    "Ill": "illative",
    "Ela": "elative",
    "Ine": "inessive",
}

FORM_CONCEPTS = {
    "case": [
        note("This ending shows the word's role in the sentence."),
        note("This adessive form can name a possessor or a location on something.", "intermediate"),
    ],
    "partitive": [
        note("The partitive can mark an amount, an object, or a form required by another word."),
        note("The parser reports singular or plural partitive. A construction rule must explain the reason.", "intermediate"),
    ],
    "illative": [
        note("The illative often marks movement into or toward a place."),
        note("Check the governing word before treating every illative as a destination.", "intermediate"),
    ],
    "elative": [
        note("The elative can mark movement out of a place or the topic of an expression."),
        note("The construction decides whether the elative means location or topic.", "intermediate"),
    ],
    "inessive": [
        note("The inessive often marks a static location inside a place."),
        note("The inessive differs from the illative, which often marks movement toward a place.", "intermediate"),
    ],
    "connegative": [
        note("After a negative word such as en, the main verb uses a special short form."),
        note("The negative auxiliary carries person. The main verb is connegative.", "intermediate"),
    ],
}

SPOKEN = {
    ("minä", "Nom"): (
        "mä",
        [note("Minä often becomes mä in everyday speech."), note("Mä is a common spoken first-person pronoun.", "intermediate")],
    ),
    ("minä", "Ade"): (
        "mulla",
        [note("Minulla often becomes mulla in everyday speech."), note("The shorter form retains the same case.", "intermediate")],
    ),
    ("mennä", "1"): (
        "meen",
        [note("Menen often becomes meen in everyday speech."), note("The middle n disappears and the vowel becomes long.", "intermediate")],
    ),
    ("tulla", "1"): (
        "tuun",
        [note("Tulen commonly becomes tuun in everyday speech."), note("This spoken form retains first-person singular meaning.", "intermediate")],
    ),
    ("olla", "1"): (
        "oon",
        [note("Olen commonly becomes oon in everyday speech."), note("The l disappears and the vowel becomes long.", "intermediate")],
    ),
    ("hän", "Nom"): (
        "se",
        [note("In everyday speech, hän often becomes se for a person."), note("Se retains singular agreement.", "intermediate")],
    ),
}

IDIOMS = (
    {
        "id": "ottaa-selvaa",
        "lemmas": ("ottaa", "selvä"),
        "forms": (None, "selvää"),
        "allowFollowing": True,
        "gloss": {"lemma": "ottaa", "value": "I take; here: I find out"},
        "label": "ottaa selvää = to find out",
        "notes": [
            note("Together, ottaa selvää means to find out."),
            note("The topic can use the elative form, as in asiasta.", "intermediate"),
        ],
        "examples": [
            {"finnish": "Otin selvää totuuden.", "english": "I found out the truth.", "note": "Only otin changes to past tense; selvää stays fixed.", "min": "advanced"}
        ],
    },
    {
        "id": "adessive-olla-kiire",
        "lemmas": ("minä", "olla", "kiire"),
        "forms": (None, None, None),
        "allowFollowing": False,
        "label": "minulla on kiire = I am in a hurry",
        "notes": [
            note("Finnish expresses hurry as at me is a hurry."),
            note("The adessive word names the person who is in a hurry.", "intermediate"),
        ],
        "examples": [
            {"finnish": "Minulla oli kiire eilen.", "english": "I was in a hurry yesterday.", "note": "Oli puts the same expression in the past.", "min": "beginner"}
        ],
    },
)

CORRECTIONS = (
    {
        "id": "menna-kauppa-inessive-to-illative",
        "source": "Minä menen kaupassa.",
        "token": "kaupassa",
        "replacement": "kauppaan",
        "notes": [
            note("Use kauppaan instead of kaupassa. Menen expresses movement toward the shop."),
            note("Kaupassa answers where, while kauppaan answers where to.", "intermediate"),
        ],
        "verify": {"lemma": "kauppa", "case": "Ill", "verb": "mennä"},
    },
    {
        "id": "han-singular-agreement",
        "source": "Hän menevät kouluun.",
        "token": "menevät",
        "replacement": "menee",
        "notes": [
            note("Use menee instead of menevät. Hän names one person."),
            note("The third-person singular verb agrees with the singular subject.", "intermediate"),
        ],
        "verify": {"lemma": "mennä", "number": "Sing", "person": "3"},
    },
)


def gloss_for(token) -> str | None:
    lemma = token.lemma
    candidates = sorted(
        (
            (required, value)
            for (candidate, required), value in GLOSSES.items()
            if candidate == lemma and all(token.feats.get(key) == item for key, item in required)
        ),
        key=lambda item: len(item[0]),
        reverse=True,
    )
    return candidates[0][1] if candidates else None


def spoken_for(token) -> tuple[str, list[dict]] | None:
    key = (token.lemma, token.feats.get("Person", token.feats.get("Case", "")))
    return SPOKEN.get(key)


def idiom_matches(tokens: list) -> list[dict]:
    words = [token for token in tokens if token.upos != "PUNCT"]
    results = []
    for idiom in IDIOMS:
        if len(words) < len(idiom["lemmas"]) or (len(words) > len(idiom["lemmas"]) and not idiom["allowFollowing"]):
            continue
        if any(word.lemma != lemma for word, lemma in zip(words, idiom["lemmas"])):
            continue
        if any(form is not None and word.form != form for word, form in zip(words, idiom["forms"])):
            continue
        results.append({**idiom, "words": [word.id - 1 for word in words]})
    return results


def correction_candidates(text: str, tokens: list) -> list[dict]:
    results = []
    for rule in CORRECTIONS:
        if text != rule["source"]:
            continue
        matches = [token for token in tokens if token.form.casefold() == rule["token"]]
        if len(matches) == 1:
            results.append({**rule, "word": matches[0].id - 1})
    return results
