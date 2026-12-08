# t01 build lane edits (2026-12-06), backup stories/t01.json.bak_build
- L3 hero 1921: trigger first->Pochettino, len 1.6->2.4 (validator min 2.4; was spanning streak cut)
- L8: gap_s 0.12->1.02, hero trigger one->about, len 2.0->2.4 (hero no longer spans the hourglass cut)
- L9: hero trigger safety->time, len 2.4; show='MY READ: ONE WIN BUYS' (caption no longer repeats SAFETY); shots 14 alone -> 14 (1.55 s) + 02 dissolve (clip 14 only 1.10 s)
- 15 ARCHIVE lower-third names: ' 2026' dropped (date repeated in hero subs; clears 'same text' warnings)
- L2: gap_s 0.12->1.02 so quiz rows A/B/C stay complete >= 2.2 s before the pill (validator warning), +0.9 s total
- L8 shots: 06 alone (1.3 s clip in a 3.03 s slot after the added gap) -> 06 (1.65 s) + 02 dissolve; LT 28 NOV len 1.9->1.65; new LT ARCHIVE 25 NOV for clip 02 (t_offset 1.8, len 1.2)
- L9 shots: second shot 02 -> 05 (in_s 1.5, Shaw, Newcastle 2-1 Man Utd 2 Dec, because 02 now sits in L8); LT 28 NOV len 2.6->1.5; new LT ARCHIVE 2 DEC for clip 05 (t_offset 1.65, len 1.1)
- L4, L7 streak transition_in.frames 28 (0.93 s; validator recommends >= 0.8 s)
- L2 shots: 03 dur 2.6->3.0, 04 2.4->2.8 (05 takes the rest, 4.6 s) so no freeze > 1 s after the +0.9 s gap; LT ARCHIVE 2 DEC len 9.3->10.2
- L4 shot 08 dur 3.0->3.3 (clip 09 freeze 1.11 s -> ~0.8 s); L13 shot 15 dur 1.8->2.4 (clip 01 freeze 1.09 -> ~0.5 s), LT 30 AUG len 1.6->2.3, LT 25 NOV t_offset 1.9->2.45 len 1.3->1.0 (ends before end card)

# t01 build lane pass 2 (2026-12-07), backups stories/t01.json.bak_build2, clips/01.mp4.bak_ghost, clips/11.mp4.bak_ghost
- CLIP 01 re-prepped: --in 0.2 -> 0.32 (1.30 s). Source frames 0-1 were the previous scene (goal + crypto.com board): 2-frame ghost at video frame 0 and in the think shot. Seen in frame 0 / 45.9 s.
- CLIP 11 re-prepped: --in 3.6 -> 3.66 (1.97 s). Output frame 0 was a wide shot.
- L1 split into two lines, wording unchanged: story "Eight points after thirteen games. Seventeen Premier League teams." (captions now shown, shots 03 2.6 s + 04 dissolve, LT ARCHIVE 2 DEC at_word Eight len 10.2, hi Eight/Seventeen, gap_s 0.25) and quiz_q "How many went down? A, five. B, eight. C, ten." (shot 05 rate 0.55, gap_s 1.25). Reason: the quiz_q role hides all captions, so the first 4.7 s of the question line had no text and no card.
- quiz.trigger_words.card "Seventeen" -> "How" (card enters on the question; rows empty 1.3 s instead of 4 s).
- L1b gap_s 1.02 -> 1.25 so rows A+B+C stay complete >= 2.2 s before the pill.
- L2 lower third (Pochettino) role "Appointed 13 Nov after Carrick's sacking · ex-Spurs, Chelsea, PSG" -> "Appointed 13 Nov after Carrick's sacking" (ran to x~1047, outside safe x 1032).
- transition_in: halftone frames 24->12 hold 0.067; hourglass frames 30->24 hold 0.067 (black interval 0.233 s -> 0.133 s and 0.133 s -> 0.100 s).
- Result: 57.40 s, validator 0 errors, 2 warnings (structural, see report). qc no_black_frames false: designed ink covers (halftone 14.63-14.77 s, hourglass 41.73-41.83 s ok <0.12, quiz reveal pinch 48.37-48.70 s).

# t01 story fix lane round 1 (2026-12-07), backups stories/t01.json.bak_fix1 (before the earlier r1 attempt), stories/t01.json.bak_r1lane (start of this pass), clips/18.mp4.bak_r1
- Earlier r1 attempt (04:20-04:43, same lane): fetched official Man Utd "Man Utd 3-1 Coventry City | Highlights" (raw/m16_src.mp4, moments m16-m18), prepped clips 16/17/18, Coventry shots in L5/L6/closer, story.hook {source,date 2026-12-03}, quiz.answer_sub "58.8 % were relegated", ding gain -16, respell Cunha/Pochettino, re-voiced (reveal "The answer is C.").
- This pass: freshness re-check (facts.md section 6). CLIP 18 re-prepped with real 50 fps slow-mo 0.5 (2.97 s); L5 story rate 0.55 removed (was rate+freeze 1.08 s, now uniform x0.75, no freeze).
- Tried a new clip 19 (Pochettino pre-kick-off close-up, src 2.64-3.40): every crop either cut the face at the eyes or showed the burned KICKOFF graphic; not used (files moved to scratch).
- L3 lower thirds: one card "ARCHIVE · 28 NOV / Man Utd 0-4 Brentford" (a first try named MAURICIO POCHETTINO, but the card ran 0.5 s into the Brentford-player shot 07) (t 0.3, len 2.1) ends before hero 1921 (was 2 cards, one overlapping the hero).
- L4 lower thirds: split around hero 18 % (t 0.3 len 1.35; t 4.14 len 1.8 "Brentford celebrate").
- L3 lead_s 0.42 (fitted to 0.287) so the first story caption starts after the quiz card has morphed into the pill (QA low 14.70-14.85).
- Accepted validator warnings: 4x G11 hero/lower_third overlaps in L7/L8 (kept so the archive stand-ins under the 69 % and 1-in-3 heroes stay labelled), quiz t_opt[2] 3.72, cover spacing 5.53 s.

# t01 story fix lane round 2 (2026-12-07, 07:40-08:10), backups stories/t01.json.bak_r2, moments.json.bak_r2, work/t01/voice_t01.json.bak_r2
- QA high (Carrick sentence over Pochettino's face): new clip 19 = wide Old Trafford shot, Man Utd 0-4 Brentford 28 Nov (cand/bren_mu_bfc.mp4 32.5-35.3, static centre crop, no identifiable person, no betting boards) under "Carrick was sacked after ten games" (14.83-17.47) with lower third ARCHIVE · 28 NOV / Man Utd 0-4 Brentford (15.13-17.38). Cut to clip 06 (Pochettino) at 17.467, before the spoken "Pochettino" (17.61); dur_s 2.62 chosen so the beat snap (beats 17.21/17.70) does not move the cut after the word. Hero 105 yrs enters 17.56 after the lower third has left. Clip 07 (Brentford player, Indeed shirt sponsor, not betting) under "lost his first three league games".
- QA med (soft x1.52 Pochettino face, clip 16): new clip 20 = wide Old Trafford shot at 0-0, Man Utd v Coventry 5 Dec (raw/m16_src.mp4 19.0-21.3, static centre crop) under "Then Saturday. Coventry," (26.67-28.53); clip 18 from 28.533 (word "three" 28.61). dot_wipe anchors -> clip:20. Clip 16 is no longer used (files kept).
- QA low (1 in 3 duplicated by caption): L8 show "" + srt "Opta now: about one in three." (the hero carries the words on screen).
- QA low (has_odds false): L5 vo "The market disagreed" -> "The odds disagreed"; re-voiced (all other lines identical text). publish.json has_odds true.
- QA low (1921 inference): hero kicker "Worst start in" / "105 yrs"; description sentence reworded to the Yahoo wording.
- QA low (hard cuts 31.83 clip 18->17 and 44.69 clip 05->10): accepted as deliberate in-beat hard cuts (a cover there would break the 3.5 s transition spacing).
- QA low (option "A, five" heard as "Of 5"): not respelt. After re-voice small.en hears "A" (0.73), base.en "of" (0.77). Rows appear on the voice anyway. Left as known defect (a respelling would need a tts_probe proof and could break the A trigger alignment).
- Status pill MARKET over an Opta model figure: kept (allowed tags are CONFIRMED/OFFICIAL/REPORTED/RUMOUR/MARKET; no MODEL tag in the core).
- Result: gfxjson 0 validator errors, 6 warnings (quiz t_opt[2] 3.72, cover spacing 5.57 s, 4x G11 hero/lower_third in L7/L8, pre-existing and accepted); qc pass true; 57.967 s; -14.0 LUFS, TP -1.5 (upload -1.4); think silence 2.505 s digital zero, music -19.5 dBFS RMS in the window; reveal Whisper "The answer is C" (base.en C 0.95, small.en C 0.95).
