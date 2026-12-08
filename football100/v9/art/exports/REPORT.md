# V9 montage report (2026-11-27)

28 exports: 14 masters in `master/`, 14 short releases in `short/`, edit lists in `edl/` (JSON + CSV), thumbnails in `thumb/`, contact sheets in `review/`, raw checks in `verify.json`.
Builder `v9/art/_src/assemble24.py`, checker `v9/art/_src/verify24.py`. Format: H.264 1080x1920 SAR 1:1, constant 24 fps, yuv420p, AAC stereo 44.1 kHz, faststart.

Every export = 3 cover frames + animation + animated end card. All 28 passed: ffprobe stream fields, decoded frame count, A/V duration, each animation frame matched against its planned PNG (centre band), loudness, true peak, caption and narration bounds.

| ID | Sources used (PNG) | Master frames (anim + card) | Master s | Short frames (anim + card) | Short s | LUFS m/s | Short scenes | Patched shots |
|---|---|---|---|---|---|---|---|---|
| 079 | 875 | 1004 (875+126) | 41.83 | 693 (570+120) | 28.88 | -14.9/-14.9 | 1, 2, 3, 5, 7 | s7k1, s7k2, s7k3 |
| 097 | 888 | 1012 (888+121) | 42.17 | 709 (594+112) | 29.54 | -14.5/-14.6 | 1, 3, 4, 6, 7 | s6k2, s7k4 |
| 091 | 986 | 1114 (986+125) | 46.42 | 653 (538+112) | 27.21 | -14.5/-14.5 | 1, 4, 5, 6 | - |
| 096 | 889 | 1016 (889+124) | 42.33 | 593 (478+112) | 24.71 | -14.5/-14.6 | 1, 3, 5, 6 | s6k1 |
| 010 | 973 | 1101 (973+125) | 45.88 | 615 (500+112) | 25.62 | -14.6/-14.7 | 1, 5, 6, 7 | s6k4, s7k3 |
| 021 | 926 | 1053 (926+124) | 43.88 | 613 (498+112) | 25.54 | -14.5/-14.5 | 1, 5, 6, 7 | s6k1, s6k3 |
| 028 | 1025 | 1148 (1025+120) | 47.83 | 662 (547+112) | 27.58 | -14.6/-14.6 | 1, 2, 4, 7 | - |
| 059 | 975 | 1094 (975+116) | 45.58 | 642 (527+112) | 26.75 | -14.6/-14.5 | 1, 2, 5, 6 | - |
| 061 | 964 | 1093 (964+126) | 45.54 | 678 (559+116) | 28.25 | -14.6/-14.6 | 1, 3, 4, 7 | - |
| 067 | 968 | 1092 (968+121) | 45.50 | 638 (523+112) | 26.58 | -14.5/-14.5 | 1, 2, 4, 7 | s4k1 |
| 069 | 948 | 1070 (948+119) | 44.58 | 643 (522+118) | 26.79 | -14.5/-14.5 | 1, 2, 5, 7 | s2k3 |
| 070 | 953 | 1079 (953+123) | 44.96 | 620 (502+115) | 25.83 | -14.6/-14.7 | 1, 3, 5, 7 | - |
| 072 | 946 | 1074 (946+125) | 44.75 | 696 (581+112) | 29.00 | -14.6/-14.6 | 1, 4, 5, 6 | s4k1, s5k2, s6k1, s6k3 |
| 074 | 933 | 1058 (933+122) | 44.08 | 595 (480+112) | 24.79 | -14.6/-14.6 | 1, 4, 5, 6 | s6k3 |

## Deviations from the brief
- Masters and shorts use repaired copies from `v9/art/_src/patch/` for the shots in the last column (broken lettering, headless or duplicated characters, paste outlines). Original PNGs are unchanged (SHA-256 of all 13,249 verified).
- Shorts: at joins the original edit never had, both six-frame transition halves are cut; narration may cross a picture cut by up to 0.45 s. One word ("Next,") removed in 010.
- Question card ends before the last shot in 010 and 074, where it covered lettering or the scoreboard.

## Not checked
- No listening test: audio was measured (loudness, peak, timing), not heard.
- Visual review used sampled frames, not real-time playback. Minor art faults remain (flat bust cuts, floating props, stiff pose swaps, small seams).
- Likeness of real people was not judged.

## Publication (2026-11-27)
Short releases published Public:

- 091: https://youtube.com/shorts/v0Zg6PoPI8U
- 028: https://youtube.com/shorts/B85A8Zbptbs
- 059: https://youtube.com/shorts/OV_vcCdPCpA
- 079: https://youtube.com/shorts/Dvb34WQOSD0
- 061: https://youtube.com/shorts/nkZK_XPQhiM
- 070: https://youtube.com/shorts/oU7VnFcekKo
- 097: https://youtube.com/shorts/Tk8sqZgixLo
- 096: https://youtube.com/shorts/n5CoUfjsqHU
- 010: https://youtube.com/shorts/xGccZxrym8g
- 067: https://youtube.com/shorts/xoheEu1kgjU

Not published: 069, 021, 072, 074 (YouTube daily upload limit). Not scheduled (the scheduled task was refused by the permission check); publish after 2026-11-28 23:00 CET when the user asks.
Not done: pinned comments. "AI use" disclosure left unanswered. Older versions of the 10 repeated stories are still on the channel.

## Update 2026-11-28: master repairs and real-media inserts
- The 14 defective shots that remained in 8 masters (079 s6k2; 091 s2k3; 059 s4k3; 067 s3k2 s3k3 s5k1 s6k3; 069 s4k1; 070 s2k1; 072 s2k3 s7k3; 074 s3k3 s5k3 s7k2) are repaired in patch copies. 13 passed an adversarial frame check; 059 s4k3 failed on stray fragments, was fixed afterwards and checked on every 6th frame only.
- Masters 059 067 069 070 072 074 079 091 and shorts + upload copies 069 072 074 rebuilt. verify24.py: 28 exports, 0 problems. 13249 original PNG unchanged.
- Published shorts were not rebuilt or re-uploaded.
- New: v9/art/_src/realcut.py cuts licensed photos/clips into a master (tested with synthetic media only). Candidates: v9/art/inserts/PROPOSAL.md. Nothing downloaded; broadcast/club footage is not used.
