"""v12 story specs (verified news dossier 2026-12-05). Footage paths are relative to the football100 root; footage/NNN/cK.mp4 are legacy clips (sharp 16:9 band is cropped automatically)."""
P = "v10/production/"
MLS = P + "102/messi-back-to-back-mvp/media/mls-messi-mvp-broll.mp4"
YPRESS = P + "040/yamal-laureus-2026/media/press-original.mp4"
YAWARD = P + "040/yamal-laureus-2026/media/award-original.mp4"
CR_PRESS = P + "104/ronaldo-goal-900/media/_ydQ7fvj5us.mp4"
CR_MADRID = P + "180/ronaldo-two-hundreds/media/-YAORUfS9-k.mp4"
CR_REEL = P + "120/ronaldo-bernabeu-unveiling/media/realmadrid-original.webm"
CR_BLOOD = P + "120/ronaldo-doctors-phone/media/realmadrid-original.webm"
F = lambda n, c: f"footage/{n}/c{c}.mp4"
SKY, RED, YEL, BLU, WH, PUR, GRN, ORG = [108, 171, 221], [220, 40, 50], [250, 220, 0], [30, 80, 200], [235, 235, 245], [120, 60, 200], [0, 160, 80], [245, 130, 20]
STORIES = {}


def S(**k): STORIES[k["name"]] = k


# ------------------------------------------------------------------ 1. MESSI (pilot, redo of 012)
S(name="m012", num="012", voice="bm_george", speed=1.03, hero={"src": MLS, "t": 182}, tag=("NEWS + REPORTS", "amber"), music={"track": "126", "start": 20, "lvl": .5},
  poster={"head": ["MESSI SCORED 26", "STILL SWEPT OUT"], "hot": 1, "chips": [["26", "GOALS", "ball"], ["2028", "CONTRACT", "coin"]], "kicker": "WHAT HAPPENS NEXT?"},
  lines=[
      {"vo": "Lionel Messi scored twenty-six goals this season. And Inter Miami still got swept.", "show": "MESSI SCORED 26 GOALS. MIAMI STILL GOT SWEPT.", "shots": [{"src": MLS, "in": 182, "zoom": 1.1}, {"src": MLS, "in": 137}]},
      {"vo": "Columbus won game one three-nil. Then game two, one-nil, in stoppage time.", "show": "GAME 1: 3-0. GAME 2: 1-0 IN STOPPAGE TIME.",
       "gfx": [{"type": "score", "t": .2, "len": 3.4, "home": "COLUMBUS", "away": "INTER MIAMI", "hc": YEL, "ac": [245, 150, 190], "score": [2, 0], "label": "ROUND ONE · BEST OF 3", "comp": "MLS 2026", "scorers": [["home", "G1 3-0"], ["home", "G2 1-0 · 90+2'"]]}],
       "shots": [{"src": MLS, "in": 11}, {"src": MLS, "in": 62}], "sfx": [("whistle", 3.2, .3)]},
      {"vo": "Messi finished with twenty-six goals and seventeen assists in thirty-one league games. A second straight Golden Boot.", "show": "26 GOALS. 17 ASSISTS. 31 GAMES. 2ND STRAIGHT GOLDEN BOOT.",
       "gfx": [{"type": "player", "t": .3, "len": 3.6, "name": "LIONEL MESSI", "sub": "INTER MIAMI · MLS 2026", "avatar": P + "118/mls-guaranteed-pay/media/messi-berlin-2025.jpg", "stats": [["26", "GOALS"], ["17", "ASSISTS"], ["31", "GAMES"]]}],
       "shots": [{"src": MLS, "in": 164}, {"src": MLS, "in": 120}]},
      {"vo": "So what now? He turns forty in June.", "show": "SO WHAT NOW? HE TURNS 40 IN JUNE.", "shots": [{"src": P + "167/media/messi-20260719.jpg"}, {"src": MLS, "in": 200}]},
      {"vo": "His contract already runs to the end of the twenty twenty-eight season. Inter Miami announced that in October twenty twenty-five. Romano says he plans to see it out.", "show": "CONTRACT TO 2028: OFFICIAL SINCE OCT 2025. ROMANO: HE PLANS TO SEE IT OUT.",
       "gfx": [{"type": "transfer", "t": .5, "len": 4.2, "player": "MESSI · CONTRACT", "label": "CONTRACT WATCH", "status": "OFFICIAL", "from": ["TODAY", [30, 80, 200]], "to": ["2028 SEASON", [245, 130, 20]], "fee": "SIGNED THROUGH 2028 · OFFICIAL OCT 2025", "src": "CLUB ANNOUNCEMENT 23 OCT 2025 · ROMANO VIA WST 28 NOV"}],
       "shots": [{"src": MLS, "in": 146}, {"src": MLS, "in": 173}], "sfx": [("coins_clink", .6, .45)]},
      {"vo": "A January loan to Newell's was also reported. Romano says there are no talks.", "show": "A LOAN TO NEWELL'S? ROMANO: NO TALKS.", "shots": [{"src": MLS, "in": 209}]},
      {"vo": "Next date: the league opener against Cincinnati, on the nineteenth of February. Does he stay the best player in this league? Tell me below.", "show": "NEXT: V CINCINNATI, 19 FEB. STILL THE BEST IN MLS?", "shots": [{"src": MLS, "in": 130}, {"src": MLS, "in": 30}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 2. YAMAL vs MBAPPE market
S(name="y101", num="101", voice="bm_george", speed=1.03, hero=P + "101/media/yamal.jpg", tag=("MARKET", "cyan"), music={"track": "706", "start": 10, "lvl": .5},
  poster={"head": ["YAMAL 28%", "MBAPPÉ 32%"], "hot": 0, "chips": [["28%", "YAMAL", "star"], ["32%", "MBAPPÉ", "trophy"]], "kicker": "2027 BALLON D'OR ODDS"},
  lines=[
      {"vo": "The betting market just put Lamine Yamal four points behind Kylian Mbappé for the twenty twenty-seven Ballon d'Or.", "show": "THE MARKET HAS YAMAL 4 POINTS BEHIND MBAPPÉ FOR THE 2027 BALLON D'OR.", "shots": [{"src": YPRESS, "in": 120, "zoom": 1.15}, {"src": P + "163/media/mbappe-trophy.jpg"}]},
      {"vo": "Kalshi, fifth of December: Mbappé thirty-two percent, Yamal twenty-eight. Haaland, Kane and Dembélé, four each.", "show": "KALSHI, 5 DEC: MBAPPÉ 32%, YAMAL 28%. HAALAND, KANE, DEMBÉLÉ 4% EACH.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.8, "count": 1.2, "title": "2027 BALLON D'OR", "pill": "MARKET PRICE", "max": 40, "rows": [["MBAPPÉ", 32, [0, 229, 255]], ["YAMAL", 28, [255, 70, 150]], ["HAALAND", 4, SKY], ["KANE", 4, [230, 60, 60]], ["DEMBÉLÉ", 4, YEL]], "source": "KALSHI · 5 DEC · A PRICE, NOT A PREDICTION"}],
       "shots": [{"src": P + "040/media/yamal-2026.jpg"}, {"src": YAWARD, "in": 60}], "sfx": [("coins_clink", .4, .4)]},
      {"vo": "Polymarket, in early November, had them almost level, in the high twenties.", "show": "POLYMARKET, EARLY NOV: ALMOST LEVEL, HIGH 20s.", "shots": [{"src": YPRESS, "in": 200}, {"src": P + "040/media/yamal-2026-214.jpg"}]},
      {"vo": "October's vote tells the story. Kane won. Mbappé was second. Yamal was third, with eight hundred eighty-one points.", "show": "OCTOBER VOTE: KANE 1ST. MBAPPÉ 2ND. YAMAL 3RD, 881 POINTS.",
       "gfx": [{"type": "player", "t": .3, "len": 3.6, "name": "LAMINE YAMAL", "sub": "BARCELONA · 2026 BALLON D'OR: 3RD", "avatar": P + "040/media/yamal-2026.jpg", "stats": [["881", "POINTS"], ["3RD", "2026 RANK"]]}],
       "shots": [{"src": YAWARD, "in": 30}, {"src": YPRESS, "in": 60}]},
      {"vo": "And on the twenty-ninth of November he made it look easy. A goal in the second minute at Deportivo, then two assists for Raphinha.", "show": "29 NOV AT DEPORTIVO: A GOAL IN THE 2ND MINUTE. TWO ASSISTS FOR RAPHINHA.", "shots": [{"src": F("040", 4), "in": 3}, {"src": P + "101/media/raphinha.jpg"}]},
      {"vo": "Next test: Barcelona against Manchester City on the eighth of December.", "show": "NEXT TEST: BARCELONA V MAN CITY, 8 DEC.", "shots": [{"src": F("040", 3), "in": 5}]},
      {"vo": "Ten months to go, so treat these numbers as a mood, not a fact. Who wins it? Mbappé or Yamal?", "show": "10 MONTHS TO GO. MOOD, NOT FACT. MBAPPÉ OR YAMAL?", "shots": [{"src": YPRESS, "in": 20}, {"src": P + "040/media/yamal-2025.jpg"}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 3. ARSENAL title odds
S(name="a105", num="105", voice="bm_george", speed=1.03, hero=P + "168/gyokeres-39/media/gyokeres-2026-archive.jpg", tag=("MARKET", "cyan"), music={"track": "369", "start": 5, "lvl": .5},
  poster={"head": ["ARSENAL 75%", "4 DRAWS IN A ROW"], "hot": 1, "chips": [["75%", "TITLE ODDS", "trophy"], ["30", "POINTS", "star"]], "kicker": "TOO HIGH?"},
  lines=[
      {"vo": "Bet365 makes Arsenal favourites to win the league. Arsenal keep drawing.", "show": "BET365 MAKES ARSENAL TITLE FAVOURITES. ARSENAL KEEP DRAWING.", "shots": [{"src": F("069", 3), "in": 4}, {"src": F("094", 4), "in": 8}]},
      {"vo": "Bet365, fourth of December. Arsenal at minus three hundred, about seventy-five percent. Liverpool eighteen. City under eight.", "show": "BET365, 4 DEC: ARSENAL ABOUT 75%. LIVERPOOL 18%. CITY UNDER 8%.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.8, "count": 1.2, "title": "PREMIER LEAGUE TITLE", "pill": "MARKET PRICE", "rows": [["ARSENAL", 75, RED], ["LIVERPOOL", 18.2, [200, 30, 60]], ["MAN CITY", 7.7, SKY]], "source": "BET365 · 4 DEC · IMPLIED FROM ODDS, BEFORE MARGIN"}],
       "shots": [{"src": F("069", 4), "in": 9}, {"src": F("059", 0), "in": 6}], "sfx": [("coins_clink", .4, .4)]},
      {"vo": "On the twenty-ninth, Arsenal drew two-two with City. A Gvardiol header hit Gyökeres' hand. No penalty.", "show": "29 NOV: ARSENAL 2-2 CITY. GVARDIOL HEADER HITS GYÖKERES' HAND. NO PENALTY.",
       "gfx": [{"type": "score", "t": .2, "len": 3.6, "home": "ARSENAL", "away": "MAN CITY", "hc": RED, "ac": SKY, "score": [2, 2], "label": "FULL TIME", "comp": "PREMIER LEAGUE"}], "shots": [{"src": F("069", 3), "in": 1}, {"src": F("069", 0), "in": 5}]},
      {"vo": "Then, on the second, Brentford one, Arsenal one. Eze scored in the twenty-ninth minute. Ouattara answered in the eighty-eighth. Their fourth draw in a row, in all competitions.", "show": "2 DEC: BRENTFORD 1-1 ARSENAL. EZE 29'. OUATTARA 88'. 4TH DRAW IN A ROW.",
       "gfx": [{"type": "score", "t": .2, "len": 3.8, "home": "BRENTFORD", "away": "ARSENAL", "hc": [225, 40, 40], "ac": RED, "score": [1, 1], "label": "FULL TIME", "comp": "PREMIER LEAGUE", "scorers": [["home", "Ouattara 88'"], ["away", "Eze 29'"]]}], "shots": [{"src": F("059", 1), "in": 5}, {"src": F("059", 3), "in": 7}]},
      {"vo": "Still, thirty points after thirteen games. Four clear of City on twenty-six, and five clear of Liverpool on twenty-five.", "show": "STILL: 30 POINTS. 4 CLEAR OF CITY (26). 5 OF LIVERPOOL (25).",
       "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "30 PTS", "sub": "4 CLEAR OF CITY (26) · LIVERPOOL 25", "icon": "trophy", "color": "gold"}], "shots": [{"src": F("094", 4), "in": 3}, {"src": F("069", 4), "in": 11}]},
      {"vo": "A model from StatsUltra is less sure: Arsenal sixty-five point five percent, City fifteen point seven.", "show": "STATSULTRA MODEL: ARSENAL 65.5%. CITY 15.7%.",
       "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "65.5%", "sub": "STATSULTRA MODEL · 5 DEC", "icon": "bolt", "color": "cyan"}], "shots": [{"src": F("069", 0), "in": 2}, {"src": F("094", 0), "in": 5}]},
      {"vo": "Next: Tottenham on the sixth, then Real Madrid on the ninth. Is seventy-five percent too high?", "show": "NEXT: SPURS, 6 DEC. THEN REAL MADRID, 9 DEC. IS 75% TOO HIGH?", "shots": [{"src": F("059", 2), "in": 4}, {"src": P + "124/arsenal-22-years/media/1_arsenal_crystal_palace_epl_champions_2026.jpg"}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 4. HAALAND 100th Etihad goal
S(name="h075", num="075", voice="bm_george", speed=1.03, hero=str("v12/assets/haaland_hero.png"), tag=("CONFIRMED", "green"), music={"track": "370", "start": 8, "lvl": .5},
  poster={"head": ["HAALAND 100", "AT THE ETIHAD"], "hot": 0, "chips": [["178", "CITY GOALS", "ball"], ["260", "AGÜERO", "trophy"]], "kicker": "CITY'S SLUMP OVER?"},
  lines=[
      {"vo": "Haaland just scored his hundredth goal at the Etihad. And City badly needed it.", "show": "HAALAND JUST SCORED HIS 100TH ETIHAD GOAL. CITY BADLY NEEDED IT.", "shots": [{"src": F("064", 2), "in": 6, "zoom": 1.1}, {"src": F("075", 4), "in": 3}]},
      {"vo": "City beat Leeds two-nil on the second of December. Fernández scored first. Haaland made it two in the fortieth minute.", "show": "2 DEC: CITY 2-0 LEEDS. FERNÁNDEZ 28'. HAALAND 40'.",
       "gfx": [{"type": "score", "t": .2, "len": 3.8, "home": "MAN CITY", "away": "LEEDS", "hc": SKY, "ac": [240, 240, 240], "score": [2, 0], "label": "FULL TIME", "comp": "PREMIER LEAGUE", "scorers": [["home", "Fernández 28'"], ["home", "Haaland 40'"]]}], "shots": [{"src": F("075", 0), "in": 4}, {"src": F("075", 1), "in": 6}], "sfx": [("goal", 2.4, .3)]},
      {"vo": "It ended a five-match winless run. City's first league win since mid-October.", "show": "IT ENDED A 5-MATCH WINLESS RUN. FIRST LEAGUE WIN SINCE MID-OCTOBER.",
       "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "5 GAMES", "sub": "WINLESS RUN ENDED", "icon": "clock", "color": "pink"}], "shots": [{"src": F("064", 3), "in": 4}, {"src": F("075", 0), "in": 9}]},
      {"vo": "A hundred at home. A hundred seventy-eight for City overall. Only Sergio Agüero has more: two hundred sixty.", "show": "100 AT HOME. 178 FOR CITY. ONLY AGÜERO HAS MORE: 260.",
       "gfx": [{"type": "player", "t": .3, "len": 3.8, "name": "ERLING HAALAND", "sub": "MAN CITY · ALL-TIME GOALS", "avatar": "v12/assets/haaland_hero.png", "stats": [["178", "CITY GOALS"], ["100", "AT ETIHAD"], ["260", "AGÜERO"]]}], "shots": [{"src": F("064", 2), "in": 7}, {"src": F("075", 4), "in": 8}]},
      {"vo": "In the league he has eleven goals in thirteen games. Alexander Isak has seven.", "show": "IN THE LEAGUE: HAALAND 11 GOALS IN 13 GAMES. ISAK 7.",
       "gfx": [{"type": "prob", "t": .3, "len": 3.8, "count": 1.0, "title": "PREMIER LEAGUE GOALS", "pill": "CONFIRMED", "unit": "", "max": 14, "rows": [["HAALAND", 11, SKY], ["ISAK", 7, [220, 40, 50]]], "source": "AFTER 13 GAMES · AS OF 2 DEC"}], "shots": [{"src": F("075", 1), "in": 3}, {"src": F("064", 4), "in": 6}]},
      {"vo": "But after that win, City were still four points behind Arsenal. And one more number: in November, Betway had Haaland at four-to-nine for the Golden Boot. About sixty-nine percent. That price is old.", "show": "BUT AFTER 2 DEC, CITY WERE 4 POINTS BEHIND ARSENAL. BETWAY IN NOVEMBER: HAALAND GOLDEN BOOT 4/9 = 69%. OLD PRICE.",
       "gfx": [{"type": "stat", "t": 2.2, "len": 3.4, "text": "69%", "sub": "BETWAY · 2 NOV · GOLDEN BOOT (OLD)", "icon": "coin", "color": "gold"}], "shots": [{"src": F("064", 2), "in": 3}, {"src": F("075", 4), "in": 6}], "sfx": [("coins_clink", 2.3, .4)]},
      {"vo": "On the eighth: Barcelona. Can he keep scoring against the best? Comment your score prediction.", "show": "ON THE 8TH: BARCELONA. CAN HE KEEP SCORING? SCORE PREDICTION?", "shots": [{"src": F("075", 0), "in": 11}, {"src": F("064", 2), "in": 9}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 5. KANE injury
S(name="k029", num="029", voice="bm_george", speed=1.03, hero=P + "029/archive/kane-panama-a.jpg", tag=("CONFIRMED", "green"), music={"track": "301", "start": 12, "lvl": .5},
  poster={"head": ["KANE OUT", "FOR MONTHS"], "hot": 1, "chips": [["3-4", "MONTHS OUT", "clock"], ["1055", "BALLON D'OR", "trophy"]], "kicker": "CAN BAYERN SURVIVE?"},
  lines=[
      {"vo": "The reigning Ballon d'Or winner is out for months.", "show": "THE REIGNING BALLON D'OR WINNER IS OUT FOR MONTHS.", "shots": [{"src": P + "029/archive/kane-panama-a.jpg"}, {"src": F("030", 3), "in": 5}]},
      {"vo": "Harry Kane won it on the twenty-sixth of October. One thousand fifty-five points. Twenty-eight clear of Mbappé.", "show": "KANE WON ON 26 OCT. 1,055 POINTS. 28 CLEAR OF MBAPPÉ.",
       "gfx": [{"type": "player", "t": .3, "len": 3.6, "name": "HARRY KANE", "sub": "BAYERN MUNICH · BALLON D'OR 2026", "avatar": P + "029/archive/kane-ghana.jpg", "stats": [["1055", "POINTS"], ["+28", "CLEAR OF MBAPPÉ"]]}], "shots": [{"src": P + "029/archive/kane-ghana.jpg"}, {"src": P + "029/archive/kane-panama-b.jpg"}]},
      {"vo": "On the twentieth of November, a torn ankle ligament against Köln. Surgery is done. Bayern say a few months. Reports say three to four.", "show": "20 NOV: TORN ANKLE LIGAMENT V KÖLN. SURGERY DONE. BAYERN: A FEW MONTHS. REPORTS: 3 TO 4.",
       "gfx": [{"type": "stat", "t": .3, "len": 3.6, "text": "3-4", "sub": "MONTHS OUT · REPORTS", "icon": "clock", "color": "pink"}], "shots": [{"src": F("029", 2), "in": 3}, {"src": F("030", 3), "in": 8}], "sfx": [("whistle", .1, .3)]},
      {"vo": "Five days later, Lille two, Bayern one in the Champions League. Bayern are fifteenth in the table.", "show": "25 NOV: LILLE 2-1 BAYERN. BAYERN ARE 15TH IN THE UCL TABLE.",
       "gfx": [{"type": "score", "t": .2, "len": 3.4, "home": "LILLE", "away": "BAYERN", "hc": [220, 40, 50], "ac": [230, 40, 60], "score": [2, 1], "label": "FULL TIME", "comp": "CHAMPIONS LEAGUE"}], "shots": [{"src": F("029", 3), "in": 4}, {"src": F("029", 2), "in": 8}]},
      {"vo": "In the Bundesliga they carry on. One-nil at home to Paderborn on Friday, Olise in the eleventh minute. Two points clear of Dortmund.", "show": "4 DEC: BAYERN 1-0 PADERBORN. OLISE 11'. 2 POINTS CLEAR.", "shots": [{"src": F("029", 3), "in": 9}, {"src": F("029", 2), "in": 1}]},
      {"vo": "The markets: Bayern at twelve percent to win the Champions League on Kalshi. Opta says sixteen.", "show": "MARKETS: BAYERN 12% ON KALSHI. OPTA SAYS 16%.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.4, "count": 1.2, "title": "BAYERN: WIN THE UCL", "pill": "MARKET PRICE", "max": 25, "rows": [["OPTA · 26 NOV", 16.3, [0, 229, 255]], ["KALSHI · 30 NOV", 12, [255, 70, 150]]], "source": "OPTA ANALYST · KALSHI VIA COVERS"}], "shots": [{"src": P + "029/archive/kane-panama-a.jpg"}, {"src": F("030", 3), "in": 2}], "sfx": [("coins_clink", .4, .4)]},
      {"vo": "The hope is a return around March. England play Norway in late March.", "show": "THE HOPE: BACK AROUND MARCH. ENGLAND V NORWAY: LATE MARCH.", "shots": [{"src": P + "029/archive/wembley.jpg"}, {"src": P + "029/archive/kane-ghana.jpg"}]},
      {"vo": "Can Bayern survive without him? Tell me below.", "show": "CAN BAYERN SURVIVE WITHOUT HIM? TELL ME BELOW.", "shots": [{"src": P + "029/archive/kane-panama-b.jpg"}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 6. RONALDO 12 from 1000
S(name="r181", num="181", voice="bm_george", speed=1.03, hero=P + "104/ronaldo-goal-900/media/ronaldo-press-2sep.jpg", tag=("REPORTED", "amber"), music={"track": "777", "start": 15, "lvl": .5},
  poster={"head": ["RONALDO: 12", "GOALS TO 1,000"], "hot": 0, "chips": [["988", "GOALS", "ball"], ["2027", "CONTRACT ENDS", "clock"]], "kicker": "LAST SEASON?"},
  lines=[
      {"vo": "Cristiano Ronaldo is twelve goals away from one thousand.", "show": "RONALDO IS 12 GOALS AWAY FROM 1,000.", "shots": [{"src": CR_PRESS, "in": 20, "zoom": 1.1}, {"src": CR_REEL, "in": 250}]},
      {"vo": "On the fourth of December, a header in the sixty-first minute, from João Félix's corner. Al Nassr beat Al Qadsiah, one-nil.", "show": "4 DEC: HEADER IN THE 61ST MINUTE FROM FÉLIX'S CORNER. AL NASSR 1-0.",
       "gfx": [{"type": "score", "t": .2, "len": 3.8, "home": "AL NASSR", "away": "AL QADSIAH", "hc": YEL, "ac": [200, 30, 50], "score": [1, 0], "label": "FULL TIME", "comp": "SAUDI PRO LEAGUE", "scorers": [["home", "Ronaldo 61'"]]}], "shots": [{"src": CR_REEL, "in": 120}, {"src": CR_PRESS, "in": 12, "zoom": 1.1}], "sfx": [("goal", 2.8, .3)]},
      {"vo": "That makes nine hundred eighty-eight career goals.", "show": "THAT MAKES 988 CAREER GOALS.", "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "988", "sub": "CAREER GOALS · 12 TO 1,000", "icon": "ball", "color": "gold"}], "shots": [{"src": CR_PRESS, "in": 40}, {"src": CR_PRESS, "in": 24, "zoom": 1.1}]},
      {"vo": "Al Nassr are second. Thirty-four points, two behind Al Hilal.", "show": "AL NASSR ARE 2ND: 34 POINTS, 2 BEHIND AL HILAL.", "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "34 PTS", "sub": "2ND · 2 BEHIND AL HILAL", "icon": "trophy", "color": "cyan"}], "shots": [{"src": CR_REEL, "in": 330}, {"src": CR_PRESS, "in": 44, "zoom": 1.1}]},
      {"vo": "But the clock is real. His contract ends in June twenty twenty-seven.", "show": "BUT THE CLOCK IS REAL. HIS CONTRACT ENDS IN JUNE 2027.", "shots": [{"src": CR_PRESS, "in": 5}, {"src": CR_PRESS, "in": 34, "zoom": 1.1}]},
      {"vo": "In early November, 365Scores, quoted by World Soccer Talk, reported that he told Al Nassr this may be his last season at the club. That is unconfirmed.", "show": "EARLY NOV: 365SCORES VIA WST: HE TOLD AL NASSR THIS MAY BE HIS LAST SEASON THERE. UNCONFIRMED.",
       "gfx": [{"type": "transfer", "t": .5, "len": 4.6, "player": "RONALDO · LAST SEASON?", "label": "RUMOUR WATCH", "status": "UNCONFIRMED", "from": ["AL NASSR TODAY", [200, 160, 0]], "to": ["JUNE 2027", [60, 60, 100]], "fee": "CONTRACT ENDS JUNE 2027", "src": "365SCORES VIA WST · EARLY NOV · NOT CONFIRMED"}], "shots": [{"src": CR_PRESS, "in": 16, "zoom": 1.1}, {"src": CR_PRESS, "in": 30}], "sfx": [("coins_clink", .6, .45)]},
      {"vo": "Twelve goals. Maybe one season. Does he reach a thousand? Yes or no?", "show": "12 GOALS. MAYBE ONE SEASON. DOES HE REACH 1,000? YES OR NO?", "shots": [{"src": CR_PRESS, "in": 28, "zoom": 1.1}, {"src": P + "104/ronaldo-goal-900/media/ronaldo-press-2sep.jpg"}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 7. BELLINGHAM red card
S(name="b182", num="182", voice="bm_george", speed=1.03, hero=P + "106/archive/bellingham-ghana.jpg", tag=("CONFIRMED", "green"), music={"track": "357", "start": 6, "lvl": .5},
  poster={"head": ["BELLINGHAM RED", "A DIVE OR NOT?"], "hot": 0, "chips": [["2ND", "YELLOW", "whistle"], ["1-2", "ALAVÉS", "ball"]], "kicker": "MOURINHO BACKS HIM"},
  lines=[
      {"vo": "Bellingham was sent off for diving. His manager backed him.", "show": "BELLINGHAM SENT OFF FOR DIVING. HIS MANAGER BACKED HIM.", "shots": [{"src": P + "106/archive/bellingham-ghana.jpg"}, {"src": F("058", 0), "in": 6}]},
      {"vo": "Twenty-eighth of November. Real Madrid one, Alavés two.", "show": "28 NOV: REAL MADRID 1-2 ALAVÉS.",
       "gfx": [{"type": "score", "t": .2, "len": 3.6, "home": "REAL MADRID", "away": "ALAVÉS", "hc": WH, "ac": BLU, "score": [1, 2], "label": "FULL TIME", "comp": "LA LIGA", "scorers": [["away", "T. Martínez 22'"], ["away", "Á. Pérez 61'"], ["home", "Mbappé 69'"]]}], "shots": [{"src": F("058", 4), "in": 3}, {"src": F("062", 4), "in": 6}]},
      {"vo": "Madrid trailed two-nil. Mbappé pulled one back. Then came the penalty call.", "show": "MADRID TRAILED 2-0. MBAPPÉ PULLED ONE BACK. THEN CAME THE PENALTY CALL.", "shots": [{"src": F("058", 0), "in": 9}, {"src": F("058", 4), "in": 9}]},
      {"vo": "Late on, the referee gave a penalty, then VAR sent him to the monitor. Penalty reversed. A second yellow for diving. Red.", "show": "LATE ON: PENALTY GIVEN, THEN REVERSED AFTER VAR. 2ND YELLOW FOR DIVING. RED.",
       "gfx": [{"type": "events", "t": .2, "len": 4.0, "title": "KEY MOMENTS", "accent": RED, "rows": [["22'", "goal", "Martínez · Alavés"], ["61'", "goal", "Pérez · Alavés"], ["69'", "goal", "Mbappé · Madrid"], ["LATE", "card", "Penalty reversed · RED"]]}], "shots": [{"src": F("058", 2), "in": 5}, {"src": F("058", 3), "in": 8}], "sfx": [("whistle", 3.0, .3)]},
      {"vo": "Mourinho took the blame for the defeat, but backed Bellingham. Bellingham insisted it was a penalty.", "show": "MOURINHO TOOK THE BLAME BUT BACKED BELLINGHAM. HE INSISTED IT WAS A PENALTY.", "shots": [{"src": F("062", 2), "in": 3}, {"src": F("062", 3), "in": 6}]},
      {"vo": "Madrid then won four-nil at Real Sociedad, without him.", "show": "2 DEC: REAL SOCIEDAD 0-4 REAL MADRID. WITHOUT HIM.", "shots": [{"src": F("062", 4), "in": 3}, {"src": F("058", 0), "in": 3}]},
      {"vo": "But Barcelona lead La Liga by six. Forty-two points to thirty-six.", "show": "BUT BARCELONA LEAD LA LIGA BY 6. 42 POINTS TO 36.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.4, "count": 1.2, "title": "LA LIGA TABLE", "pill": "CONFIRMED", "unit": " PTS", "max": 45, "rows": [["BARCELONA", 42, BLU], ["REAL MADRID", 36, [235, 235, 245]], ["ATLÉTICO", 34, RED]], "source": "AFTER 15 GAMES · 4 DEC"}], "shots": [{"src": F("040", 4), "in": 3}, {"src": F("058", 3), "in": 2}]},
      {"vo": "A StatsUltra model gives Madrid ten percent for the title. That is a model, not the market. Athletic next, then Arsenal on the ninth. Was it a dive? Vote below.", "show": "STATSULTRA MODEL: MADRID 10% FOR THE TITLE. WAS IT A DIVE? VOTE BELOW.", "shots": [{"src": P + "106/archive/bellingham-ghana.jpg"}, {"src": F("062", 3), "in": 9}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 8. MBAPPE double
S(name="m183", num="183", voice="bm_george", speed=1.03, hero=P + "163/media/mbappe-trophy.jpg", tag=("CONFIRMED", "green"), music={"track": "293", "start": 10, "lvl": .5},
  poster={"head": ["MBAPPÉ: 7", "GAMES IN A ROW"], "hot": 0, "chips": [["5-1", "PSV", "ball"], ["32%", "KALSHI 2027", "trophy"]], "kicker": "THE BEST PLAYER NOW?"},
  lines=[
      {"vo": "Kylian Mbappé has scored in seven straight Champions League games.", "show": "MBAPPÉ HAS SCORED IN 7 STRAIGHT CHAMPIONS LEAGUE GAMES.", "shots": [{"src": P + "106/archive/mbappe-juventus.webm", "in": 1, "zoom": 1.0}, {"src": P + "163/media/mbappe-trophy.jpg"}]},
      {"vo": "Twenty-fourth of November. Real Madrid five, PSV one. Mbappé scored twice. Valverde, Bellingham and Vinícius added the rest.", "show": "24 NOV: REAL MADRID 5-1 PSV. MBAPPÉ SCORED TWICE.",
       "gfx": [{"type": "score", "t": .2, "len": 4.0, "home": "REAL MADRID", "away": "PSV", "hc": WH, "ac": [230, 40, 50], "score": [5, 1], "label": "FULL TIME", "comp": "CHAMPIONS LEAGUE", "scorers": [["home", "Mbappé 64' 84'"], ["home", "Valverde 50'"], ["home", "Bellingham 60'"], ["home", "Vinícius 87'"]]}], "shots": [{"src": F("058", 0), "in": 8}, {"src": F("058", 4), "in": 5}], "sfx": [("goal", 2.6, .3)]},
      {"vo": "Madrid are the only perfect team. Five games, fifteen points, goal difference plus ten.", "show": "MADRID: THE ONLY PERFECT TEAM. 5 GAMES, 15 POINTS, GD +10.", "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "15 / 15", "sub": "POINTS · ONLY PERFECT TEAM", "icon": "trophy", "color": "gold"}], "shots": [{"src": F("058", 3), "in": 6}, {"src": F("062", 4), "in": 8}]},
      {"vo": "In October he finished second in the Ballon d'Or. One thousand twenty-seven points. Kane had one thousand fifty-five.", "show": "IN OCTOBER: 2ND IN THE BALLON D'OR. 1,027 POINTS. KANE 1,055.", "shots": [{"src": P + "163/media/mbappe-trophy.jpg"}, {"src": P + "027/hurst-nine-seconds/media/mbappe-france-2018.jpg"}]},
      {"vo": "So what do the markets say about next year? Kalshi: thirty-two percent. Polymarket: twenty-eight. Bet365, in October: sixteen point seven.", "show": "2027 BALLON D'OR: KALSHI 32%. POLYMARKET 28%. BET365 16.7%.",
       "gfx": [{"type": "prob", "t": .3, "len": 5.2, "count": 1.2, "title": "MBAPPÉ · 2027 BALLON D'OR", "pill": "MARKET PRICE", "max": 40, "rows": [["KALSHI · 5 DEC", 32, [0, 229, 255]], ["POLYMARKET · 5 DEC", 28, [255, 70, 150]], ["BET365 · 27 OCT", 16.7, YEL]], "source": "TWO MARKETS · ONE BOOKMAKER · NOT A PREDICTION"}], "shots": [{"src": F("058", 4), "in": 2}, {"src": F("058", 0), "in": 4}], "sfx": [("coins_clink", .4, .4)]},
      {"vo": "Two markets, four points apart. Thin trading. Treat them as a guide.", "show": "TWO MARKETS, 4 POINTS APART. THIN TRADING. A GUIDE, NOT A FACT.", "shots": [{"src": P + "106/archive/mbappe-juventus.webm", "in": 3}]},
      {"vo": "On the ninth he faces Arsenal. Who is the best player in the world right now?", "show": "ON THE 9TH: ARSENAL. WHO IS THE BEST PLAYER IN THE WORLD RIGHT NOW?", "shots": [{"src": F("058", 3), "in": 3}, {"src": P + "163/media/mbappe-trophy.jpg"}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 9. RAPHINHA + Barca
S(name="r184", num="184", voice="bm_george", speed=1.03, hero=P + "040/media/raphinha-151-2026.jpg", tag=("MARKET", "cyan"), music={"track": "836", "start": 10, "lvl": .5},
  poster={"head": ["RAPHINHA: HAT-TRICK", "3RD IN THE D'OR MARKET"], "hot": 1, "chips": [["3", "GOALS", "ball"], ["13%", "POLYMARKET", "trophy"]], "kicker": "CAN HE BEAT YAMAL?"},
  lines=[
      {"vo": "Raphinha scored a hat-trick. So where does the Ballon d'Or market have him?", "show": "RAPHINHA SCORED A HAT-TRICK. WHERE DOES THE BALLON D'OR MARKET HAVE HIM?", "shots": [{"src": P + "040/media/raphinha-151-2026.jpg"}, {"src": F("058", 1), "in": 9}]},
      {"vo": "Twenty-ninth of November. Deportivo one, Barcelona five. Raphinha, three. Yamal in the second minute. Olmo in the twentieth.", "show": "29 NOV: DEPORTIVO 1-5 BARCELONA. RAPHINHA 3. YAMAL 2'. OLMO 20'.",
       "gfx": [{"type": "score", "t": .2, "len": 4.0, "home": "DEPORTIVO", "away": "BARCELONA", "hc": BLU, "ac": [165, 30, 80], "score": [1, 5], "label": "FULL TIME", "comp": "LA LIGA", "scorers": [["away", "Raphinha ×3"], ["away", "Yamal 2'"], ["away", "Olmo 20'"], ["home", "Aubameyang"]]}], "shots": [{"src": F("040", 4), "in": 2}, {"src": F("040", 3), "in": 6}], "sfx": [("goal", 2.8, .3)]},
      {"vo": "A header. A close-range finish. And one in stoppage time.", "show": "A HEADER. A CLOSE-RANGE FINISH. AND ONE IN STOPPAGE TIME.", "shots": [{"src": F("040", 2), "in": 3}, {"src": F("058", 1), "in": 5}]},
      {"vo": "Three days later: a penalty against Atlético. Barcelona won two-one.", "show": "3 DAYS LATER: A PENALTY V ATLÉTICO. BARCELONA 2-1.", "shots": [{"src": P + "040/media/raphinha-125-2026.jpg"}, {"src": F("040", 0), "in": 4}]},
      {"vo": "That leaves Barça on forty-two points. Six clear of Real Madrid.", "show": "BARÇA: 42 POINTS. SIX CLEAR OF REAL MADRID.", "gfx": [{"type": "stat", "t": .2, "len": 3.0, "text": "42 PTS", "sub": "6 CLEAR · LA LIGA · 4 DEC", "icon": "trophy", "color": "pink"}], "shots": [{"src": F("040", 1), "in": 3}, {"src": F("040", 3), "in": 3}]},
      {"vo": "In the Champions League, Kalshi gives Barça twenty-one percent. Opta says twelve point six. The market and the model disagree.", "show": "CHAMPIONS LEAGUE: KALSHI 21%. OPTA 12.6%. THE MARKET AND THE MODEL DISAGREE.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.4, "count": 1.2, "title": "BARÇA: WIN THE UCL", "pill": "MARKET PRICE", "max": 30, "rows": [["KALSHI · 30 NOV", 21, [255, 70, 150]], ["OPTA · 26 NOV", 12.6, [0, 229, 255]]], "source": "KALSHI VIA COVERS · OPTA ANALYST"}], "shots": [{"src": F("040", 4), "in": 8}, {"src": P + "101/media/raphinha-2.jpg"}], "sfx": [("coins_clink", .4, .4)]},
      {"vo": "And the Ballon d'Or? Polymarket has Raphinha on thirteen percent. Kalshi has him third, on about ten, behind Mbappé and Yamal.", "show": "BALLON D'OR: POLYMARKET 13%. KALSHI ~10%, 3RD, BEHIND MBAPPÉ AND YAMAL.",
       "gfx": [{"type": "stat", "t": .3, "len": 3.6, "text": "13%", "sub": "POLYMARKET · 5 DEC · BALLON D'OR", "icon": "star", "color": "gold"}], "shots": [{"src": P + "040/media/raphinha-125-2026.jpg"}, {"src": P + "101/media/raphinha.jpg"}]},
      {"vo": "Barcelona against Manchester City on the eighth. Does Raphinha beat Yamal to the Ballon d'Or? Comment.", "show": "BARÇA V MAN CITY, 8 DEC. DOES RAPHINHA BEAT YAMAL TO THE BALLON D'OR?", "shots": [{"src": F("040", 4), "in": 11}, {"src": P + "040/media/yamal-2026.jpg"}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])

# ------------------------------------------------------------------ 10. ARSENAL v MADRID forecasts
S(name="e185", num="185", voice="bm_george", speed=1.03, hero=P + "168/gyokeres-39/media/gyokeres-2026-archive.jpg", tag=("MARKET", "cyan"), music={"track": "124", "start": 10, "lvl": .5},
  poster={"head": ["ARSENAL V MADRID", "WHO RATES HIGHER?"], "hot": 1, "chips": [["18.6%", "OPTA: ARSENAL", "trophy"], ["19%", "KALSHI: MADRID", "trophy"]], "kicker": "9 DEC · 21:00 CET"},
  lines=[
      {"vo": "Arsenal against Real Madrid on the ninth. Two forecasts. Two different orders.", "show": "ARSENAL V REAL MADRID, 9 DEC. TWO FORECASTS. TWO DIFFERENT ORDERS.", "shots": [{"src": F("069", 1), "in": 5}, {"src": F("058", 0), "in": 5}]},
      {"vo": "Opta, on the twenty-sixth, put Arsenal first: eighteen point six percent to win the Champions League. Madrid ten point seven.", "show": "OPTA, 26 NOV: ARSENAL 18.6% TO WIN THE UCL. MADRID 10.7%.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.6, "count": 1.2, "title": "WIN THE CHAMPIONS LEAGUE", "pill": "MODEL", "max": 25, "rows": [["ARSENAL · OPTA", 18.6, RED], ["MADRID · OPTA", 10.7, [235, 235, 245]]], "source": "OPTA ANALYST · 26 NOV · MODEL, NOT MARKET"}], "shots": [{"src": F("059", 0), "in": 8}, {"src": F("094", 4), "in": 5}]},
      {"vo": "Kalshi, on the thirtieth, flipped it. Madrid nineteen. Arsenal thirteen. Barcelona lead at twenty-one.", "show": "KALSHI, 30 NOV, FLIPPED IT: MADRID 19%. ARSENAL 13%. BARCELONA LEAD AT 21%.",
       "gfx": [{"type": "prob", "t": .3, "len": 4.4, "count": 1.2, "title": "WIN THE CHAMPIONS LEAGUE", "pill": "MARKET PRICE", "max": 25, "rows": [["MADRID · KALSHI", 19, [235, 235, 245]], ["ARSENAL · KALSHI", 13, RED]], "source": "KALSHI VIA COVERS · 30 NOV"}], "shots": [{"src": F("058", 3), "in": 4}, {"src": F("058", 4), "in": 6}], "sfx": [("coins_clink", .4, .4)]},
      {"vo": "The records: Madrid, five games, fifteen points. Perfect. Arsenal, eleven points, after a one-one draw with Dortmund.", "show": "THE RECORDS: MADRID 5 GAMES, 15 POINTS. PERFECT. ARSENAL 11 POINTS AFTER 1-1 V DORTMUND.", "gfx": [{"type": "stat", "t": .2, "len": 3.2, "text": "15 V 11", "sub": "UCL POINTS · MADRID V ARSENAL", "icon": "bolt", "color": "cyan"}], "shots": [{"src": F("069", 3), "in": 6}, {"src": F("058", 0), "in": 11}]},
      {"vo": "Arsenal play Tottenham first, on the sixth.", "show": "ARSENAL PLAY TOTTENHAM FIRST, ON THE 6TH.", "shots": [{"src": F("059", 1), "in": 7}, {"src": F("069", 4), "in": 8}]},
      {"vo": "Bellingham served his ban on the second of December, so he should be available. Team news is not confirmed.", "show": "BELLINGHAM SERVED HIS BAN ON 2 DEC, SO HE SHOULD BE AVAILABLE. TEAM NEWS: NOT CONFIRMED.", "shots": [{"src": P + "106/archive/bellingham-ghana.jpg"}, {"src": F("062", 4), "in": 5}]},
      {"vo": "At the Emirates, nine o'clock Central European time. Who takes the points? Arsenal or Madrid?", "show": "AT THE EMIRATES, 21:00 CET. WHO TAKES THE POINTS? ARSENAL OR MADRID?", "shots": [{"src": P + "124/arsenal-22-years/media/1_arsenal_crystal_palace_epl_champions_2026.jpg"}, {"src": F("058", 3), "in": 9}]},
      {"vo": "More football stories at aboutfootball.uk", "shots": []},
  ])
