#!/usr/bin/env python3
"""Build RESEARCH_100.md + research_100.json for v14 from news_fresh.json + competitor shorts.json.
Run: python3 v14/_tools/build_research100.py  (from research/football100)"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); V14 = os.path.dirname(HERE)
news = {x['id']: x for x in json.load(open(f'{V14}/data/news_fresh.json'))}
comp = json.load(open(f'{V14}/data/shorts.json'))
OWN = {'p05': ('https://www.youtube.com/shorts/VWyiCc129zY', 'About Football (own) · v13 p05 Vinícius quiz', '2026-12-07', 839)}
WHY = {
 'S': 'зірка в заголовку (медіана 416 проти 61)',
 'N': 'число в заголовку (144.5 проти 62)',
 'Q': 'quiz: 10 із 12 коментарів каналу дали відео v13',
 'H': 'герой із нашого топу (Messi 503 / Mbappé 707 / Yamal 424 / Ronaldo 228, макс 1242)',
 'V': 'продовження Vinícius p05 (839, найкраще v13)',
 'U': 'UK-аудиторія: Premier League-драма',
 'F': 'формат, що виграє в конкурентів (див. посилання)',
 'X': 'новий формат для каналу — тест (HYPOTHESIS)',
 'W': 'слабкий герой для нас (Haaland 23 / Kane 99) — лише з сильною рамкою',
 'R': 'чутка: лише з плашкою RUMOUR і джерелом',
}
# (hook EN, heroes, format, news_ids, ref (int idx in shorts.json | 'p05' | url), quiz question or '', why codes, extra_sources[(name,url,date)], note UA, priority 1-5)
I = [
("ARSENAL CONCEDED FOUR IN A HOME FIRST HALF. LAST TIME: 1963", "Mbappé, Bellingham, Arteta", "news/result + quiz", ['n01','n02'], 14, "When did Arsenal last concede 4 in a home first half? A 1987 B 2008 C 1963", "SHNQ", [], "Mbappé-дубль + історичний антирекорд", 5),
("VINÍCIUS PLAYED ZERO MINUTES AT THE EMIRATES", "Vinícius Jr, Mourinho, Courtois", "personal story/conflict + quiz", ['n04','n36'], 41, "How many minutes did Vinícius play at Arsenal? A 0 B 12 C 31", "SVNQ", [], "сиквел p05: від героя до лави", 5),
("ARSENAL REPORTEDLY DROP THE €130M VINÍCIUS MOVE", "Vinícius Jr, Arsenal", "transfer", ['n36'], 83, "", "SVN", [], "REPORTED (The Athletic via Sky)", 3),
("MBAPPÉ LOST THE BALLON D'OR BY 28 POINTS. HIS VERDICT: KANE DESERVED IT", "Mbappé, Kane, Yamal", "interview", ['n05'], 26, "By how many points did Kane beat Mbappé? A 8 B 28 C 128", "SHNF", [], "чесна цитата суперника", 4),
("MOURINHO WATCHED MBAPPÉ'S SOLO GOAL. 'CRAZY, CRAZY'", "Mbappé, Mourinho", "interview", ['n02'], 41, "", "SHF", [], "реакція тренера + гол", 4),
("MBAPPÉ HAS SCORED IN 8 STRAIGHT CHAMPIONS LEAGUE GAMES", "Mbappé", "stats/record", ['n02'], 62, "", "SHN", [], "серія; v12 з подібним заголовком мав 8 переглядів — потрібна історія, не цифра", 2),
("HAALAND PRAISED JUDE AND ØDEGAARD. NOT A WORD ON MBAPPÉ", "Haaland, Mbappé, Bellingham", "conflict-lite/social", ['n60'], 27, "", "SW", [], "соцмережі як драма", 3),
("ARSENAL ARE WINLESS IN SIX. THEY ARE STILL TOP BY FOUR", "Arteta, Arsenal", "news/paradox", ['n03','n61'], 49, "How many points clear are Arsenal? A 1 B 4 C 7", "UNQ", [], "парадокс таблиці", 3),
("RONALDO IS 12 GOALS FROM 1,000", "Cristiano Ronaldo, João Félix", "record countdown", ['n25'], 62, "", "SHN", [], "найбільший лічильник у футболі", 5),
("RONALDO SCORED 988. HE WAS NERVOUS WATCHING HIS 16-YEAR-OLD SON TRAIN", "Ronaldo, Ronaldo Jr, Postecoglou", "personal story", ['n26','n25'], 66, "", "SHN", [], "людська сторона легенди", 4),
("RONALDO QUIT PORTUGAL AFTER A ROW. 146 GOALS, 243 CAPS", "Ronaldo, Jorge Jesus", "conflict", ['n27'], 50, "", "SHN", [], "фон (5 Nov) — лише як частина історії", 2),
("RONALDO COULD OWN PART OF AL NASSR, REPORTS SAY", "Ronaldo, Gerry Cardinale", "player business", ['n28'], 82, "", "SHR", [], "REPORTED, жовтень — фон", 2),
("MESSI SCORED 41 IN 2026. HE STILL LOST THE WORLD CUP FINAL", "Messi, Argentina", "personal story + quiz", ['n31','n30'], 86, "How many goals did Messi score in 2026? A 29 B 41 C 52", "SHNQ", [], "рік у цифрах + драма фіналу", 5),
("SUÁREZ IS 39. MIAMI STILL WANT ANOTHER YEAR", "Suárez, Messi", "news/contract", ['n30'], 86, "", "SN", [], "", 2),
("MESSI WAS ASKED ABOUT A NEW MIAMI DEAL. HIS FACE SAID IT ALL", "Messi", "interview", ['n30'], 86, "", "SHF", [('ESPN FC short', 'https://www.youtube.com/shorts/0ZvqqGgtCk4', '2026-12-08')], "реакційне інтерв'ю", 3),
("YAMAL WILL NOT PLAY AGAIN IN 2026", "Yamal, Flick", "injury news", ['n53'], 10, "", "SHN", [], "", 3),
("YAMAL IS WORTH €220M. ONE PLAYER MATCHES HIM", "Yamal, Haaland, Mbappé", "data/leaderboard + quiz", ['n52','n53'], 44, "Who shares the top value with Yamal? A Mbappé B Olise C Haaland", "SHNQ", [], "ціновий топ + травма", 5),
("MBAPPÉ IS NOW €20M CHEAPER THAN A 19-YEAR-OLD", "Mbappé, Yamal", "stats", ['n52'], 62, "", "SHN", [], "", 3),
("KANE SCORED 73 IN A SEASON. THEN WON THE BALLON D'OR", "Harry Kane", "news/award (фон)", ['n06'], 49, "", "WN", [], "поза вікном — лише як кліпи", 2),
("THE BALLON D'OR WINNER IS OUT FOR MONTHS", "Harry Kane", "injury", ['n07'], 61, "", "WN", [], "v12 подібний заголовок: 44 перегляди", 1),
("BAYERN WERE UNBEATEN IN 40 HOME GAMES. THEN SLAVIA SCORED FIVE", "Bayern, Kompany, Kane (absent)", "news/record + quiz", ['n08'], 48, "How long was Bayern's home run? A 20 B 30 C 40 games", "NQF", [], "антирекорд", 3),
("UNITED SAID KANE AND RICE WERE 'TOO OLD, TOO MUCH'", "Kane, Rice, McClaren, Ten Hag", "podcast clip", ['n57','n06'], 35, "", "SUNF", [], "подкастна цитата + 73 голи Кейна", 5),
("RODRI LEFT CITY. THEN HE BEAT THE MIDFIELD THAT REPLACED HIM", "Rodri, Raphinha, Haaland", "news/result", ['n09'], 14, "", "UF", [], "", 3),
("RAPHINHA HAD 20 BARÇA GOALS. FLICK ARRIVED. NOW 100", "Raphinha, Flick", "stats + quiz", ['n10'], 62, "How many came under Flick? A 40 B 60 C 80", "NQ", [], "", 3),
("RAPHINHA: 'I WOULD LOVE TO PLAY WITH HAALAND'", "Raphinha, Haaland", "interview", ['n11'], 40, "", "W", [], "", 2),
("PORTO HAD NEVER WON IN ENGLAND. UNTIL ANFIELD", "Liverpool, Wirtz, Porto", "news/record + quiz", ['n12'], 15, "How many times had Porto won in England before? A 0 B 1 C 3", "UNQ", [], "", 3),
("WIRTZ: 8 GOALS IN 9 GAMES. LIVERPOOL STILL LOST", "Wirtz", "stats", ['n12'], 62, "", "UN", [], "p04 Wirtz 248", 3),
("CHELSEA 3, LIVERPOOL 0. BARCOLA STILL GOT SENT OFF", "Chelsea, Liverpool, Barcola", "news", ['n13'], 15, "", "UN", [], "", 2),
("UNITED FANS BLOCKED THE BUS. KICK-OFF WAS 95 MINUTES LATE", "Man United fans, Pochettino, Glazers", "conflict + quiz", ['n15','n16','n17'], 52, "How late did kick-off start? A 25 min B 95 min C 45 min", "UNQF", [], "протест + рекорд-провал", 5),
("POCHETTINO'S FIRST UNITED WIN CAME IN DECEMBER", "Pochettino, Bruno Fernandes, Cunha", "news", ['n14'], 28, "", "UN", [], "", 2),
("UNITED: 17 GAMES WITHOUT A CLEAN SHEET. A CLUB RECORD", "Man United", "stats", ['n16'], 55, "", "UN", [], "", 3),
("UNITED'S 100,000-SEAT STADIUM GOES AHEAD EVEN IF THEY GO DOWN", "Lord Coe, Man United", "business", ['n17'], 55, "", "UN", [], "", 3),
("UNITED SPENT £150M. THEN THE DIRECTOR LEFT", "Jason Wilcox", "news", ['n18'], 69, "", "UN", [], "", 2),
("WAYNE ROONEY IS KING OF THE JUNGLE", "Wayne Rooney", "show/appearance", ['n19'], 30, "", "SUF", [], "", 4),
("ROONEY WON I'M A CELEB. UNITED ARE 19TH", "Wayne Rooney, Man United", "show + contrast", ['n19','n16','n61'], 30, "", "SUNF", [], "", 5),
("SIMON JORDAN HATES I'M A CELEB. ROONEY WON IT", "Rooney, Simon Jordan", "show/debate", ['n19'], 54, "", "U", [('talkSPORT short', 'https://www.youtube.com/shorts/B7JEhwXGw5A', '2026-12-08')], "", 2),
("958 PAGES. 100+ BREACHES. MAN CITY'S RULING IN ONE MINUTE", "Man City, Al Mubarak, Soriano", "conflict/explainer", ['n20'], 32, "", "UN", [], "", 4),
("THE REGULATOR IS NOW CHECKING CITY'S BOSSES", "Man City, IFR", "conflict", ['n21'], 36, "", "U", [], "", 3),
("THE PRIME MINISTER IS BEING ASKED ABOUT MAN CITY", "Andy Burnham, Badenoch", "conflict/politics", ['n22'], 55, "", "U", [], "REPORTED; політика — обережно", 2),
("ASKED IF HE IS WORRIED, CITY'S CEO SAID 'OF COURSE NOT'", "Ferran Soriano", "interview", ['n23'], 57, "", "U", [], "", 2),
("THE PANEL SAID CITY SHOULD HAVE HAD A PENALTY AT ARSENAL", "Arsenal, Man City, Gyökeres", "conflict + quiz", ['n24'], 38, "How did the panel vote on the penalty? A 3-2 B 4-1 C 5-0", "UNQ", [], "", 3),
("BETIS 6, ATLÉTICO 5. THE WINNER CAME AT 90+9", "Betis, Ezzalzouli, Atlético", "news + quiz", ['n34'], 15, "When did the winner come? A 90+3 B 90+6 C 90+9", "NQ", [], "без зірки", 2),
("MADRID HAD 10 MEN AT BILBAO. NOW THEY ARE 8 BEHIND BARÇA", "Real Madrid, Mbappé, Tchouaméni", "news", ['n35'], 49, "", "HN", [], "", 2),
("RUMOUR: RÜDIGER'S CAMP CALLED UNITED AND CHELSEA", "Rüdiger", "transfer", ['n38'], 83, "", "UR", [], "", 1),
("RUMOUR: UNITED WEIGH £20M FOR RICHARLISON", "Richarlison, Pochettino", "transfer", ['n39'], 83, "", "UR", [], "", 1),
("RUMOUR: LIVERPOOL OPEN TALKS FOR LAMINE CAMARA", "Lamine Camara", "transfer", ['n40'], 83, "", "UR", [], "", 1),
("RUMOUR: DE BRUYNE WANTS OUT OF NAPOLI", "De Bruyne", "transfer", ['n41'], 83, "", "R", [], "", 2),
("RUMOUR: AMORIM WANTS RAUM AT MILAN BEFORE UNITED", "Amorim, Raum", "transfer", ['n42'], 83, "", "UR", [], "", 1),
("ARSENAL WANT NUSA. LEIPZIG WANT €100M", "Nusa, Arsenal", "transfer", ['n37'], 83, "", "UN", [], "REPORTED", 2),
("FALCAO: VAN GAAL 'KILLED' ME AND DI MARÍA AT UNITED", "Falcao, Van Gaal, Di María", "podcast clip", ['n43'], 12, "", "UF", [], "", 4),
("RIO BACKED THE FANS WHO BLOCKED UNITED'S BUS", "Rio Ferdinand", "podcast clip", ['n44','n15'], 35, "", "UF", [], "", 3),
("NEVILLE SAYS HAALAND WILL JOIN REAL MADRID. KEANE DISAGREES", "Neville, Keane, Haaland", "podcast/conflict", ['n45'], 43, "", "UFW", [], "", 3),
("SCHOLES ON ARSENAL'S VINÍCIUS IDEA", "Scholes, Vinícius", "podcast clip", ['n46'], 21, "", "SVF", [], "", 3),
("'ARTETA GOT IT WRONG WITH MBAPPÉ' — THE OVERLAP", "Arteta, Mbappé, Neville", "podcast clip", ['n46','n01'], 12, "", "SHF", [], "", 4),
("LUIS ENRIQUE REPORTEDLY WANTS THE PREMIER LEAGUE", "Luis Enrique", "podcast/rumour", ['n47'], 12, "", "UR", [], "", 2),
("LAMPARD: WHY COVENTRY SINGLED OUT DECLAN RICE", "Lampard, Rice, Bellingham", "podcast (фон)", ['n48'], 69, "", "U", [], "поза вікном", 1),
("MBAPPÉ LEFT NIKE AFTER 20 YEARS. FOR A SWISS RUNNING BRAND", "Mbappé, Thierry Henry, On", "brand story", ['n49'], 71, "", "SHNX", [], "", 4),
("MBAPPÉ'S NEW BOOTS ARE SPRAYED ON IN THREE MINUTES", "Mbappé, On", "brand/product", ['n49'], 71, "", "SHNX", [('BFM Business short', 'https://www.youtube.com/shorts/j0oei6Y6-_M', '2026-12-09')], "", 5),
("HAALAND EARNED $85M IN 2026. FOOTBALL WAS NOT ALL OF IT", "Haaland", "brand + quiz", ['n50'], 56, "Forbes 2026 estimate? A $45M B $85M C $125M", "WNQX", [], "", 3),
("HAALAND CO-FOUNDED A CHESS COMPANY", "Haaland", "player business", ['n51'], 82, "", "WX", [], "липень — фон", 2),
("HAALAND HAS HIS OWN YOUTUBE CHANNEL. HERE IS WHY", "Haaland", "personal/business", ['n50'], 68, "", "WX", [], "", 1),
("PSG WAIT IN QATAR. PALMEIRAS OR SUNDOWNS?", "PSG, Palmeiras, Sundowns", "news preview", ['n54'], 49, "", "N", [], "не перевірено (verified:false)", 1),
("LUIS ENRIQUE: 'ONE OF THE WORST MATCHES WE PLAYED'", "Luis Enrique, PSG", "interview", ['n55'], 41, "", "F", [], "", 2),
("DEMBÉLÉ IS ZEGNA'S FIRST FOOTBALL AMBASSADOR", "Dembélé", "brand (фон)", ['n64','n55'], 70, "", "SH", [], "Dembélé медіана 1074; поза вікном", 2),
("EMI MARTÍNEZ: 'BIRMINGHAM IS A CEMETERY'", "Emiliano Martínez", "interview/conflict", ['n56'], 54, "", "UF", [], "UK-реакція; Martínez 123' — 999", 5),
("BOURNEMOUTH WON 11 IN A ROW. THEN LOST TWICE", "Bournemouth, Kroupi", "news", ['n58'], 15, "", "UN", [], "", 1),
("ENZO COST £125M. HE SAYS HE WON'T CELEBRATE", "Enzo Fernández, Maresca", "interview preview", ['n59'], 40, "", "UN", [], "", 3),
("MARESCA ON CHELSEA: 'DO I HAVE REGRETS?'", "Maresca", "interview", ['n59'], 41, "", "U", [], "", 2),
("WHO IS SECOND IN THE PREMIER LEAGUE?", "Arsenal, Man City, Liverpool", "quiz/table", ['n61'], 81, "Who is second after 14 games? A Liverpool B Man City C Brighton", "UNQ", [], "t06 подібний — 23 перегляди: таблиця без героя слабка", 1),
("SAKA'S DOCUMENTARY: 'THE TIME IS NOW'", "Saka, Henry", "show/doc", ['n62'], 23, "", "U", [], "дата релізу не підтверджена", 2),
("SEMENYO SIGNED WITH A TEA BRAND", "Semenyo", "brand (фон)", ['n63'], 68, "", "UX", [], "поза вікном", 1),
("BELLINGHAM BOUGHT INTO CRICKET, A REPORT SAYS", "Bellingham", "player business", ['n65'], 82, "", "X", [], "слабке джерело — не брати без перевірки", 1),
("BECKHAM IS SUING OVER HIS OWN PERFUME", "David Beckham", "player business", [], 82, "", "SX", [('AP short', 'https://www.youtube.com/shorts/bM9592WFPH8', '2026-11-18'), ('AP Archive short', 'https://www.youtube.com/shorts/mJ9XZh6hLM4', '2026-11-23')], "", 3),
("MBAPPÉ IS FRANCE'S ALL-TIME TOP SCORER", "Mbappé", "stats/record", [], 62, "", "SHN", [('FIFA short', 'https://www.youtube.com/shorts/af6hbHyQn34', '2026-12-04')], "", 3),
("'SIR HARRY KANE?' KANE ON THE KNIGHTHOOD TALK", "Harry Kane", "interview", [], 61, "", "W", [('Sky Sports short', 'https://www.youtube.com/shorts/LXmiEGQHGt4', '2026-10-29')], "", 1),
("HENRY COMPLIMENTED JUDE. JUDE HAD NO WORDS", "Bellingham, Henry", "show/appearance", [], 20, "", "SF", [('CBS Golazo short', 'https://www.youtube.com/shorts/3fWnXnZN3YA', '2026-12-10')], "", 3),
("MBAPPÉ ON KIDS WHO COPY HIS CELEBRATION", "Mbappé", "interview", ['n05'], 26, "", "SHF", [('CBS Golazo short', 'https://www.youtube.com/shorts/dznWgcbxQP4', '2026-12-10')], "", 3),
("ANGRY GINGE TOLD ROONEY THE UNITED SCORES", "Rooney, Angry Ginge", "show/appearance", ['n19'], 30, "", "UF", [('TNT Sports short', 'https://www.youtube.com/shorts/mB4ZV5W6uqA', '2026-12-09')], "", 3),
("POCHETTINO STOPPED TO TALK TO A PROTESTING FAN", "Pochettino", "conflict", ['n15'], 52, "", "UF", [('Men in Blazers short', 'https://www.youtube.com/shorts/JqiKio6Jpzk', '2026-12-05')], "", 3),
("BRUNO FERNANDES: 'I JUST WANT TO PLAY FOOTBALL'", "Bruno Fernandes", "interview", ['n14'], 57, "", "U", [('DAZN short', 'https://www.youtube.com/shorts/Q5QtFwvR1nk', '2026-12-05')], "t03 Fernandes 47 — слабко", 1),
("DECLAN RICE SIGNED AGAIN. UNITED SAID 'TOO MUCH'", "Declan Rice", "news + callback", ['n57'], 59, "", "UN", [('Arsenal short', 'https://www.youtube.com/shorts/IhipHqf_s9U', '2026-12-08')], "", 3),
("HOW HEAVY IS THE BALLON D'OR? KANE ANSWERED", "Harry Kane", "show/quiz", ['n06'], 65, "", "WQ", [('GOAL short', 'https://www.youtube.com/shorts/WCBcB-Z612k', '2026-10-27')], "", 1),
("CUNHA ASKED A UNITED FAN FOR HIS PEN", "Cunha", "personal/fun", [], 45, "", "U", [('ESPN FC short', 'https://www.youtube.com/shorts/2BttbjcTRCU', '2025-11-25')], "", 1),
("WHY WAS PEDRI HOLDING LAMINE'S PHONE?", "Pedri, Yamal", "personal/fun", [], 27, "", "SH", [('433 short', 'https://www.youtube.com/shorts/rK2ae5xuqdg', '2026-12-09')], "", 2),
("COURTOIS: 350 GAMES FOR MADRID", "Courtois", "record/personal", [], 85, "", "N", [('Real Madrid short', 'https://www.youtube.com/shorts/BRRAhBwkuCk', '2026-12-05')], "", 1),
("HØJLUND EXPLAINED HIS CELEBRATION", "Højlund", "interview", [], 40, "", "F", [('TNT Sports short', 'https://www.youtube.com/shorts/9DL0D8fHwYg', '2026-11-25')], "", 1),
("BLIND RANK 2026: KANE, MBAPPÉ, YAMAL, MESSI", "Kane, Mbappé, Yamal, Messi", "quiz/blind-rank", ['n05','n06','n31'], 46, "Who scored most in 2026? A Messi B Kane C Mbappé", "SHNQF", [], "формат Overlap «blind rank»", 4),
("INVINCIBLES V THIS ARSENAL: WINLESS IN SIX", "Arsenal", "debate", ['n03'], 81, "", "UF", [], "", 2),
("SEE THE BOOTS, SAY THE PLAYER: MADRID EDITION", "Vinícius, Mbappé, Bellingham", "quiz/visual", ['n01','n04'], 39, "Whose boots? A Mbappé B Vinícius C Bellingham", "SQF", [], "формат Overlap «see the kit»", 3),
("WHO IS THE BIGGER CLUB NOW: LIVERPOOL OR UNITED?", "Liverpool, Man United", "debate", ['n61','n16'], 37, "", "UF", [], "", 2),
("HAS FFP RUINED FOOTBALL? CITY'S 958 PAGES", "Man City", "podcast/debate", ['n20'], 32, "", "UF", [], "", 2),
("A FORMER PREMIER LEAGUE CHIEF SAYS THE GLAZERS WILL SELL IN 2027", "Glazers", "news/claim", [], 55, "", "UR", [('talkSPORT short', 'https://www.youtube.com/shorts/_s0YEHTZfJo', '2026-12-08')], "", 2),
("MESSI 41, RONALDO 31: THE 2026 GOAL RACE", "Messi, Ronaldo", "quiz/versus", ['n31','n25'], 7, "Who scored more in 2026? A Ronaldo B Messi C level", "SHNQ", [], "", 4),
("VINÍCIUS: 3 GOALS. MBAPPÉ: 8 IN THE UCL ALONE", "Vinícius, Mbappé", "stats/contrast", ['n04','n02'], 62, "", "SVN", [], "", 3),
("KANE WON BY 28. WHO FINISHED THIRD?", "Kane, Mbappé, Yamal", "quiz", ['n05'], 49, "Who was third? A Yamal B Dembélé C Vinícius", "SHNQ", [], "", 3),
("RUMOUR: MILAN ARE PUSHING FOR ENDRICK", "Endrick", "transfer", ['n41'], 83, "", "R", [], "", 1),
("HE SCORED AT 90+9. NOW ARSENAL ARE LINKED", "Ezzalzouli", "transfer/news", ['n34','n41'], 83, "", "UR", [], "", 1),
("LIVERPOOL ARE 7TH IN EUROPE. VAN DIJK'S KNEE IS SWOLLEN", "Liverpool, Van Dijk", "news", ['n12'], 15, "", "U", [], "", 1),
("RONALDO IS THE ONLY MAN TO SCORE AT SIX WORLD CUPS", "Ronaldo", "record", ['n25'], 62, "", "SHN", [], "", 3),
("MADRID ARE SIX FROM SIX IN EUROPE. IN SPAIN THEY ARE EIGHT BEHIND", "Real Madrid, Mourinho", "news/paradox", ['n01','n35'], 49, "", "HN", [], "", 2),
]
TOP10 = {1: 't14_01', 2: 't14_02', 9: 't14_03', 13: 't14_04', 22: 't14_05', 65: 't14_06', 17: 't14_07', 35: 't14_08', 58: 't14_09', 29: 't14_10'}

def ref(r):
    if r == 'p05':
        u, n, d, v = OWN['p05']; return {'url': u, 'channel': n, 'date': d, 'views': v, 'format': 'quiz'}
    c = comp[r]; return {'url': c['url'], 'channel': c['channel'], 'date': c['upload_date'], 'views': c['views'], 'format': c['format'], 'title': c['title']}

out = []
for k, (hook, heroes, fmt, nids, r, quiz, why, extra, note, prio) in enumerate(I, 1):
    srcs = [{'name': news[n]['publisher'], 'url': news[n]['source_url'], 'date': news[n]['pub_date'], 'status': news[n]['status'].split(' ')[0], 'verified': news[n]['verified'], 'news_id': n} for n in nids]
    srcs += [{'name': a, 'url': b, 'date': c, 'status': 'VIDEO', 'verified': True} for a, b, c in extra]
    fresh = max([news[n]['date'] for n in nids] + [c for _, _, c in extra])
    status = 'RUMOUR' if 'R' in why else ('REPORTED' if any(s['status'] == 'REPORTED' for s in srcs) else 'CONFIRMED')
    refs = [ref(r)]
    if 'Q' in why: refs.append(ref('p05'))
    out.append({'no': k, 'hook': hook, 'heroes': heroes, 'format': fmt, 'quiz': quiz or None,
                'why': '; '.join(WHY[c] for c in why) + (f'. {note}' if note else ''), 'priority': prio,
                'freshness_date': fresh, 'status': status, 'sources': srcs, 'reference_videos': refs,
                'top10_id': TOP10.get(k)})
assert len(out) == 100, len(out)
for o in out:
    assert o['sources'] and o['reference_videos']
json.dump(out, open(f'{V14}/research_100.json', 'w'), ensure_ascii=False, indent=1)

L = ["# v14 · RESEARCH 100 — кандидати", "",
     "100 ідей = свіжа новина (`NEWS_FRESH.md`) × формат конкурента (`data/shorts.json`). Машинна версія: `research_100.json` (генерує `_tools/build_research100.py`).", "",
     "Колонки: **P** — пріоритет 1–5 (5 = найсильніше для нас); **Свіжість** — дата події; **Статус** — CONFIRMED / REPORTED / RUMOUR; **Чому** — зв'язок із нашими даними (`CHANNEL_ANALYSIS.md`). ⭐ = обрано в топ-10.", "",
     "Перевірка посилань: усі YouTube-референси взято з метаданих yt-dlp 2026-12-11 (відео існували на дату збору). Джерела новин: 60/65 відкрито WebFetch 2026-12-11; неперевірені позначені `verified: false` у JSON (n53/n54-подібні, n62–n65). Посилання Instagram/Threads у цьому списку **відсутні**: публічні permalinks без логіну знайти не вдалося (GAP, див. `CHANNEL_ANALYSIS.md §3.3`).", "",
     "| # | P | Хук (EN) | Герої | Формат | Quiz-кандидат | Свіжість | Статус | Джерела | Референс | Чому спрацює |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for o in out:
    s = ' · '.join(f"[{x['name']} {x['date']}]({x['url']})" + ('' if x['verified'] else ' (не перев.)') for x in o['sources'])
    rf = ' · '.join(f"[{x['channel']} {x['date']}, {x['views']:,}]({x['url']})" for x in o['reference_videos'])
    star = ' ⭐ ' + o['top10_id'] if o['top10_id'] else ''
    L.append(f"| {o['no']}{star} | {o['priority']} | {o['hook']} | {o['heroes']} | {o['format']} | {o['quiz'] or '—'} | {o['freshness_date']} | {o['status']} | {s} | {rf} | {o['why']} |")
L += ["", "## Підсумок", "", f"- Пріоритет 5: {sum(o['priority']==5 for o in out)}; 4: {sum(o['priority']==4 for o in out)}; quiz-кандидатів: {sum(bool(o['quiz']) for o in out)}; RUMOUR: {sum(o['status']=='RUMOUR' for o in out)}.",
      "- Формати представлені: news, personal story, brand, player business, conflict, show/appearance, interview, podcast, quiz, stats, transfer.",
      "- Відкинуто з етичних причин: вирок/виправдання Dani Alves (n32) — тема сексуального насильства, не формат розважальних Shorts; операція Pérez (n33) — здоров'я людини, без футбольного кута."]
open(f'{V14}/RESEARCH_100.md', 'w').write('\n'.join(L))
print('ok', len(out))
