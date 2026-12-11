#!/usr/bin/env python3
"""Generate v15/stories/v15_XX.json from compact specs (v13 SCHEMA + v14 extensions + v15 fields).

Run: python3 v15/_tools/make_stories.py   (writes 10 files, prints word counts)
Facts were checked on 2026-12-11 (see v15/NEWS_V15.md). Re-check on build day.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "stories")

GREEN, AMBER = "#2ECC71", "#FFAA1E"
MUSIC = {  # file slug -> (title, artist, library, bpm, licence, attribution_required)
    "latin-industries": ("Latin Industries", "Kevin MacLeod", "Incompetech", 122, "CC BY 4.0", True),
    "orch-aggressor": ("Aggressor", "Kevin MacLeod", "Incompetech", 150, "CC BY 4.0", True),
    "orch-killers": ("Killers", "Kevin MacLeod", "Incompetech", 105, "CC BY 4.0", True),
    "dot-tech-house-vibes": ("Tech House vibes", "Alejandro Magaña", "Mixkit", 122, "Mixkit Stock Music Free License", False),
    "dot-brainiac": ("Brainiac", "Alejandro Magaña", "Mixkit", 118, "Mixkit Stock Music Free License", False),
    "drill-king-paranoia": ("King Paranoia", "Michael Ramir C.", "Mixkit", 120, "Mixkit Stock Music Free License", False),
    "synth-cyberpunk-city": ("Cyberpunk City", "Alejandro Magaña", "Mixkit", 100, "Mixkit Stock Music Free License", False),
    "dot-digital-clouds": ("Digital Clouds", "Alejandro Magaña", "Mixkit", 129, "Mixkit Stock Music Free License", False),
    "trap-daylight-robbery": ("Daylight Robbery", "Michael Ramir C.", "Mixkit", 120, "Mixkit Stock Music Free License", False),
    "dot-loner": ("Loner", "Arulo", "Mixkit", 117.5, "Mixkit Stock Music Free License", False),
}
FOOTAGE_LINE = ("Footage: short excerpts used for news reporting and commentary; rights remain with the owners "
                "(not licensed).")


def music_credit(slug):
    t, a, lib, bpm, lic, req = MUSIC[slug]
    if req:
        return (f'Music: "{t}" by {a} (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 '
                f'License http://creativecommons.org/licenses/by/4.0/')
    return f'Music: "{t}" - {a} (Mixkit, Mixkit Stock Music Free License).'


def shot(clip, source, moment, tc="TBD", **kw):
    s = {"clip": clip, "plan": {"source": source, "moment": moment, "tc": tc}}
    s.update(kw)
    return s


def L(role, vo, shots, hero=None, trans=None, sfx=None, hi=None, **kw):
    line = {"role": role, "vo": vo, "lead_s": 0.08, "gap_s": 0.14, "shots": shots}
    if hi:
        line["hi"] = hi
    if hero:
        h = {"kicker": hero.get("kicker", ""), "word": hero["word"], "sub": hero.get("sub", ""),
             "src": hero["src"], "at_word": hero["at_word"], "dot": "period", "pos": hero.get("pos", "upper"),
             "len": hero.get("len", 2.4)}
        line["hero"] = h
    if trans:
        line["transition_in"] = {"kind": trans[0], "frames": trans[2] if len(trans) > 2 else 8, "audio": trans[1]}
    if sfx:
        line["sfx"] = [{"name": n, "when": w, "purpose": p, "gain": g} for (n, w, p, g) in sfx]
    if role == "think":
        line["hold_s"] = 2.5
    if role == "lock_in":
        line["gap_s"] = 0.0
    if role == "reveal":
        line["lead_s"] = 0.0
    line.update(kw)
    return line


def story(sid, title, topic, hook, status, news_date, music, start_s, variant, accent, accent_hex, signature,
          lines, sources, publish, v15, quiz=None):
    t, a, lib, bpm, lic, req = MUSIC[music]
    d = {
        "id": sid, "title": title, "topic": topic,
        "hook": hook, "status": {"tag": status, "color": GREEN if status in ("CONFIRMED", "OFFICIAL") else AMBER},
        "news_date": news_date,
        "voice": {"name": "bm_george", "speed": 1.15},
        "music": {"track": music, "start_s": start_s, "level": 0, "bpm": bpm, "title": t, "artist": a,
                  "library": lib, "licence": lic, "attribution_required": req,
                  "file": f"v13/music/{music}.mp3", "mix": "music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked"},
        "style": {"renderer": "lux14", "variant": variant, "accent": accent, "accent_hex": accent_hex,
                  "drift": 0.03, "signature": signature},
    }
    if quiz:
        quiz.setdefault("trigger_words", {"A": "A", "B": "B", "C": "C"})
        quiz.setdefault("think_s", 2.5)
        quiz.setdefault("kicker", "ABOUT FOOTBALL · QUIZ")
        d["quiz"] = quiz
    d["lines"] = lines
    d["sources"] = sources
    d["footage_credits"] = sorted({s["plan"]["source"] for l in lines for s in l["shots"]})
    publish = dict(publish)
    desc = publish["description"].rstrip() + "\n" + FOOTAGE_LINE + "\n" + music_credit(music)
    publish["description"] = desc
    d["publish"] = publish
    d["v15"] = v15
    return d


def src(i, claim, name, url, date, show=False, **kw):
    s = {"id": i, "claim": claim, "name": name, "url": url, "date": date, "show": show}
    s.update(kw)
    return s


S = []

# ---------------------------------------------------------------- v15_01 Betis 6-5 Atletico (QUIZ, correct C)
S.append(story(
    "v15_01", "11 goals in one game. Antony set up the last one", "BETIS 6-5 ATLÉTICO",
    {"text": "ELEVEN GOALS. ONE GAME.", "source": "ESPN match report", "date": "2026-12-06"},
    "CONFIRMED", "2026-12-06", "latin-industries", 100.0,
    "V1 STOPPAGE-TIME ODOMETER", "ember", "#FF5620",
    "A giant stoppage-time clock (90:00 ->) rolls on every late beat and freezes unreadable at 9X:XX before the "
    "reveal; scoreline chips stack like a pinball counter (2-0, 4-2, 4-5, 5-5).",
    [
        L("claim", "Eleven goals. Antony set up the last one.",
          [shot("01", "LaLiga official highlights, Atlético v Betis, 6 Dec 2026", "Ezzalzouli winner: ball hits net + bench sprint", "~90+9'")],
          hero={"word": "11", "kicker": "One game", "sub": "LaLiga · 6 Dec 2026", "src": "s1", "at_word": "Eleven"},
          sfx=[("sub_drop", "0.00", "hook title lands on 'Eleven'", -18)], hi=["Eleven", "Antony"]),
        L("quiz_q", "When did the winner arrive? A, ninety plus three. B, ninety plus six. C, ninety plus nine.", hi=["winner"], shots=
          [shot("02", "LaLiga official highlights", "Antony wide on the right, wind-up before the cross (no contact shown)", "~90+9'"),
           shot("03", "LaLiga official highlights", "Fourth official raises the stoppage-time board", "90'")],
          sfx=[("ui_tick", "at A/B/C", "one tick per option row, -28 dB", -28)]),
        L("story", "One LaLiga game, and Atlético Madrid went two-nil up. A normal Sunday, right? | Wrong.",
          [shot("04", "LaLiga official highlights", "Atlético's second goal, celebration at the corner flag", "first half")],
          hero={"word": "2-0", "kicker": "Atlético first", "sub": "ESPN · 6 Dec 2026", "src": "s1", "at_word": "two-nil"},
          trans=("blur_to_text", "whoosh_soft on the cut", 8),
          sfx=[("whoosh_soft", "beat start", "blur-to-text transition", -22)], hi=["two-nil", "Wrong"]),
        L("story", "Betis hit back and led four-two early in the second half.",
          [shot("05", "LaLiga official highlights", "Betis third goal (go-ahead), players run to the crowd", "second half"),
           shot("06", "LaLiga official highlights", "Betis fourth goal, net ripple close-up", "second half")],
          hero={"word": "4-2", "kicker": "Turned around", "sub": "Flashscore · 6 Dec 2026", "src": "s2", "at_word": "four-two"},
          trans=("dot_wipe", "music lift +2 dB", 6), hi=["four-two"]),
        L("story", "Then Atlético scored three in a row. Five-four. Game over, surely.",
          [shot("07", "LaLiga official highlights", "Atlético equaliser at 4-4, striker slides on knees", "second half"),
           shot("08", "LaLiga official highlights", "Atlético fifth goal, Simeone fist pump on touchline", "second half")],
          hero={"word": "5-4", "kicker": "Atlético again", "sub": "ESPN · 6 Dec 2026", "src": "s1", "at_word": "Five-four"},
          trans=("streak", "music drops to half-time feel", 6),
          sfx=[("crowd_groan", "Atlético fifth goal frame", "home-end groan, only if broadcast audio muted", -22)],
          hi=["three", "Five-four"]),
        L("story", "Troy Parrott made it five-five with four minutes left. Then the clock kept running.",
          [shot("09", "LaLiga official highlights", "Parrott equaliser (86'), strike from the box", "86'"),
           shot("10", "LaLiga official highlights", "Referee checks watch, crowd on its feet", "90+5'")],
          hero={"word": "86'", "kicker": "Parrott", "sub": "ESPN · 6 Dec 2026", "src": "s1", "at_word": "four"},
          trans=("zoom_punch", "riser_short under 'kept running'", 6),
          sfx=[("riser_short", "1.5 s before line end", "build before the twist beat", -24)], hi=["five-five", "clock"]),
        L("story", "Deep in stoppage time, Antony crossed and Abde Ezzalzouli scored his second goal of the game.",
          [shot("11", "LaLiga official highlights", "Ezzalzouli header/finish, keeper beaten (cut before the clock graphic)", "90+9'")],
          trans=("whip_blur", "stop-hit: music cut 1 beat on the finish", 4),
          sfx=[("crowd_swell", "0.4 s before the finish frame", "real goal in frame", -22)], hi=["Antony", "Ezzalzouli"]),
        L("lock_in", "Lock in your answer.",
          [shot("12", "LaLiga official highlights", "Antony celebration close-up, freeze + slow push-in", "after winner")]),
        L("think", "", [shot("12", "same", "freeze continues (countdown ring)", "after winner", freeze_continue=True)]),
        L("reveal", hi=["Ninety plus nine"], vo="The answer is C. Ninety plus nine. Atlético defended for ninety-eight minutes and forgot the ninety-ninth.",
          shots=[shot("13", "LaLiga official highlights", "Betis squad pile-on by the corner flag", "full time")],
          hero={"word": "90+9'", "kicker": "The winner", "sub": "ESPN / Livescore · 6 Dec 2026", "src": "s3", "at_word": "Ninety"},
          sfx=[("card_ding", "reveal -0.15 s", "correct answer, attack ends >= 0.12 s before voice", -16)]),
        L("closer", "Would you have switched off at five-four?",
          [shot("01", "LaLiga official highlights", "echo of frame 1 (loop)", "~90+9'", echo_of_frame1=True)]),
    ],
    [
        src("s1", "2-0 Atlético lead, Betis trailed 5-4, Parrott 86', winner 90+9'", "ESPN match report", "https://www.espn.com/soccer/report/_/gameId/401882784", "2026-12-06", True),
        src("s2", "Betis 4-2 up early in the second half; 11-goal game", "Flashscore UK", "https://www.flashscore.co.uk/news/football-laliga-betis-mount-stunning-late-comeback-against-atletico-madrid-to-edge-11-goal-classic/IRJM2N7s/", "2026-12-06", True),
        src("s3", "Winner in the 99th minute (90+9)", "Livescore", "https://www.livescore.com/en/news/football/more/atltico-madrid-lose-5-6-winner-comes-in-99th-minute-of-wild-clash-goal/", "2026-12-06"),
        src("s4", "Ezzalzouli stoppage-time winner, his second goal", "Fanatik (EN)", "https://www.fanatik.com.tr/en/abde-ezzalzouli-scores-stoppage-time-winner-as-real-betis-beat-atletico-madrid-6-5-in-laliga-thriller-2647400", "2026-12-06"),
        src("s5", "Antony credited with the assist for the winner (line-up record)", "SoccerNews match page", "https://www.soccernews.com/matches/club-atletico-de-madrid-vs-real-betis-balompie-primera-division-2026-27-564771/", "2026-12-06", risk="assist credited in one record only; re-check on build day"),
    ],
    {"title": "11 goals in one game. Antony set up the last one",
     "description": "Atlético Madrid v Real Betis, LaLiga, 6 Dec 2026: 2-0, 4-2, 4-5, 5-5... and a winner very late. Guess the minute before the reveal.\nSources: ESPN match report (6 Dec 2026); Flashscore (6 Dec 2026); Livescore (6 Dec 2026); Fanatik (6 Dec 2026).",
     "pinned": "Which did you pick: A, B or C? Tell me why.",
     "tags": ["Antony", "Real Betis", "Atletico Madrid", "LaLiga", "Ezzalzouli", "football quiz", "shorts"]},
    {"format": "news/result + quiz", "logline": "Найбожевільніший матч тижня: 11 голів, переможний на 90+9', асист Антоні; глядач угадує хвилину.",
     "why_new": "Матч Betis-Atlético ніде не публікувався (0 збігів у v1-v14); Антоні як герой вперше.",
     "dedup_checked": ["Betis", "Antony", "Ezzalzouli", "6-5"]},
    quiz={"type": "date_or_count", "question": "WHEN DID THE WINNER ARRIVE?", "question_short": "WINNER: WHEN?",
          "options": [{"key": "A", "text": "90+3'"}, {"key": "B", "text": "90+6'"}, {"key": "C", "text": "90+9'"}],
          "correct": "C", "answer_text": "90+9'", "answer_spoken": ["ninety plus nine", "90+9", "ninety-ninth", "99th"],
          "answer_source": "ESPN, 6 Dec 2026", "answer_sub": "Ezzalzouli, assist Antony"},
))

# ---------------------------------------------------------------- v15_02 Slavia 5-3 Bayern (QUIZ, correct A)
S.append(story(
    "v15_02", "Kompany's Bayern: 40 home games unbeaten. Then Slavia scored 5", "BAYERN 3-5 SLAVIA",
    {"text": "ONE POINT IN. FIVE GOALS OUT.", "source": "Al Jazeera", "date": "2026-12-08"},
    "CONFIRMED", "2026-12-08", "orch-aggressor", 156.0,
    "V2 FORTRESS CRACK", "ice", "#6FD3FF",
    "The number 40 is built as a stone wall tile; each Slavia goal cracks it (5 crack lines, glass-shatter "
    "transition on the fifth); cold ice accent instead of ember.",
    [
        L("claim", "Slavia Prague just scored five in Munich.",
          [shot("01", "UEFA official highlights, Bayern 3-5 Slavia Praha, 8 Dec 2026", "Slavia fifth goal: ball in net, away end erupts", "late")],
          hero={"word": "5", "kicker": "Goals in Munich", "sub": "UEFA · 8 Dec 2026", "src": "s1", "at_word": "five"},
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["five", "Munich"]),
        L("quiz_q", "When did Bayern last lose a group game at home? A, twenty thirteen. B, twenty seventeen. C, twenty twenty.", hi=["last lose"], shots=
          [shot("02", "UEFA official highlights", "Allianz Arena exterior lit red, pre-match", "pre-match"),
           shot("03", "UEFA official highlights", "Kompany arms folded on touchline", "first half")],
          sfx=[("ui_tick", "at A/B/C", "one tick per option row", -28)]),
        L("story", "They arrived with one point from five games. Bayern had gone forty home games without defeat. Kompany's Bayern were the hardest away trip in Europe.",
          [shot("04", "FC Bayern official archive, 2025-26 home UCL win", "Bayern players applaud the Südkurve after a home win", "archive")],
          hero={"word": "40", "kicker": "Home unbeaten run", "sub": "ESPN · 8 Dec 2026", "src": "s2", "at_word": "forty"},
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text transition", -22)],
          hi=["Forty", "hardest"]),
        L("story", "No Harry Kane, but still Bayern. And Slavia had not won a Champions League game in nineteen years.",
          [shot("05", "UEFA official highlights", "Bayern starting XI line-up shot in tunnel (no Kane)", "pre-match"),
           shot("06", "UEFA official highlights", "Slavia fans' banners in the away block", "pre-match")],
          hero={"word": "19", "kicker": "Years without a UCL win", "sub": "Bayern v Slavia reports · 8 Dec 2026", "src": "s4", "at_word": "nineteen"},
          trans=("dot_wipe", "music lift", 6), hi=["nineteen years"]),
        L("story", "David Jurásek did not care. Two goals, two assists, one very quiet stadium.",
          [shot("07", "UEFA official highlights", "Jurásek first goal, low finish", "first half"),
           shot("08", "UEFA official highlights", "Jurásek assist: cutback for a Slavia goal", "second half")],
          hero={"word": "2+2", "kicker": "Jurásek", "sub": "AllFootball · 8 Dec 2026", "src": "s5", "at_word": "Two"},
          trans=("glass_shatter", "stop-hit on 'quiet'", 6),
          sfx=[("impact_hit", "on glass_shatter at line start", "the twist: fortress breaks", -18)], hi=["Jurásek", "quiet"]),
        L("story", "Bayern scored three and still lost. No visiting team had ever scored five in Munich in Europe.",
          [shot("09", "UEFA official highlights", "Bayern third goal (Olise strike), little celebration", "second half"),
           shot("10", "UEFA official highlights", "Empty-looking Bayern rows at full time", "full time")],
          hero={"word": "5", "kicker": "First visitors ever", "sub": "ESPN · 8 Dec 2026", "src": "s2", "at_word": "five"},
          trans=("streak", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "streak transition", -22)], hi=["ever", "five"]),
        L("story", "Kompany called it a wake-up call. Bayern are eighteenth in the table.",
          [shot("11", "UEFA/FC Bayern post-match", "Kompany post-match interview, 1.5 s, captioned", "post-match")],
          hero={"word": "18th", "kicker": "League phase", "sub": "ESPN · 8 Dec 2026", "src": "s2", "at_word": "eighteenth"},
          hi=["wake-up call", "eighteenth"]),
        L("lock_in", "Lock in your answer.",
          [shot("12", "UEFA official highlights", "Slavia players' huddle on the pitch, freeze + push-in", "full time")]),
        L("think", "", [shot("12", "same", "freeze continues", "full time", freeze_continue=True)]),
        L("reveal", hi=["Twenty thirteen"], vo="The answer is A. Twenty thirteen, against Manchester City. Thirteen years of home safety, gone in one night.",
          shots=[shot("13", "typographic card (no footage)", "DEC 2013 · BAYERN 2-3 MAN CITY card, ice crack motif", "gfx")],
          hero={"word": "2013", "kicker": "Last home loss", "sub": "ESPN · 8 Dec 2026", "src": "s2", "at_word": "Twenty"},
          sfx=[("card_ding", "reveal -0.15 s", "correct answer", -16)]),
        L("closer", "Did you pick answer A?",
          [shot("01", "UEFA official highlights", "echo of frame 1 (loop)", "late", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Slavia won 5-3 in Munich; arrived with one point from five games", "Al Jazeera", "https://aljazeera.com/sports/2026/12/8/slavia-prague-stun-bayern-munich-in-5-3-champions-league-win-in-germany", "2026-12-08", True),
        src("s2", "40-game home unbeaten run (group/league phase) ended; last loss Dec 2013 v Man City; first visitors to score five in Munich in UEFA competition; Bayern 18th", "ESPN", "https://www.espn.com/soccer/story/_/id/50726016/bayern-munich-humiliated-home-champions-league-historic", "2026-12-08", True),
        src("s3", "Kompany: defeat should be a wake-up call", "TimesLIVE (Reuters)", "https://www.timeslive.co.za/sport/soccer/2026-12-09-bayerns-shock-champions-league-defeat-as-slavia-hit-five-should-be-wake-up-call-kompany/", "2026-12-09"),
        src("s4", "Slavia ended a 19-year wait for a Champions League win", "Flashscore UK", "https://www.flashscore.co.uk/news/football-champions-league-slavia-prague-hit-five-past-shell-shocked-bayern-in-champions-league/OlCdILy9/", "2026-12-08", risk="19-year figure seen in search summary; confirm wording on build day"),
        src("s5", "Jurásek 2 goals + 2 assists", "AllFootball", "https://m.allfootballapp.com/news/Headline/Bayern-Munich-3-5-SK-Praha-annihilation-Jurasek-2-goals%2B2-assists-Olise-worldie-pull-1-back/6164446", "2026-12-08", risk="aggregator; confirm with UEFA match centre"),
    ],
    {"title": "Kompany's Bayern: 40 home games unbeaten. Then Slavia scored 5",
     "description": "Bayern 3-5 Slavia Praha, Champions League, 8 Dec 2026. A 40-game home run ended. Guess the year of the last defeat.\nSources: ESPN (8 Dec 2026); Al Jazeera (8 Dec 2026); TimesLIVE/Reuters (9 Dec 2026); Flashscore (8 Dec 2026).",
     "pinned": "Which did you pick: A, B or C? Tell me why.",
     "tags": ["Bayern Munich", "Slavia Prague", "Kompany", "Champions League", "Jurasek", "football quiz", "shorts"]},
    {"format": "news/record + quiz", "logline": "Слáвія з 1 очком розбиває Баварію 5-3 і обриває 40-матчеву домашню серію з 2013; глядач угадує рік.",
     "why_new": "Slavia/Bayern 5-3 у каналі не було; Kompany в заголовку вперше.",
     "dedup_checked": ["Slavia", "Kompany", "Jurasek"]},
    quiz={"type": "date_or_count", "question": "WHEN DID BAYERN LAST LOSE AT HOME IN THIS STAGE?", "question_short": "BAYERN: LAST HOME LOSS?",
          "options": [{"key": "A", "text": "2013"}, {"key": "B", "text": "2017"}, {"key": "C", "text": "2020"}],
          "correct": "A", "answer_text": "2013", "answer_spoken": ["twenty thirteen", "2013", "thirteen years"],
          "answer_source": "ESPN, 8 Dec 2026", "answer_sub": "Bayern 2-3 Man City, Dec 2013"},
))

# ---------------------------------------------------------------- v15_03 Raphinha 100 (QUIZ, correct A)
S.append(story(
    "v15_03", "Raphinha: 100 Barcelona goals. Guess how many came under Flick", "RAPHINHA 100",
    {"text": "RAPHINHA: 100.", "source": "ESPN", "date": "2026-12-05"},
    "CONFIRMED", "2026-12-05", "dot-tech-house-vibes", 4.3,
    "V3 CENTURY SPLIT BAR", "volt", "#D4FF3A",
    "One horizontal 100-segment bar fills during the hook; before the reveal it is split into two unlabeled "
    "blocks (BEFORE FLICK / FLICK) with the sizes hidden; the reveal snaps the split to 20|80.",
    [
        L("claim", "Raphinha just reached one hundred Barcelona goals.",
          [shot("01", "LaLiga official highlights, Barcelona 4-1 Celta, 5 Dec 2026", "Raphinha's 100th goal, finish + arms-out celebration", "second half")],
          hero={"word": "100", "kicker": "Barcelona goals", "sub": "ESPN · 5 Dec 2026", "src": "s1", "at_word": "hundred"},
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["hundred"]),
        L("quiz_q", "How many came under Hansi Flick? A, eighty. B, sixty-four. C, fifty.", hi=["Flick"], shots=
          [shot("02", "FC Barcelona official media", "Flick on the touchline, clapping", "5 Dec 2026")],
          sfx=[("ui_tick", "at A/B/C", "option rows", -28)]),
        L("story", "He came off the bench against Celta and scored twice. Now rewind to twenty twenty-two. A Leeds winger, a big fee, and lots of doubts.",
          [shot("03", "FC Barcelona official archive", "Raphinha unveiling at Camp Nou, July 2022", "2022")],
          trans=("halftone", "music dips (flashback)", 8), hi=["Leeds", "doubts"]),
        L("story", "His first two seasons were fine, not special. The transfer rumours never stopped.",
          [shot("04", "FC Barcelona official archive", "Raphinha substituted, walks off head down (2023-24)", "2023-24")],
          hi=["fine", "rumours"]),
        L("story", "Then Hansi Flick arrived, moved him inside and later gave him the captain's armband.",
          [shot("05", "FC Barcelona official media", "Flick and Raphinha embrace after a 2024-25 win", "2024-25"),
           shot("06", "FC Barcelona official media", "Raphinha wearing the captain's armband, close-up", "2026-27")],
          trans=("blur_to_text", "riser into the drop", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["Flick", "armband"]),
        L("story", "Three days after goal one hundred, he scored the winner against Manchester City.",
          [shot("07", "UEFA official highlights, Barcelona 2-1 Man City, 8 Dec 2026", "Raphinha winner (78'), slots in from the right", "78'")],
          hero={"word": "2-1", "kicker": "v Man City", "sub": "Al Jazeera · 8 Dec 2026", "src": "s3", "at_word": "winner"},
          trans=("streak", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "streak transition", -22)],
          hi=["winner", "City"]),
        L("story", "Erling Haaland had just scored for City. Raphinha answered five minutes later.",
          [shot("08", "UEFA official highlights", "Haaland equaliser (73'), finish", "73'"),
           shot("09", "UEFA official highlights", "Raphinha celebration with Fermín in front of fans", "78'")],
          hero={"word": "5 min", "kicker": "73' → 78'", "sub": "Sky Sports · 8 Dec 2026", "src": "s4", "at_word": "five"},
          sfx=[("crowd_swell", "0.4 s before Raphinha celebration cut", "real celebration in frame", -22)],
          hi=["Haaland", "five minutes"]),
        L("lock_in", "Lock in your answer.",
          [shot("10", "LaLiga official highlights", "Raphinha points to the sky after goal 100, freeze + push-in", "5 Dec 2026")]),
        L("think", "", [shot("10", "same", "freeze continues", "5 Dec 2026", freeze_continue=True)]),
        L("reveal", hi=["Eighty", "twenty"], vo="The answer is A. Eighty, in one hundred and nine games under Flick. Before him? Only twenty.",
          shots=[shot("11", "typographic card (no footage)", "split bar snaps to 20 | 80", "gfx")],
          hero={"word": "80", "kicker": "Under Flick", "sub": "ESPN · 5 Dec 2026", "src": "s1", "at_word": "Eighty"},
          sfx=[("card_ding", "reveal -0.15 s", "correct answer", -16)]),
        L("closer", "Is Raphinha Barcelona's most important player right now?",
          [shot("01", "LaLiga official highlights", "echo of frame 1 (loop)", "second half", echo_of_frame1=True)]),
    ],
    [
        src("s1", "100 Barcelona goals v Celta; 80 in 109 games under Flick after 20 in first two seasons", "ESPN", "https://www.espn.com/soccer/story/_/id/50696828/hansi-flick-raphinha-barcelona-celta-vigo", "2026-12-05", True),
        src("s2", "Came off the bench, scored twice, 4-1 v Celta", "Livescore", "https://www.livescore.com/en/news/football/laliga/raphinha-reaches-100-bara-goals-off-the-bench-as-barcelona-beat-celta-vigo-4-1-sempre-bara/", "2026-12-05"),
        src("s3", "Raphinha winner, Barcelona 2-1 Man City", "Al Jazeera", "https://aljazeera.com/sports/2026/12/8/raphinha-hands-barcelona-champions-league-win-over-man-city", "2026-12-08", True),
        src("s4", "Haaland 73', Raphinha 78'", "Sky Sports report", "https://skysports.com/football/barcelona-vs-manchester-city/report/577689", "2026-12-08"),
    ],
    {"title": "Raphinha: 100 Barcelona goals. Guess how many came under Flick",
     "description": "Raphinha reached 100 Barcelona goals v Celta (5 Dec 2026) and beat Man City three days later. How many came under Hansi Flick?\nSources: ESPN (5 Dec 2026); Livescore (5 Dec 2026); Al Jazeera (8 Dec 2026); Sky Sports (8 Dec 2026).",
     "pinned": "Which did you pick: A, B or C? Tell me why.",
     "tags": ["Raphinha", "Barcelona", "Hansi Flick", "LaLiga", "Champions League", "football quiz", "shorts"]},
    {"format": "personal story / milestone + quiz", "logline": "Рафінья: 100 голів за Барсу, з них 80 при Фліку; глядач угадує частку Фліка.",
     "why_new": "Опубліковано лише v12 'Raphinha hat-trick / Ballon d'Or market'; кут '100 голів і ефект Фліка' новий.",
     "dedup_checked": ["Raphinha", "Flick", "100 goals"]},
    quiz={"type": "number", "question": "HOW MANY CAME UNDER FLICK?", "question_short": "RAPHINHA: FLICK GOALS?",
          "options": [{"key": "A", "text": "80"}, {"key": "B", "text": "64"}, {"key": "C", "text": "50"}],
          "correct": "A", "answer_text": "80", "answer_spoken": ["eighty", "80", "twenty in his first", "only twenty"],
          "answer_source": "ESPN, 5 Dec 2026", "answer_sub": "80 in 109 games under Flick"},
))

# ---------------------------------------------------------------- v15_04 Haaland chess (QUIZ, correct B)
S.append(story(
    "v15_04", "Haaland earned $85M in 2026. Guess which game he bought into", "HAALAND, INC.",
    {"text": "$85 MILLION. NOT ALL ON FOOTBALL.", "source": "Sports Illustrated (Forbes figure)", "date": "2026-12-08"},
    "REPORTED", "2026-12-08", "dot-brainiac", 6.3,
    "V4 PORTFOLIO MOSAIC → BOARD", "champagne", "#C9A24B",
    "Brand tiles (headphones, watch, card, Viking shield) slide into a 3x3 portfolio mosaic; on the reveal the "
    "mosaic flips into an 8x8 board pattern. No board, piece or square motif appears before the reveal.",
    [
        L("claim", "Haaland earned about eighty-five million dollars this year.",
          [shot("01", "Man City official highlights, Dec 2026", "Haaland goal celebration, the 'meditation' pose", "Dec 2026")],
          hero={"word": "$85M", "kicker": "2026 earnings", "sub": "Forbes via SI · 8 Dec 2026", "src": "s1", "at_word": "eighty-five"},
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["eighty-five million"]),
        L("quiz_q", "Which game did he invest in? A, poker. B, chess. C, padel.", hi=["game"], shots=
          [shot("02", "Norway Chess / FIDE press video, Mar 2026", "Haaland at the investor press event, smiling, wide (no board in frame)", "Mar 2026")],
          sfx=[("ui_tick", "at A/B/C", "option rows", -28)]),
        L("story", "That is the Forbes figure, and not all of it is football. His face sells Beats headphones, Breitling watches and Visa cards.",
          [shot("03", "Breitling official campaign film (brand channel)", "Haaland close-up with watch, studio light", "2025-26"),
           shot("04", "Beats official ad (brand channel)", "Haaland wearing headphones, walking", "2025-26")],
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["Beats", "Breitling", "Visa"]),
        L("story", "He even has his own investment company. Its name? Pillage. Very Viking.",
          [shot("05", "typographic card (no footage)", "PILLAGE 3 AS company card, shield icon", "gfx")],
          hero={"word": "PILLAGE", "kicker": "His investment firm", "sub": "SI · 8 Dec 2026", "src": "s1", "at_word": "Pillage"},
          trans=("card", "music break 1 bar", 6), hi=["Pillage", "Viking"]),
        L("story", "This year he co-founded a firm with Norwegian businessman Morten Borge. Its first big move: a stake in a tournament company back home.",
          [shot("06", "Norway Chess / FIDE press video, Mar 2026", "Haaland and Morten Borge shake hands at the announcement", "Mar 2026")],
          hero={"word": "2026", "kicker": "New firm", "sub": "FIDE · Mar 2026", "src": "s2", "at_word": "year"},
          trans=("dot_wipe", "music lift into drop", 6), sfx=[("camera_shutter", "press-photo frame", "press photo appears", -22)],
          hi=["co-founded", "stake"]),
        L("story", "The new world tour starts in twenty twenty-seven. Four events a season, and at least two point seven million dollars in prizes.",
          [shot("07", "typographic card (no footage)", "TOUR 2027 · 4 EVENTS · $2.7M+ prize card", "gfx")],
          hero={"word": "$2.7M", "kicker": "Prize pool per year (min.)", "sub": "FIDE / AP · Mar 2026", "src": "s3", "at_word": "two"},
          hi=["twenty twenty-seven", "million"]),
        L("story", "No sprinting, no tackles. Just thinking.",
          [shot("08", "Man City official highlights, Dec 2026", "Haaland sprint in behind, full speed", "Dec 2026")],
          trans=("whip_blur", "stop-hit (silence 0.3 s) before 'Just thinking'", 4), hi=["Just thinking"]),
        L("lock_in", "Lock in your answer.",
          [shot("09", "Man City official media", "Haaland thinking pose on the bench, freeze + push-in", "Dec 2026")]),
        L("think", "", [shot("09", "same", "freeze continues", "Dec 2026", freeze_continue=True)]),
        L("reveal", hi=["Chess"], vo="The answer is B. Chess. The man who never stops running bought into a game where you sit still for hours.",
          shots=[shot("10", "Norway Chess / FIDE press video, Mar 2026", "Haaland moving a piece at the launch board", "Mar 2026")],
          hero={"word": "CHESS", "kicker": "Norway Chess · Chess Mates", "sub": "FIDE · Mar 2026", "src": "s2", "at_word": "Chess"},
          sfx=[("card_ding", "reveal -0.15 s", "correct answer", -16)]),
        L("closer", "Would you watch Haaland play chess?",
          [shot("01", "Man City official highlights, Dec 2026", "echo of frame 1 (loop)", "Dec 2026", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Forbes puts Haaland's 2026 earnings at $85m; Beats, Breitling, Visa; investment company Pillage 3 AS", "Sports Illustrated", "https://si.com/soccer/in-2026-erling-haaland-conquered-the-world", "2026-12-08", True),
        src("s2", "Haaland co-founded Chess Mates with Morten Borge; significant owner of Norway Chess", "FIDE press release", "https://www.fide.com/erling-haaland-invests-in-norway-chess-to-launch-the-new-total-chess-world-championship-tour/", "2026-03-20", True),
        src("s3", "Total Chess tour launches 2027; four events a season; minimum $2.7m prize pool", "AP via WTOP", "https://wtop.com/news/2026/03/check-out-soccer-star-erling-haalands-latest-business-venture-in-chess/", "2026-03-20"),
    ],
    {"title": "Haaland earned $85M in 2026. Guess which game he bought into",
     "description": "Forbes puts Erling Haaland's 2026 earnings at about $85m (via Sports Illustrated, 8 Dec 2026). Beyond the ads, he co-founded an investment firm in March 2026. Which game?\nSources: Sports Illustrated (8 Dec 2026); FIDE press release (Mar 2026); AP via WTOP (Mar 2026). Not an ad: no brand paid for this video.",
     "pinned": "Which did you pick: A, B or C? Tell me why.",
     "tags": ["Haaland", "Erling Haaland", "Manchester City", "football business", "Norway", "football quiz", "shorts"]},
    {"format": "players' business / brand + quiz", "logline": "Бізнес Голанда: $85M за 2026, реклама, фірма Pillage і ставка в шахи; глядач угадує гру.",
     "why_new": "Голанд у каналі лише про голи/контракт/Golden Boot; бізнес-кут (шахи) новий.",
     "dedup_checked": ["Haaland", "chess", "Forbes", "Pillage"]},
    quiz={"type": "who", "question": "WHICH GAME DID HAALAND INVEST IN?", "question_short": "HAALAND INVESTED IN?",
          "options": [{"key": "A", "text": "POKER"}, {"key": "B", "text": "CHESS"}, {"key": "C", "text": "PADEL"}],
          "correct": "B", "answer_text": "CHESS", "answer_spoken": ["chess"],
          "answer_source": "FIDE, Mar 2026", "answer_sub": "Chess Mates → Norway Chess"},
))

# ---------------------------------------------------------------- v15_05 KMI panel (QUIZ, correct C)
S.append(story(
    "v15_05", "Gyökeres handball at 96': guess how the panel voted", "THE PANEL VERDICT",
    {"text": "TWO WRONG CALLS. ONE POINT KEPT.", "source": "ESPN", "date": "2026-12-09"},
    "OFFICIAL", "2026-12-09", "drill-king-paranoia", 0.0,
    "V5 TRIBUNAL LIGHTS", "magenta", "#FF3DA8",
    "Five panel seats as dark pill lights across the top; during the story they stay unlit; on the reveal they "
    "light one by one (sound: one ui_tick for the whole row). Freeze-frames get a VAR-style scan line.",
    [
        L("claim", "Two wrong calls saved Arsenal a point.",
          [shot("01", "Premier League official highlights, Arsenal 2-2 Man City, 29 Nov 2026", "Gyökeres arm block in the box, 96', frozen frame", "90+6'")],
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["Two wrong calls"]),
        L("quiz_q", "How did the panel vote on Gyökeres' handball? A, three-two. B, four-one. C, five-nil.", hi=["panel"], shots=
          [shot("02", "Premier League official highlights", "City players surround referee John Brooks", "90+6'")],
          sfx=[("ui_tick", "at A/B/C", "option rows", -28)]),
        L("story", "Not a fan's opinion: the official panel's verdict. Arsenal against City, twenty-ninth of November. It finished two-two.",
          [shot("03", "Premier League official highlights", "Emirates wide shot, teams line up", "pre-match")],
          hero={"word": "2-2", "kicker": "29 Nov 2026", "sub": "Al Jazeera · 29 Nov 2026", "src": "s2", "at_word": "two-two"},
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)], hi=["two-two"]),
        L("story", "Arsenal's second goal came from Jurriën Timber, just after Gabriel had challenged Donnarumma.",
          [shot("04", "Premier League official highlights", "Gabriel and Donnarumma contact at the set piece", "late"),
           shot("05", "Premier League official highlights", "Timber finish and celebration", "late")],
          trans=("dot_wipe", "music lift", 6), hi=["Timber", "Donnarumma"]),
        L("story", "Then, in the ninety-sixth minute, a City shot hit Gyökeres' arm. No penalty. VAR said natural position.",
          [shot("06", "Premier League official highlights", "City shot blocked by Gyökeres' raised right arm, replay angle", "90+6'"),
           shot("07", "Premier League official highlights", "VAR check graphic-free shot of referee listening to earpiece", "90+6'")],
          hero={"word": "96'", "kicker": "No penalty", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "ninety-sixth"},
          trans=("zoom_punch", "stop-hit on 'No penalty'", 4),
          sfx=[("impact_hit", "on 'No penalty' -0.15 s", "the twist", -18)], hi=["ninety-sixth", "No penalty"]),
        L("story", "City fumed. Their coach Enzo Maresca said he was waiting for an apology.",
          [shot("08", "Man City official post-match", "Maresca press conference, 1.5 s, captioned", "post-match")],
          trans=("streak", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "streak", -22)], hi=["apology"]),
        L("story", "The result stays two-two. Arsenal are still top, four points clear.",
          [shot("09", "Premier League official highlights", "Arteta and Arsenal players applaud fans at full time", "full time")],
          hero={"word": "+4", "kicker": "Arsenal top", "sub": "ESPN table · 11 Dec 2026", "src": "s4", "at_word": "four"},
          hi=["still top", "four points"]),
        L("lock_in", "Lock in your answer.",
          [shot("10", "Premier League official highlights", "Gyökeres looks at his arm, freeze + push-in", "90+6'")]),
        L("think", "", [shot("10", "same", "freeze continues", "90+6'", freeze_continue=True)]),
        L("reveal", hi=["Five-nil"], vo="The answer is C. Five-nil: a clear penalty. And the Timber goal? Four votes to one: it should not have counted.",
          shots=[shot("11", "typographic card (no footage)", "five panel lights all on: 5-0; second row 4-1", "gfx")],
          hero={"word": "5-0", "kicker": "Panel vote", "sub": "Premier League KMI panel via ESPN · 9 Dec 2026", "src": "s1", "at_word": "Five-nil"},
          sfx=[("card_ding", "reveal -0.15 s", "correct answer", -16)]),
        L("closer", "Should these panels be able to change results?",
          [shot("01", "Premier League official highlights", "echo of frame 1 (loop)", "90+6'", echo_of_frame1=True)]),
    ],
    [
        src("s1", "KMI panel: Gyökeres handball should have been a penalty (5-0); Timber goal should have been ruled out for Gabriel foul on Donnarumma (4-1); handball in 96th minute", "ESPN", "https://www.espn.com/soccer/story/_/id/50730607/man-city-arsenal-gyokeres-var", "2026-12-09", True),
        src("s2", "Arsenal 2-2 Man City at the Emirates, 29 Nov 2026; VAR ruled natural position", "Al Jazeera", "https://www.aljazeera.com/sports/2026/11/29/arsenal-survive-var-controversy-to-rescue-stormy-2-2-draw-with-man-city", "2026-11-29", True),
        src("s3", "Maresca waiting for an apology", "Irish News (PA)", "https://www.irishnews.com/sport/soccer/enzo-maresca-waiting-for-apology-over-decision-in-man-citys-draw-at-arsenal-SGML2CGWXFMMNCO3C3HX2DHDV4", "2026-11-30"),
        src("s4", "Arsenal 31, Man City 27 after 14 games", "ESPN standings", "https://www.espn.com/soccer/standings/_/league/eng.1", "2026-12-11"),
    ],
    {"title": "Gyökeres handball at 96': guess how the panel voted",
     "description": "The Premier League's Key Match Incidents panel reviewed Arsenal 2-2 Man City (29 Nov 2026). Two calls were wrong. Guess the handball vote. The result does not change.\nSources: ESPN (9 Dec 2026); Al Jazeera (29 Nov 2026); Irish News/PA (30 Nov 2026); ESPN table (11 Dec 2026).",
     "pinned": "Which did you pick: A, B or C? Tell me why.",
     "tags": ["Gyokeres", "Arsenal", "Manchester City", "VAR", "Premier League", "Donnarumma", "football quiz", "shorts"]},
    {"format": "conflict / officiating + quiz", "logline": "Офіційна панель визнала дві помилки в Арсенал-Сіті; глядач угадує, як голосували за руку Дьокереша.",
     "why_new": "Опублікований Arsenal-контент — про серію пенальті і таблицю; рішення KMI-панелі ніде не було.",
     "dedup_checked": ["Gyokeres", "KMI", "Timber", "Maresca"]},
    quiz={"type": "outcome", "question": "HOW DID THE PANEL VOTE ON THE HANDBALL?", "question_short": "HANDBALL VOTE?",
          "options": [{"key": "A", "text": "3-2"}, {"key": "B", "text": "4-1"}, {"key": "C", "text": "5-0"}],
          "correct": "C", "answer_text": "5-0", "answer_spoken": ["five-nil", "5-0", "unanimous", "five votes"],
          "answer_source": "ESPN, 9 Dec 2026", "answer_sub": "KMI panel: penalty should have been given"},
))

# ---------------------------------------------------------------- v15_06 Porto at Anfield (no quiz)
S.append(story(
    "v15_06", "Wirtz scored at Anfield. Porto still won in England for the 1st time", "LIVERPOOL 1-2 PORTO",
    {"text": "PORTO HAD NEVER WON IN ENGLAND.", "source": "ESPN", "date": "2026-12-09"},
    "CONFIRMED", "2026-12-09", "orch-killers", 14.0,
    "V6 FLIGHT-PATH STAMP", "ember", "#FF5620",
    "A dotted flight path Porto → Liverpool draws across a dark map on the hook; a passport-style stamp "
    "'FIRST WIN IN ENGLAND' lands on the winner beat (stamp_thud); minute markers 60' 80' 89' pin onto a timeline rail.",
    [
        L("claim", "Porto had never won a game in England. Never. Then they went to Anfield.",
          [shot("01", "UEFA official highlights, Liverpool 1-2 Porto, 9 Dec 2026", "Borja Sainz winner hits the net, Porto bench sprints", "89'")],
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["never", "Anfield"]),
        L("story", "Florian Wirtz scored first, on the hour. His eighth goal in nine games.",
          [shot("02", "UEFA official highlights", "Wirtz opener (60'), finish into far corner", "60'")],
          hero={"word": "8 in 9", "kicker": "Wirtz", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "eighth"},
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["Wirtz", "eighth"]),
        L("story", "Liverpool fans did the maths. Win this, and the top eight is right there.",
          [shot("03", "UEFA official highlights", "Kop celebrating the opener, scarves up", "60'")],
          sfx=[("crowd_swell", "0.4 s before the Kop shot", "real crowd in frame", -22)], hi=["top eight"]),
        L("story", "Eighty minutes. Pepê shoots, it flicks off Trey Nyoni, and Alisson is going the wrong way.",
          [shot("04", "UEFA official highlights", "Pepê shot deflects off Nyoni, Alisson wrong-footed", "80'")],
          hero={"word": "80'", "kicker": "Deflection", "sub": "Flashscore · 9 Dec 2026", "src": "s2", "at_word": "Eighty"},
          trans=("zoom_punch", "music lift", 6), hi=["Pepê", "wrong way"]),
        L("story", "One-one. Then Porto send on Borja Sainz.",
          [shot("05", "UEFA official highlights", "Sainz waits at the touchline for the substitution", "~85'")],
          hi=["Borja Sainz"]),
        L("story", "Minute eighty-nine. Sainz finds the corner. | Silence at Anfield, except for one small corner full of Porto fans.",
          [shot("06", "UEFA official highlights", "Sainz strike from the edge of the box into the corner", "89'"),
           shot("07", "UEFA official highlights", "Porto away end celebrating, Anfield stands still", "89'")],
          hero={"word": "89'", "kicker": "Sainz", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "eighty-nine"},
          trans=("whip_blur", "stop-hit: music cut on the '|' pause", 4),
          sfx=[("stamp_thud", "on 'Silence' stamp graphic", "FIRST WIN IN ENGLAND stamp lands", -18)],
          hi=["eighty-nine", "Silence"]),
        L("story", "It is Porto's first ever win in England. Liverpool drop to seventh in the Champions League table.",
          [shot("08", "UEFA official highlights", "Porto players hug in a circle at full time", "full time")],
          hero={"word": "7th", "kicker": "Liverpool in the UCL", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "seventh"},
          trans=("streak", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "streak", -22)], hi=["first ever", "seventh"]),
        L("story", "Andoni Iraola wanted a statement night. He got one, just the wrong way round.",
          [shot("09", "UEFA official highlights", "Iraola on touchline, hands on head", "late")],
          hi=["statement", "wrong way round"]),
        L("closer", "Was it a lucky deflection, or did Porto deserve it?",
          [shot("01", "UEFA official highlights", "echo of frame 1 (loop)", "89'", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Liverpool 1-2 Porto: Wirtz 60' (8th goal in 9 games), Pepê 80', Sainz 89'; Porto's first ever win in England; Liverpool seventh", "ESPN live", "https://www.espn.com/soccer/story/_/id/50733129/liverpool-porto-live-champions-league-updates", "2026-12-09", True),
        src("s2", "Pepê shot deflected off Trey Nyoni past Alisson; first away win on English soil", "Flashscore", "https://www.flashscore.com/news/soccer-champions-league-porto-pull-off-late-turnaround-to-stun-liverpool-at-anfield/SlHlvdml/", "2026-12-09", True),
        src("s3", "Iraola is Liverpool manager (post-match context)", "ESPN", "https://www.espn.com/soccer/story/_/id/50739618/virgil-van-dijk-injury-andoni-iraola-liverpool", "2026-12-10"),
    ],
    {"title": "Wirtz scored at Anfield. Porto still won in England for the 1st time",
     "description": "Liverpool 1-2 Porto, Champions League, 9 Dec 2026: Wirtz 60', Pepê 80', Sainz 89'. Porto's first ever win in England.\nSources: ESPN (9 Dec 2026); Flashscore (9 Dec 2026); ESPN (10 Dec 2026).",
     "pinned": "Lucky deflection or deserved? Porto fans, where were you watching from?",
     "tags": ["Wirtz", "Liverpool", "Porto", "Anfield", "Champions League", "Borja Sainz", "shorts"]},
    {"format": "news/history first (no quiz)", "logline": "Порту вперше в історії виграє в Англії: Вірц забиває, але 80' і 89' перевертають матч.",
     "why_new": "Опублікований Wirtz-кут — серія 7 матчів і Челсі; історичний перший виграш Порту в Англії новий.",
     "dedup_checked": ["Porto", "Wirtz", "Sainz", "Iraola"]},
))

# ---------------------------------------------------------------- v15_07 Old Trafford stadium (no quiz)
S.append(story(
    "v15_07", "United are 19th. Lord Coe says the 100,000-seat stadium still happens", "THE £2BN QUESTION",
    {"text": "19TH IN THE LEAGUE. 100,000 SEATS.", "source": "ESPN (PA)", "date": "2026-12-09"},
    "REPORTED", "2026-12-09", "synth-cyberpunk-city", 2.2,
    "V7 BLUEPRINT vs TABLE", "ice", "#6FD3FF",
    "Cyan architect blueprint lines draw the stadium bowl over dark footage; a live league-table strip pinned "
    "at 19th slides in from the right on every United fact. Split-screen blueprint | table on the roast line.",
    [
        L("claim", "Manchester United are nineteenth. Their new stadium will still have one hundred thousand seats.",
          [shot("01", "Manchester United official stadium reveal film (Foster + Partners render), Mar 2025", "Render flythrough: bowl from above, crowd lit", "render")],
          hero={"word": "100,000", "kicker": "Seats", "sub": "ESPN (PA) · 9 Dec 2026", "src": "s1", "at_word": "hundred"},
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["nineteenth", "hundred thousand"]),
        L("story", "Lord Sebastian Coe, the Olympic legend, leads the Old Trafford regeneration task force.",
          [shot("02", "Manchester United / task force press footage", "Lord Coe at the Old Trafford regeneration briefing", "2025-26")],
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["Sebastian Coe", "task force"]),
        L("story", "Asked if relegation would change the plan, he said: | No, it doesn't.",
          [shot("03", "typographic card (no footage)", "quote card: 'NO, IT DOESN'T.' — Lord Coe to MEN", "gfx")],
          trans=("card", "music dips to -4 dB on the quote pause", 6),
          sfx=[("stamp_thud", "quote card lands", "quote stamp", -18)], hi=["No, it doesn't"]),
        L("story", "Industry estimates put the bill at around two billion pounds. The club has not confirmed a figure.",
          [shot("04", "Manchester United official stadium reveal film", "Render: exterior canopy and masts at night", "render")],
          hero={"word": "£2BN", "kicker": "Estimate (not confirmed)", "sub": "Football Ground Guide · Dec 2026", "src": "s2", "at_word": "two"},
          trans=("dot_wipe", "music lift", 6), hi=["two billion", "not confirmed"]),
        L("story", "Norman Foster's team is designing it. The wider project promises fifteen thousand new homes.",
          [shot("05", "Manchester United official stadium reveal film", "Foster + Partners render: regeneration district aerial", "render")],
          hero={"word": "15,000", "kicker": "New homes", "sub": "ESPN (PA) · 9 Dec 2026", "src": "s1", "at_word": "fifteen"},
          hi=["Foster's", "fifteen thousand"]),
        L("story", "The target opening is the twenty thirty season. | Right now, United have gone seventeen games without a clean sheet. A club record.",
          [shot("06", "Premier League official highlights, Dec 2026", "United concede: ball past the keeper, defenders appeal", "Dec 2026"),
           shot("07", "Premier League official highlights, Dec 2026", "United defender on his knees after another goal against", "Dec 2026")],
          hero={"word": "17", "kicker": "Games, no clean sheet", "sub": "ESPN · 10 Dec 2026", "src": "s3", "at_word": "seventeen"},
          trans=("split_move", "stop-hit on the '|' pause", 6),
          sfx=[("crowd_groan", "goal-against frame", "real goal against in frame", -22)], hi=["seventeen", "club record"]),
        L("story", "So the stands are getting bigger while the defence keeps getting thinner.",
          [shot("08", "Old Trafford exterior, official club b-roll", "Old Trafford East Stand, slow tilt up", "b-roll")],
          hi=["bigger", "thinner"]),
        L("story", "The task force's full recommendation is due around the end of the year.",
          [shot("09", "Manchester United official stadium reveal film", "Render: crowd entering the new bowl, low angle", "render")],
          hi=["end of the year"]),
        L("closer", "Build the stadium first, or fix the team first?",
          [shot("01", "Manchester United official stadium reveal film", "echo of frame 1 (loop)", "render", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Coe: stadium goes ahead even if relegated; 100,000 seats; 15,000 homes; Norman Foster designs", "ESPN (PA)", "https://www.espn.com/soccer/story/_/id/50729832/man-united-old-trafford-lord-coe", "2026-12-09", True),
        src("s2", "Coe quote 'No, it doesn't' (to MEN); ~£2bn industry estimate, club has not committed to a figure; target 2030/31; recommendation due towards end of year", "Football Ground Guide", "https://footballgroundguide.com/news/sebastian-coe-reveals-whether-man-utd-relegation-would-actually-affect-new-2bn-stadium-plans.html", "2026-12-09", True),
        src("s3", "United 19th after 14 games; club-record 17 games without a clean sheet", "ESPN", "https://www.espn.com/soccer/story/_/id/50715981/man-united-january-transfers-mauricio-pochettino", "2026-12-10"),
    ],
    {"title": "United are 19th. Lord Coe says the 100,000-seat stadium still happens",
     "description": "Lord Coe says relegation would not stop Manchester United's planned 100,000-seat stadium (ESPN/PA, 9 Dec 2026). Cost: about £2bn by industry estimates; the club has not confirmed a figure.\nSources: ESPN/PA (9 Dec 2026); Football Ground Guide (Dec 2026); ESPN (10 Dec 2026).",
     "pinned": "Stadium first or squad first? Pick one.",
     "tags": ["Manchester United", "Old Trafford", "Lord Coe", "new stadium", "Premier League", "football business", "shorts"]},
    {"format": "business / club project (no quiz)", "logline": "МЮ 19-й, але Коу каже: стадіон на 100 000 буде навіть при вильоті.",
     "why_new": "МЮ-контент каналу — про таблицю/тренерів; стадіон і Коу ніде не було.",
     "dedup_checked": ["Old Trafford", "Coe", "100,000", "stadium"]},
))

# ---------------------------------------------------------------- v15_08 Mbappe 28 points (no quiz)
S.append(story(
    "v15_08", "Mbappé lost the Ballon d'Or by 28 points. Now: 'Kane deserved it'", "THE 28-POINT GAP",
    {"text": "28 POINTS.", "source": "TNT Sports / SI", "date": "2026-10-27"},
    "REPORTED", "2026-12-10", "dot-digital-clouds", 20.0,
    "V8 PHOTO-FINISH", "champagne", "#C9A24B",
    "A vertical photo-finish line splits the frame: Kane left, Mbappé right, two point totals racing up on an "
    "odometer and stopping 28 apart; slit-scan smear on transitions; one gold hairline only.",
    [
        L("claim", "Twenty-eight points. That was the gap between Kylian Mbappé and the Ballon d'Or.",
          [shot("01", "Real Madrid official media, Dec 2026", "Mbappé walks out of the tunnel, close-up", "Dec 2026")],
          hero={"word": "28", "kicker": "Points short", "sub": "TNT Sports · Oct 2026", "src": "s2", "at_word": "Twenty-eight"},
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["Twenty-eight", "Ballon d'Or"]),
        L("story", "Out of more than a thousand points each. That is basically a photo finish.",
          [shot("02", "Ballon d'Or 2026 ceremony official stream (France Football)", "Wide shot of the ceremony stage in London", "26 Oct 2026")],
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["photo finish"]),
        L("story", "Harry Kane got one thousand and fifty-five. Mbappé got one thousand and twenty-seven.",
          [shot("03", "typographic card (no footage)", "photo-finish odometer 1055 | 1027", "gfx")],
          hero={"word": "1055–1027", "kicker": "Kane v Mbappé", "sub": "TNT Sports · Oct 2026", "src": "s2", "at_word": "fifty-five"},
          trans=("split_move", "mech_roll under the counters", 6),
          sfx=[("mech_roll", "counter roll start", "odometer digits roll", -24)], hi=["Kane", "Mbappé"]),
        L("story", "Weeks later, Mbappé finally spoke about it on American TV. His verdict: | Harry Kane deserved it.",
          [shot("04", "CBS Sports interview clip (official channel), Dec 2026", "Mbappé seated interview, 1.5 s, captioned", "Dec 2026")],
          trans=("card", "music dips for the quote", 6),
          sfx=[("camera_shutter", "quote card appears", "interview quote card", -22)], hi=["Harry Kane deserved it"]),
        L("story", "He admitted he was sad the night after. Fair. Kane had scored seventy-three goals in a season, the most since Messi's eighty-two.",
          [shot("05", "Bundesliga / FC Bayern official highlights 2025-26", "Kane penalty-box finish, celebration", "2025-26"),
           shot("06", "FC Bayern official media", "Kane lifting the Ballon d'Or trophy on stage", "26 Oct 2026")],
          hero={"word": "73", "kicker": "Kane's season", "sub": "Al Jazeera · Sep 2026", "src": "s3", "at_word": "seventy-three"},
          trans=("dot_wipe", "music lift", 6),
          sfx=[("applause", "trophy-lift frame", "award moment in frame", -24)], hi=["sad", "seventy-three"]),
        L("story", "Lamine Yamal finished third. Two strikers and a teenager on the podium.",
          [shot("07", "Ballon d'Or 2026 ceremony official stream", "Yamal on stage receiving the third-place applause", "26 Oct 2026")],
          hi=["Yamal", "teenager"]),
        L("story", "Even José Mourinho praised Mbappé's class and respect.",
          [shot("08", "Real Madrid TV press conference", "Mourinho at the press table, 1.2 s", "Oct 2026")],
          hi=["class and respect"]),
        L("story", "And this week Mbappé answered on the pitch, with two goals at the Emirates.",
          [shot("09", "UEFA official highlights, Arsenal 2-4 Real Madrid, 9 Dec 2026", "Mbappé solo goal finish (19'), single take", "19'")],
          trans=("streak", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "streak", -22)], hi=["two goals"]),
        L("closer", "Right winner, or wrong winner? | Kane or Mbappé?",
          [shot("01", "Real Madrid official media, Dec 2026", "echo of frame 1 (loop)", "Dec 2026", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Mbappé told CBS 'Harry Kane deserved it'; admitted he was sad the night after", "ESPN", "https://www.espn.com/soccer/story/_/id/50739884/kylian-mbappe-ballon-dor-real-madrid", "2026-12-10", True, risk="CBS interview itself not found by search on 2026-12-11; ESPN report verified by v14 research"),
        src("s2", "Kane 1055 points, Mbappé 1027 (gap 28)", "TNT Sports", "https://www.tntsports.co.uk/_sto23351566/story.shtml", "2026-10-27", True),
        src("s3", "Kane 73-goal season, most since Messi's 82 in 2011-12", "Al Jazeera", "https://aljazeera.com/sports/2026/9/18/kane-not-focused-on-ballon-dor-despite-73-goal-season", "2026-09-18"),
        src("s4", "Mourinho: Mbappé showed class and respect", "Sports Illustrated", "https://www.si.com/soccer/kylian-mbappe-2026-ballon-dor-disappointment-his-fault", "2026-10-28", risk="quote seen in search summary; confirm wording"),
        src("s5", "Mbappé brace v Arsenal, 9 Dec 2026", "ESPN", "https://www.espn.com/soccer/story/_/id/50740297/mbappe-goal-arsenal-real-madrid-champions-league", "2026-12-10"),
    ],
    {"title": "Mbappé lost the Ballon d'Or by 28 points. Now: 'Kane deserved it'",
     "description": "Kane 1055, Mbappé 1027: the 2026 Ballon d'Or gap. In December Mbappé said Kane deserved it (ESPN, 10 Dec 2026).\nSources: ESPN (10 Dec 2026); TNT Sports (Oct 2026); Al Jazeera (Sep 2026); Sports Illustrated (Oct 2026).",
     "pinned": "Kane or Mbappé: who would you have voted for?",
     "tags": ["Mbappe", "Harry Kane", "Ballon d'Or", "Real Madrid", "Bayern Munich", "Yamal", "shorts"]},
    {"format": "interview / award reaction (no quiz)", "logline": "Мбаппе програв Золотий м'яч 28 очками й тепер визнав: Кейн заслужив.",
     "why_new": "Опублікований Mbappé-контент: Golden Shoe, 7 матчів поспіль, Париж у 19; реакція на 28-очковий програш нова.",
     "dedup_checked": ["Mbappe Ballon d'Or", "28 points", "Kane deserved"]},
))

# ---------------------------------------------------------------- v15_09 Saudi 16 foreigners (no quiz)
S.append(story(
    "v15_09", "Ronaldo's league will allow 16 foreign players. He'll be 43 by then", "SAUDI RULE CHANGE",
    {"text": "10 FOREIGN STARS? NOT ENOUGH.", "source": "ESPN", "date": "2026-12-09"},
    "OFFICIAL", "2026-12-09", "trap-daylight-robbery", 34.0,
    "V9 SQUAD BOARD 16", "volt", "#D4FF3A",
    "A tactics board with 16 shirt slots fills one by one (10 lit, then 6 more in volt); a separate 3,000-minute "
    "progress ring for the young-players rule; age counter 41 → 43 on the Ronaldo beat.",
    [
        L("claim", "Saudi Arabia just decided ten foreign stars per team is not enough. The new number is sixteen.",
          [shot("01", "Saudi Pro League official highlights, Dec 2026", "Al Nassr attack: foreign stars combine for a goal", "Dec 2026")],
          hero={"word": "16", "kicker": "Foreign players", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "sixteen"},
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["not enough", "sixteen"]),
        L("story", "From the twenty twenty-eight season, every Saudi Pro League club can register sixteen foreign players.",
          [shot("02", "Saudi Pro League official media", "SPL trophy and logo wall at a league event", "2026")],
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["twenty twenty-eight", "sixteen"]),
        L("story", "That is more foreigners than a full starting eleven, with five more for the bench.",
          [shot("03", "typographic card (no footage)", "squad board: 11 slots lit + 5 bench slots", "gfx")],
          trans=("card", "music lift", 6), hi=["starting eleven", "five more"]),
        L("story", "But there is a catch for the clubs. From next season, each club must give young Saudi players three thousand league minutes.",
          [shot("04", "Saudi Pro League official highlights", "Young Saudi player dribbles past a defender", "2026-27")],
          hero={"word": "3,000", "kicker": "Minutes for Saudi U23s", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "thousand"},
          trans=("dot_wipe", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "dot wipe", -22)],
          hi=["catch", "three thousand"]),
        L("story", "And from twenty twenty-eight, King's Cup teams must have four Saudis on the pitch.",
          [shot("05", "Saudi FF official highlights, King's Cup", "King's Cup match, Saudi players celebrate", "2025-26")],
          hero={"word": "4", "kicker": "Saudis on the pitch", "sub": "ESPN · 9 Dec 2026", "src": "s1", "at_word": "four"},
          hi=["King's Cup", "four"]),
        L("story", "Cristiano Ronaldo is forty-one. His Al Nassr contract runs to June twenty twenty-seven.",
          [shot("06", "Al Nassr official media, Dec 2026", "Ronaldo warm-up, close-up", "Dec 2026")],
          trans=("streak", "music break", 6), hi=["Ronaldo", "forty-one"]),
        L("story", "When the sixteen rule starts, he will be forty-three. | Knowing Ronaldo, he will still be taking the free-kicks.",
          [shot("07", "Saudi Pro League official highlights", "Ronaldo free-kick stance, the deep breath", "2026"),
           shot("08", "Saudi Pro League official highlights", "Ronaldo free-kick strike, ball flight", "2026")],
          hero={"word": "43", "kicker": "Ronaldo in 2028", "sub": "born 5 Feb 1985", "src": "s3", "at_word": "forty-three"},
          trans=("zoom_punch", "stop-hit on '|'", 4),
          sfx=[("ball_kick", "strike frame", "only if clip audio muted", -14)], hi=["forty-three", "free-kicks"]),
        L("closer", "So is this good for Saudi football, or bad for it?",
          [shot("01", "Saudi Pro League official highlights", "echo of frame 1 (loop)", "Dec 2026", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Foreign limit 10→16 from 2028-29; 3,000 combined league minutes for Saudi U23s per club from next season; four Saudis in King's Cup from 2028-29", "ESPN", "https://www.espn.com/soccer/story/_/id/50736918/saudi-pro-league-expand-foreign-players-limit-16-club", "2026-12-09", True),
        src("s2", "Ronaldo's Al Nassr contract expires June 2027", "ESPN", "https://www.espn.com/soccer/story/_/id/50326867/ac-milan-gerry-cardinale-buying-cristiano-ronaldo-al-nassr", "2026-10-30"),
        src("s3", "Ronaldo born 5 Feb 1985 (age 43 in the 2028-29 season)", "Wikipedia (player profile)", "https://en.wikipedia.org/wiki/Cristiano_Ronaldo", "2026-12-11"),
    ],
    {"title": "Ronaldo's league will allow 16 foreign players. He'll be 43 by then",
     "description": "The Saudi federation will raise the foreign-player limit from 10 to 16 from 2028-29, with new minutes rules for young Saudi players (ESPN, 9 Dec 2026).\nSources: ESPN (9 Dec 2026); ESPN (30 Oct 2026).",
     "pinned": "16 foreigners per team: good idea or not?",
     "tags": ["Ronaldo", "Cristiano Ronaldo", "Saudi Pro League", "Al Nassr", "football rules", "shorts"]},
    {"format": "league business / rule change (no quiz)", "logline": "Саудівська ліга: 16 легіонерів з 2028-29 і 3 000 хвилин для молоді; Роналду тоді буде 43.",
     "why_new": "Роналду-контент каналу — голи/рекорди/1 000; правило 16 легіонерів ніде не було; без '1 000'.",
     "dedup_checked": ["Saudi", "16 foreign", "Ronaldo 1,000 (excluded)"]},
))

# ---------------------------------------------------------------- v15_10 Luis Enrique honesty (no quiz)
S.append(story(
    "v15_10", "Luis Enrique: 'one of our worst games.' PSG still scored at 88'", "VILLA 1-1 PSG",
    {"text": "THE CHAMPIONS. 'ONE OF OUR WORST.'", "source": "Al Jazeera", "date": "2026-12-09"},
    "CONFIRMED", "2026-12-09", "dot-loner", 5.0,
    "V10 HONESTY MIC", "magenta", "#FF3DA8",
    "A single press-conference microphone silhouette sits bottom-left; quotes grow out of it as giant Anton "
    "type with a live waveform under the words; a red REC dot blinks only during the quote line.",
    [
        L("claim", "PSG are the champions of Europe. Their coach just called this one of their worst games.",
          [shot("01", "UEFA official highlights, Aston Villa 1-1 PSG, 8 Dec 2026", "Luis Enrique on the touchline, arms out in frustration", "second half")],
          sfx=[("sub_drop", "0.00", "hook title", -18)], hi=["champions", "worst"]),
        L("story", "Aston Villa against PSG, eighth of December, Champions League.",
          [shot("02", "UEFA official highlights", "Villa Park wide shot under lights, kick-off", "0'")],
          trans=("blur_to_text", "whoosh_soft", 8), sfx=[("whoosh_soft", "beat start", "blur-to-text", -22)],
          hi=["Villa", "PSG"]),
        L("story", "Leon Goretzka, now a Villa player, put the home side ahead.",
          [shot("03", "UEFA official highlights", "Goretzka goal for Villa, finish + celebration", "first goal")],
          hero={"word": "1-0", "kicker": "Villa", "sub": "Al Jazeera · 9 Dec 2026", "src": "s1", "at_word": "ahead"},
          hi=["Goretzka", "ahead"]),
        L("story", "PSG pushed and pushed. Nothing. Eighty-seven minutes gone, still losing.",
          [shot("04", "UEFA official highlights", "PSG shot saved by the Villa keeper", "second half"),
           shot("05", "UEFA official highlights", "PSG player hands on head after a miss", "~85'")],
          trans=("dot_wipe", "riser_short into the equaliser", 6),
          sfx=[("riser_short", "1.5 s before line end", "build before the twist", -24)], hi=["Nothing", "still losing"]),
        L("story", "Then Willian Pacho, a centre-back, rose for a header in the eighty-eighth minute. One-one.",
          [shot("06", "UEFA official highlights", "Pacho header from a set piece into the net", "88'")],
          hero={"word": "88'", "kicker": "Pacho", "sub": "Al Jazeera · 9 Dec 2026", "src": "s1", "at_word": "eighty-eighth"},
          trans=("zoom_punch", "stop-hit on the header", 4),
          sfx=[("crowd_swell", "0.4 s before the goal frame", "away end in frame", -22)], hi=["Pacho", "eighty-eighth"]),
        L("story", "Luis Enrique did not celebrate the point. He said it was one of the worst matches they had played.",
          [shot("07", "UEFA / PSG TV post-match interview", "Luis Enrique interview, 1.5 s, captioned", "post-match")],
          trans=("card", "music dips for the quote", 6),
          sfx=[("camera_shutter", "quote card appears", "quote card", -22)], hi=["did not celebrate", "worst matches"]),
        L("story", "PSG are still unbeaten: four wins, two draws, third in the table.",
          [shot("08", "UEFA official highlights", "PSG players walk off at full time, Dembélé in frame", "full time")],
          hero={"word": "4W 2D", "kicker": "PSG, league phase", "sub": "Al Jazeera · 9 Dec 2026", "src": "s1", "at_word": "four"},
          trans=("streak", "whoosh_soft", 6), sfx=[("whoosh_soft", "beat start", "streak", -22)], hi=["unbeaten", "third"]),
        L("story", "And next week they fly to Qatar for the Intercontinental Cup final on the sixteenth.",
          [shot("09", "FIFA official media", "Intercontinental Cup trophy on a plinth", "Dec 2026")],
          hero={"word": "16 DEC", "kicker": "Intercontinental Cup final", "sub": "FIFA · 9 Dec 2026", "src": "s2", "at_word": "sixteenth"},
          hi=["Qatar", "sixteenth"]),
        L("story", "Brutal honesty, from a coach who just escaped with a draw.",
          [shot("10", "UEFA official highlights", "Luis Enrique handshake with Villa coach, straight face", "full time")],
          hi=["Brutal honesty"]),
        L("closer", "Is honesty like that good for a team?",
          [shot("01", "UEFA official highlights", "echo of frame 1 (loop)", "second half", echo_of_frame1=True)]),
    ],
    [
        src("s1", "Aston Villa 1-1 PSG: Goretzka scored for Villa, Pacho 88' header; Luis Enrique: 'one of the worst matches that we played'; PSG 4W 2D, third", "Al Jazeera", "https://aljazeera.com/sports/2026/12/9/psg-endure-one-of-their-worst-matches-says-luis-enrique-after-villa-draw", "2026-12-09", True),
        src("s2", "Intercontinental Cup final 16 Dec, Al Rayyan (Qatar); PSG face the Palmeiras/Sundowns winner", "FIFA", "https://inside.fifa.com/news/qatar-host-final-matches-intercontinental-cup-2026", "2026-12-09", True),
    ],
    {"title": "Luis Enrique: 'one of our worst games.' PSG still scored at 88'",
     "description": "Aston Villa 1-1 PSG, Champions League, 8 Dec 2026. Pacho equalised in the 88th minute; Luis Enrique called it one of PSG's worst matches.\nSources: Al Jazeera (9 Dec 2026); FIFA (9 Dec 2026).",
     "pinned": "Honest coach or harsh coach? What do you think?",
     "tags": ["Luis Enrique", "PSG", "Aston Villa", "Champions League", "Pacho", "Goretzka", "shorts"]},
    {"format": "interview / press-conference honesty (no quiz)", "logline": "Чемпіони Європи рятуються на 88', а Луїс Енріке каже: один із найгірших матчів.",
     "why_new": "PSG у каналі — лише фінал 5-0 (v10); матч з Віллою і цитата тренера нові.",
     "dedup_checked": ["Luis Enrique", "Villa", "Pacho", "Goretzka"]},
))


def main():
    os.makedirs(OUT, exist_ok=True)
    for d in S:
        p = os.path.join(OUT, d["id"] + ".json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        words = sum(len(re.findall(r"[A-Za-zÀ-ÿ0-9'’\-]+", l["vo"].replace("|", " "))) for l in d["lines"])
        print(f"{d['id']}: {words} words  {d['title']}")


if __name__ == "__main__":
    main()
