"""tts_respell.py - one table for how names are SPOKEN (Kokoro only) and how they are SHOWN (captions, .srt).

Shared by voice13.py (kvenv python) and build13.py (system python3); stdlib only.

  tts_text(text, role)   -> the string sent to Kokoro. Display spellings in the story `vo` become respellings here only.
  display_text(token)    -> accent-correct display spelling (Puskás, Raúl, Di Stéfano, Estêvão ...), also undoing old TTS-only
                            respellings that were typed into a `vo` before this map existed ("Dee Stefano").
  asr_aliases()          -> {norm_key(what Whisper may write for a respelt name): norm_key(display token)} so build13 can align
                            the script tokens 1:1 to the Whisper words even when the voice said the respelling.

Rules: a respelling must keep the token count of the display phrase where possible (build13 aligns display tokens to the Whisper
words; extra tokens are absorbed by the alias pass), must not contain . ! ? or | (they would change voice13's sentence/pause split),
and every entry needs a Whisper proof in v13/QUIZ_HOOK.md section 7 (tools/tts_probe.py --map).
"""
import re, unicodedata

# display phrase (as typed in the story vo, case-insensitive whole-word match) -> TTS respelling.  Proof: QUIZ_HOOK.md section 7.
TTS_RESPELL = {
    "Puskas": "Pooskash",          # probe r3: small.en 0.70 OK, base.en 0.53 (original: base.en 0.55 only)
    "Puskás": "Pooskash",
    "Vinicius": "Vinisyus",        # probe r2: both models write "Vinicius" at 0.54 / 0.58 (below 0.6: GAP, best stable form)
    "Vinícius": "Vinisyus",
    "Opta": "Op-ta",               # probe r2: 0.66 / 0.78 OK on both (original: base.en only)
    "KickOff": "Kick-off",         # probe r2: 0.64 / 0.71 OK on both
    "Celta": "Selta",              # probe r3: small.en 0.68 OK, base.en writes "Seltar"
    "Yamal": "Yamahl",             # probe r2: 0.72 / 0.72 OK on both
    "Ornstein": "Ornstine",        # probe r2: 0.82 / 0.94 OK on both
    "Estêvão": "Estevao",          # no respelling beats the plain spelling (Whisper vocabulary limit: GAP); strip accents for Kokoro
}

# answer letters in reveal/closer lines: a lone capital A/B/C letter (not the article "A" inside a sentence) -> spoken form.
# A bare "It's B." is mis-heard ("It's Ray", "It's a scene", "Did you pick me?"), so the reveal line is REWORDED, not respelt:
# REVEAL_WORDING turns a leading "It's X" into "The answer is X" (probe r2+r3: A 0.76/0.77, B 0.86/0.92, C 0.90/0.95, both models).
# The rewording changes the words, so it is applied to the DISPLAY too: voice13 records voice.display_vo[i] and build13 uses it for
# captions/.srt/alignment. story.voice.reveal_wording=false switches it off.
LETTER_FORMS = {"A": "A", "B": "B", "C": "C"}
LETTER_ROLES = ("reveal", "closer")
REVEAL_WORDING_RE = re.compile(r"^(\s*)It'?s\s+([ABC])(?=[.,:;!?])")
REVEAL_WORDING_SUB = r"\1The answer is \2"


def reveal_wording(text, role):
    """Display vo of a reveal line -> reworded display vo ("It's C. ..." -> "The answer is C. ..."). Other roles unchanged."""
    if role != "reveal": return text
    return REVEAL_WORDING_RE.sub(REVEAL_WORDING_SUB, text, count=1)


# display spellings (captions + .srt); keys are what may appear in a vo (incl. legacy TTS respellings)
DISPLAY_MAP = {
    "Puskas": "Puskás", "Raul": "Raúl", "Dee Stefano": "Di Stéfano", "Di Stefano": "Di Stéfano", "Estevao": "Estêvão",
    "Vinicius": "Vinícius", "Chavarria": "Chavarría",
}

# extra spellings Whisper may legitimately write for a display name (used by tts_probe and the build13 alias pass)
ASR_ACCEPT = {
    "Puskas": ["Puskás", "Puskas's", "Puskash"], "Vinicius": ["Vinícius", "Vinicius'"], "Opta": ["Opta's", "Optar", "Optar's"], "KickOff": ["Kick-off", "Kickoff", "Kick off"],
    "Celta": ["Celta's", "Seltar", "Selta"], "Yamal": ["Yamal's", "Yamahl"], "Ornstein": ["Ornstein's"], "Estevao": ["Estêvão", "Estevão", "Esteva"],
    "Calvert-Lewin": ["Calvert Lewin", "CalvertLewin"], "Evanilson": [], "Le Bris": ["Lebris", "Le Brie", "Le Bree", "Libris"],
    "Chavarria": ["Chavarría", "Chavaria"], "C": ["C.", "See", "Sea"], "B": ["B.", "Bee"], "A": ["A."],
}

# probe sentences for tools/tts_probe.py --map (display text; the probe also synthesises the respelt version)
PROBE_SENTENCES = [
    {"target": "Puskas", "text": "Then he tied Puskas at Madrid."},
    {"target": "Vinicius", "text": "Vinicius scored again on Tuesday."},
    {"target": "Opta", "text": "Opta's model gave them eighteen percent."},
    {"target": "KickOff", "text": "KickOff's algorithm gives Barcelona forty-eight percent."},
    {"target": "Celta", "text": "Barcelona beat Celta four-one."},
    {"target": "Yamal", "text": "Yamal is out until January."},
    {"target": "Ornstein", "text": "Ornstein says summer is more likely."},
    {"target": "Estevao", "text": "Estevao got the third."},
    {"target": "Calvert-Lewin", "text": "It was Calvert-Lewin, eight goals."},
    {"target": "Evanilson", "text": "B, Evanilson."},
    {"target": "Le Bris", "text": "Sunderland's Le Bris, five-to-two."},
    {"target": "Chavarria", "text": "Then he fouled Pep Chavarria."},
    {"target": "A", "text": "It's A. Ten league goals.", "role": "reveal"},
    {"target": "B", "text": "It's B. One win.", "role": "reveal"},
    {"target": "C", "text": "It's C. Chelsea three-nil.", "role": "reveal"},
    {"target": "A", "text": "Did you pick A?", "role": "closer"},
    {"target": "B", "text": "Did you pick B?", "role": "closer"},
    {"target": "C", "text": "Did you pick C?", "role": "closer"},
]


def norm_key(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def _phrase_re(phrase):
    return re.compile(r"(?<![\w'\-])" + re.escape(phrase).replace(r"\ ", r"\s+") + r"(?=(?:'s)?(?![\w\-]))", re.IGNORECASE)


_LETTER_RE = re.compile(r"(?<![\w'\-])([ABC])(?=[.,:;!?]|\s*$)")


def tts_text(text, role=None, respell=None, letters=None):
    """Display text -> TTS text. `respell` (story.voice.respell) adds/overrides entries; `letters` (bool) forces the letter rule."""
    t = text
    table = dict(TTS_RESPELL); table.update(respell or {})
    for disp in sorted(table, key=len, reverse=True):
        rep = table[disp]
        if rep == disp: continue
        t = _phrase_re(disp).sub(rep, t)
    if letters if letters is not None else role in LETTER_ROLES:
        t = _LETTER_RE.sub(lambda m: LETTER_FORMS.get(m.group(1), m.group(1)), t)
    return t


def display_text(text, extra=None):
    """Apply DISPLAY_MAP (+ story.display_map) to a phrase/line, whole words, keeping punctuation and case of ALL-CAPS input."""
    table = dict(DISPLAY_MAP); table.update(extra or {})
    t = text
    for k in sorted(table, key=len, reverse=True):
        v = table[k]
        def rep(m, v=v):
            s = m.group(0)
            return v.upper() if s.isupper() and len(s) > 1 else v
        t = _phrase_re(k).sub(rep, t)
    return t


def asr_aliases(extra=None):
    """norm_key(possible ASR spelling of the respelt/display name) -> list of display norm_keys (one per display token)."""
    table = {k: k for k in ASR_ACCEPT if len(k) > 1}; table.update(TTS_RESPELL); table.update(extra or {})
    out = {}
    for disp, rep in table.items():
        dkeys = [norm_key(fold(w)) for w in disp.split()]
        for form in [rep, disp, fold(disp)] + ASR_ACCEPT.get(fold(disp), []) + ASR_ACCEPT.get(disp, []):
            k = norm_key(fold(form))
            if k and k != "".join(dkeys): out.setdefault(k, dkeys)
            elif k and len(dkeys) > 1: out.setdefault(k, dkeys)
    return out
