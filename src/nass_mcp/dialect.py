"""MSA / Egyptian / Gulf detection from marker words.

A text is MSA unless it holds enough Egyptian or Gulf markers. The marker
lists started from the dialect lexicon in arabic-merchant-rag and were tuned on
the AOC-ALDi validation split only; the test split is reported, never tuned on.
"""

from __future__ import annotations

from .normalize import normalize, strip_diacritics

# Markers are compared after normalize(), so write them in any spelling.
_EGY = """
عايز عاوز عايزه عاوزه عايزين ازاي إزاي فين امتى إمتى ليه إيه ايه دلوقتي دلوقت كده كدة كدا بتاع بتاعت بتاعة بتوع اللي مش مفيش معلش بقى بقي اوي خالص حاجه حاجة زي ده دي احنا إحنا انتو انتي إنتي ماشي يعني اهو أهو اهي اوعى برضه برضو كمان لسه لسة هيعمل هيكون هتعمل هنعمل هيبقى هتبقى بيقول بيعمل بتعمل بنعمل بيحصل عشان علشان امال أمال ازيك ازيكم اتفضل يابني ياعم ياريس ياجماعة شويه شوية ياترى مبقاش مابقاش مالهاش ماعرفش مفيش ميعرفش مايعرفش مينفعش ينفع خلاص ايوه ايوة
""".split()

_GLF = """
الحين الحينه اللحين وش ايش شلون وشلون شنو ليش وين ابي أبي ابغى أبغى ابغي ودي يبي يبغى تبي تبغى زين واجد وايد مب مو ماني هاذي هذولا هذول ذا ذي حقي حقك يالله يبه يمه الحين اشوف ابشر أبشر ياخي يخوي اخوي يارجال ياشيخ ياشيخه يصير مايصير كذا كذي هالشي هالحين هذاك تكفى دريول ابد أبد سالفه سوالف وشو ايوا جذي عساكم تبون يبون يبونها تبونه يبيله هاردلك
""".split()

# Markers that are common in MSA too, or shared by both dialects, carry less
# weight (decided on the validation split).
_WEAK = {
    "حد",
    "زي",
    "يعني",
    "هو",
    "ولا",
    "ينفع",
    "حق",
    "عاد",
    "اول",
    "مره",
    "ليه",
    "اي",
    "نعم",
    "كمان",
    "ذا",
    "ذي",
    "ابد",
    "مو",
    "مرة",
    "ريال",
    "يا",
    "ليت",
    "عسى",
    "بعدين",
    "خلاص",
    "ده",
    "دي",
}

EGYPTIAN = {normalize(w) for w in _EGY}
GULF = {normalize(w) for w in _GLF}
WEAK = {normalize(w) for w in _WEAK}
THRESHOLD = 1.0


def _score(tokens: list[str], markers: set[str]) -> tuple[float, list[str]]:
    hits = []
    s = 0.0
    for t in tokens:
        cand = t[1:] if t.startswith(("و", "ف")) and len(t) > 3 else None
        for c in (t, cand):
            if c and c in markers:
                s += 0.5 if c in WEAK else 1.0
                hits.append(c)
                break
    return s, hits


def detect_dialect(text: str) -> dict:
    """Return {'dialect': 'msa'|'egyptian'|'gulf', 'scores': ..., 'markers': ...}."""
    tokens = normalize(strip_diacritics(text)).replace("?", " ").replace(",", " ").split()
    egy, egy_hits = _score(tokens, EGYPTIAN)
    # Egyptian verb negation like "مبيعرفش", "ماتقولش": m...sh on a longer word.
    for t in tokens:
        if len(t) >= 5 and t.startswith("م") and t.endswith("ش") and t not in EGYPTIAN:
            egy += 1.0
            egy_hits.append(t)
    glf, glf_hits = _score(tokens, GULF)
    # Gulf demonstrative prefix: "هالشي", "هالمباريات".
    for t in tokens:
        if len(t) >= 5 and t.startswith("هال") and t not in GULF:
            glf += 1.0
            glf_hits.append(t)
    if max(egy, glf) < THRESHOLD or egy == glf:
        label = "msa"
    else:
        label = "egyptian" if egy > glf else "gulf"
    return {
        "dialect": label,
        "scores": {"egyptian": egy, "gulf": glf},
        "markers": {"egyptian": egy_hits, "gulf": glf_hits},
    }
