"""v14 SFX library (types). Local paths are relative to research/football100/. Levels are dB relative to the VO
integrated loudness (VO bus = 0 dB ref, approx. -16 LUFS pre-master). 'max' = max uses per video."""
PX = 'https://pixabay.com/sound-effects/search/{}/'
MK = 'https://mixkit.co/free-sound-effects/{}/'
FS = 'https://freesound.org/search/?q={}&f=license:%22Creative+Commons+0%22'
SFX = [
 # id, name, purpose, use when, do NOT use when, max, level dB vs VO, local path or None, online link, family
 ('sub_drop','Sub drop / bass hit','вага хук-тайтлу в 0.0 с, посадка великого числа','перший кадр (хук-тайтл), одне велике число на відео','під словами VO довше 0.3 с; більше 2 разів; на сумні/травматичні новини',2,-18,'v13/music/sfx/bass-hit-deep.wav',MK.format('bass'),'impact'),
 ('impact_hit','Cinematic impact','поворот сюжету (травма, поразка, фінальне число)','рівно один «twist»-кадр','на голі/святкування (там — живий звук стадіону); поруч із sub_drop < 3 с',1,-18,'v13/music/sfx/impact-cinematic.wav',MK.format('impact'),'impact'),
 ('whoosh_soft','Air whoosh (soft)','озвучити cover-the-cut перехід між бітами (dot_wipe, streak, split_move)','перехід на межі біту, пік whoosh = середина (закритий кадр)','між шотами одного біту; на кожній склейці; голосніше −20 dB',3,-22,'v13/music/sfx/stadium-whoosh.wav',MK.format('whoosh'),'transition'),
 ('reverse_cymbal','Reverse cymbal / swell-in','підвести до хук-тайтлу або до reveal без quiz','за 0.6–1.0 с до великої картки','під VO; разом із riser',1,-24,None,PX.format('reverse%20cymbal'),'transition'),
 ('riser_short','Short riser','наростання перед twist у non-quiz відео','1 раз, за 1.5 с до twist','у quiz перед reveal (там тиша think); у сумних новинах',1,-24,'v6/sfx/riser.wav',PX.format('riser'),'transition'),
 ('ui_tick','UI tick','поява рядка A/B/C quiz, бирки ціни','по 1 на кожен рядок опцій','як «гроші»; на субтитрах; частіше ніж 3 підряд',3,-28,None,PX.format('ui%20click'),'ui'),
 ('card_ding','Card ding','подія reveal правильної відповіді','тільки reveal у quiz, атака ≥ 0.12 с до голосу','будь-де ще; в non-quiz',1,-16,'v13/music/sfx/card-ding.wav',MK.format('bell'),'ui'),
 ('split_flap','Split-flap flutter','перегортання цифр табло (S4 Ledger)','появи чисел у стилі S4','в інших стилях (стає «шаблоном»)',3,-26,None,PX.format('split%20flap'),'ui'),
 ('mech_roll','Mechanical counter roll','перекат цифр лічильника (S3 Odometer)','лічильник 988→1000','в інших стилях',3,-24,None,PX.format('mechanical%20counter'),'ui'),
 ('clock_tick','Clock tick','таймер затримки (S10)','лише 1–2 с на старті таймера','під усім відео; у think-паузі',1,-28,None,PX.format('clock%20tick'),'ui'),
 ('camera_shutter','Camera shutter','прес-цитата/фото-картка','появи цитати з прес-конференції або фото','на голі, таблиці, числа',2,-22,'v13/music/sfx/camera-shutter.wav',MK.format('camera'),'foley'),
 ('stamp_thud','Rubber stamp thud','штамп «REPORTED», «TOO OLD», цитата-штамп (S5, S6)','поява штампу/цитати','частіше 3 разів; на CONFIRMED-фактах (штамп = позначка статусу/цитати)',3,-18,None,PX.format('stamp'),'foley'),
 ('paper_flip','Paper flip','перехід на paper-картку (S6)','одна поява цитати на папері','в темних стилях',1,-24,None,PX.format('paper%20flip'),'foley'),
 ('tape_start','Tape/mic start','старт подкаст-рамки (S5)','перша секунда S5','в інших стилях',1,-22,None,PX.format('tape%20start'),'foley'),
 ('spray_hiss','Spray hiss','технологія розпилення бутс (S9)','кадр насадки','деінде',1,-20,None,PX.format('spray'),'foley'),
 ('boot_steps','Boot steps (tunnel)','лава/тунель/вихід гравців','кадр лави/тунелю без звуку трансляції','під VO голосніше −24 dB',1,-24,'v9/sfx/boot_steps_tunnel.mp3',MK.format('footsteps'),'foley'),
 ('ball_kick','Ball strike','удар по м\'ячу на кадрі удару','ТІЛЬКИ якщо в кліпі вимкнено власний звук і удар у кадрі','на типографічних картках; на числах «голів» (було в v11)',1,-14,'v13/music/sfx/ball-strike-thud.wav',MK.format('kick'),'football'),
 ('net_swish','Net swish','м\'яч у сітці','кадр сітки, якщо звук трансляції вимкнено','на картках «GOALS»',1,-18,'v9/sfx/net_swish.mp3',MK.format('soccer'),'football'),
 ('crowd_swell','Crowd roar swell','гол/святкування/спів трибун','реальний гол або спів у кадрі (−0.4 с до кадру)','на картках, на поразках, на новинах без натовпу',2,-22,'v13/music/sfx/crowd-roar-swell.wav',MK.format('crowd'),'football'),
 ('crowd_groan','Crowd groan','промах/поразка в кадрі','кадр голу суперника/промаху','на травмах (неетично), на картках',1,-22,'v9/sfx/crowd_groan.mp3',MK.format('crowd'),'football'),
 ('chant_bed','Crowd chant bed','фон протесту/трибун (S10)','2 с під кадрами натовпу','під VO-фактами довше 2 с',1,-26,'v13/music/sfx/crowd-chant-bed.wav',MK.format('crowd'),'football'),
 ('applause','Applause','нагорода/корона/трофей','кадр вручення','на «грошах», на поразках',1,-24,'v9/sfx/applause.mp3',MK.format('applause'),'football'),
 ('ref_whistle','Referee whistle','лише коли VO каже «kick-off / full time / penalty» і є кадр арбітра','кадр арбітра','як «перехід» або «увага» (v11 ставив свисток на «0 хвилин»)',1,-20,'v13/music/sfx/whistle-short.wav',MK.format('whistle'),'football'),
 ('sparkle','Sparkle shimmer','шоу-світ, корона (S8)','одна поява корони','у футбольних кадрах; більше 1 разу',1,-26,None,PX.format('shimmer'),'showbiz'),
 ('heartbeat','Heartbeat','RESERVE — особисте напруження (пенальті, рішення)','лише якщо VO прямо про нерви/тиск і без музики','у think-паузі (там тиша), на травмах',1,-26,'v13/music/sfx/heartbeat-single.wav',MK.format('heartbeat'),'reserve'),
 ('record_scratch','Record scratch','RESERVE — комічна зупинка; у v14 не використовуємо','—','у серйозних новинах (мультяшний штамп)',0,-24,None,PX.format('record%20scratch'),'reserve'),
 ('glitch_zap','Glitch zap','RESERVE — для RGB-split у streak-переходах, якщо власник попросить «цифровий» шар','—','разом із whoosh на тому самому переході',1,-26,None,PX.format('glitch'),'reserve'),
 ('notification_pop','Phone notification','RESERVE — для сюжетів про соцмережі (Snapchat Haaland, n60)','поява скріншоту поста','деінде',1,-24,None,PX.format('notification'),'reserve'),
 ('coins_cash','Coins / cash register','RESERVE / ЗАБОРОНЕНО за замовчуванням: був головною помилкою v11 (монети на трофеях)','тільки сюжет буквально про готівку','на трофеях, рекордах, «вартості» гравця',0,-24,'v11/sfx/coins_clink.mp3',MK.format('coins'),'reserve'),
 ('cartoon_boing','Boing / pop / marimba (v3)','ЗАБОРОНЕНО: мультяшні звуки v3/v9','—','завжди',0,0,'v3/sfx/boing.wav',None,'reserve'),
]
