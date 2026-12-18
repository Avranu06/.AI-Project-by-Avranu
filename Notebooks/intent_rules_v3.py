# ---- v3 rule-based English intent labeler -------------------------------------------------
# v2 audit (400 rows): Opinion 73%, Factual 80%, Assamese ~61%. Main causes:
#   * software UI strings (GNOME/KDE) in Samanantar, especially Assamese
#   * religious / Bible text leaking through the filter
#   * a bare "!" and words like "criticised" triggering Opinion on plain reports
# v3: skip UI strings, imperatives and a wider religious list; "!" no longer triggers Opinion
# on its own; mild adjectives (important/difficult/easy/hard/obvious) count only after it/this/that.

import re

RELIGIOUS = re.compile(
    r"\b(jehovah\w*|jesus|christ|christians?|bible\w*|biblical|scripture\w*|satan|holy spirit|"
    r"kingdom|congregation\w*|witnesses|polytheism|munkar|apostles?|disciples?|prophets?|prophecy|"
    r"gods?|godly|lord|allah|israelites?|psalms?|revelation|gospel|sinners?|salvation|worship\w*|"
    r"heaven\w*|hell|paradise|abraham|sarah|hagar|moses|pharaoh|hoshea|adonijah|watchtower|"
    r"theocratic|anointed|tribulation|divine|everlasting|quran|koran|unto|thee|thou|shalt|verily|"
    r"good news|servants of|blessed be)\b"
    r"|\b(?:\d\s)?[A-Z][a-z]+\.?\s\d+\s?:\s?\d+", re.I)

# Software / UI strings (Samanantar contains GNOME/KDE/Firefox localisation text)
UI_STRING = re.compile(
    r"%\d?\$?[sSdD]|%\w+%|[{}<>]|\$\w+|@import|"
    r"\b(could not|unable to|can't find|cannot find|failed to|please (?:install|select|enter|check|wait|try)|"
    r"warning:|error:|click|preferences|system settings|menu|dialog|button|password|enable|disable|"
    r"you (?:can|may) (?:always )?change|configuration|installed?|activate|synchroni[sz]\w*|"
    r"data will|settings?)\b", re.I)

# Imperatives / instructions (not statements); wishes like "Have a great holiday" are exempt
IMPERATIVE = re.compile(r"^(take|use|think|consider|enjoy|stay|get|let|check|look|please|try|make|keep|"
                        r"remember|recall|imagine|note|then you|stop|come|go|do not|don't|be)\b", re.I)

# 1. First-person stance / wishes
OPINION_PHRASES = ("i think", "i believe", "i feel", "i guess", "i hope", "i wish", "in my opinion",
                   "in my view", "in my personal", "we believe", "we think", "i don't think",
                   "i do not think", "i love", "i hate", "i am glad", "i am happy", "i am sorry",
                   "i am proud", "i am sad", "i am in great", "happy birthday", "best wishes",
                   "wish you", "wishes to", "may you", "may your", "congratulations", "thinks that",
                   "believes that", "feels that", "feels the", "no doubt", "have a great",
                   "thanks for", "thank you")

# 2. Strong evaluative words (clearly subjective on their own)
STRONG = {"terrible", "awful", "horrible", "disappointing", "wonderful", "amazing", "fantastic",
          "brilliant", "excellent", "shameful", "disgraceful", "pathetic", "ridiculous", "baseless",
          "unfortunate", "unfortunately", "fortunately", "hate", "lovely", "stupid", "useless",
          "incredible", "marvellous", "magnificent", "overwhelmed", "disqualifying", "disarray",
          "deplorable", "appalling", "unacceptable", "disgrace", "gorgeous", "superb"}

# 3. Evaluative predicates
EVAL_ADJ = ("unfortunate|shameful|wrong|terrible|awful|horrible|disappointing|amazing|wonderful|"
            "fantastic|brilliant|excellent|great|beautiful|baseless|ridiculous|pathetic|disgraceful|"
            "sad|good|bad|best")
EVAL_PRED = re.compile(r"\b(?:it is|it's|this is|that is|that's|these are|they are|is|was|are)\s+"
                       r"(?:so |very |really |quite |truly |extremely |absolutely |too |not )?"
                       r"(?:" + EVAL_ADJ + r")\b(?!\s+(?:affected|hit|selling|known|supporting|performing))", re.I)
MILD_PRED = re.compile(r"\b(?:it is|it's|it was|this is|that is|that's|that was|this was)\s+"
                       r"(?:so |very |really |quite |truly |extremely |not |just too )?"
                       r"(?:important|difficult|easy|hard|obvious)\b", re.I)
EVAL_NP = re.compile(r"\b(?:a|an)\s+(?:very |really |truly )?(?:great|wonderful|amazing|terrible|shameful|"
                     r"brilliant|fantastic|excellent|horrible|awful|beautiful)\s+(?!deal|extent|number|many|majority|"
                     r"part|amount|distance|admirer|honou?r|source|role)\w+", re.I)
EVAL_BEST = re.compile(r"\b(?:is|was) the (?:best|greatest|finest)\s+(?!of\b|supporting|selling|known)\w+", re.I)

FIRST_PERSON = {"i", "me", "my", "we", "our", "us", "mine"}

def english_intent(s):
    s = s.strip()
    if not s:
        return None
    if RELIGIOUS.search(s) or UI_STRING.search(s):
        return None
    toks = re.findall(r"[A-Za-z']+", s)
    if s.endswith("?"):
        return "inquiry"
    low = s.lower()
    if IMPERATIVE.match(s) and not low.startswith("have a"):
        return None
    strong = any(t.lower() in STRONG for t in toks)
    if any(p in low for p in OPINION_PHRASES):
        return "opinion"
    if len(toks) <= 40 and (strong or EVAL_PRED.search(s) or MILD_PRED.search(s)
                            or EVAL_NP.search(s) or EVAL_BEST.search(s)):
        return "opinion"
    if re.match(r"may (you|your|he|she|they|his|her|all|everyone)\b", low):
        return "opinion"
    has_first = any(t.lower() in FIRST_PERSON for t in toks)
    has_entity = bool(re.search(r"\d", s)) or any(t[0].isupper() for t in toks[1:])
    if s.endswith(".") and not has_first and has_entity and s[0] not in "\"'“‘":
        return "factual"
    return None   # abstain
