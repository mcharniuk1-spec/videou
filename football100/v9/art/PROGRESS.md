# Football100 V9 progress

- 079 in production. Created cast/locations model sheet, 21-shot storyboard and 1080×1920 cover.
- Scene 1 uses freshly generated layered artwork. Reviewed five sampled frames per shot. Drawn pose swaps and independent layer movement are visible. This pass does not yet include independently articulated joints in every in-between, every prescribed camera move, or a separately articulated crowd section. These are review items before final acceptance.
- 079/s1k1: 33 frames, five drawn poses plus animated crowd and prop. 079/s1k2: 45 frames, four drawn keeper poses plus bending interpolation and independent ball. 079/s1k3: 33 frames, five drawn Pat poses and outgoing ball wipe. The wipe temporarily covers the scene's lettering.
- Continuation prompt: CONTINUOUS_PRODUCTION_PROMPT.md. It keeps exact master frame counts and derives 10–30-second edits from the same original imagery.
- 079/s2k1: 44 frames, four drawn ladder poses and the incoming half of the same ball wipe. Checked the first pair of transition halves and sampled middle frames.
- Verification: 4/21 shots and 155/875 frames pass for 079. All 155 hashes checked for uniqueness within their shot. Overall 4/318 shots and 155/13,249 frames. Resume at 079/s2k2 (44 frames); 13,094 planned frames remain. No full master or 10–30-second release exists yet.
- 079/s2k2: 44 new distinct frames passed the V9 checker. Four drawn poses with measuring-line animation. A replacement plate keeps both ladder rails and club signs visible. The small background lettering and alignment of Pat's reach to the ladder need another visual pass before release.
- Latest handoff: 5/318 shots and 199/13,249 PNGs; 13,050 frames remain. Continue from 079/s2k3. The contact sheet is 079/contact.png.
- 079/s2k3: 45 distinct frames passed. Illustrated back, edge and lettered front sign cels; swinging sign reveals “Bottom of League Two.” Outgoing whip is provisional until joined to 079/s3k1; the text appears on the reveal.
- Verified full checker: 6/318 shots, 244/13,249 frames. Continue at 079/s3k1 (33 frames). 13,005 frames remain.
- Parallel production checkpoint: root 079 → 010, agent 097 → 021, agent 091 → 028, agent 096 → 059. Each lane writes only its own video and source tree. Remaining videos continue in plan order as slots free.
- 079 technical complete: 21/21 shots, 875/875 PNGs, 875 distinct SHA-256 values; middle-frame sheet at 079/contact.png. More visual review is required for articulation and transition alignment, the faint sign matte in s2k3, and the framing of the isolated legs in s5k2.
- 097 technical complete: 23/23, 888/888. 091 technical complete: 25/25, 986/986. 096 technical complete: 23/23, 889/889. Shot-specific visual issues remain in each lane's QA notes.
- 021 technical complete: 25/25 shots and 926/926 distinct PNGs. See per-video visual review.
- 010 technical complete: 26/26 shots and 973/973 PNGs. Contact at 010/contact.png. Retain visual QA items for localized in-between articulation, physical placement of text cards, and exact match cut from s6k4 to s7k1. A shot-level checker pass alone does not close these.

- Final V9 PNG handoff after MAXITO remounted. Exact inventory verified against the plan, with all 14 videos and 318 shots accounting for 13,249 PNGs. Per-video V9 checker results and targeted rechecks after replacements cover the complete set. Motion and composition caveats remain in per-video QA notes.
- Final recovered videos: 069 22/22 shots, 948 frames; 070 22/22, 953; 072 21/21, 946; 074 21/21, 933.
- Montage handoff: CLAUDE_V9_MONTAGE.md and MONTAGE_TIMELINE.csv (318 integer-frame ranges at 24 fps). Narration WAV and timing JSON, plan music and all requested sound effects found for all 14 videos. Video exports and sound-on review are the montage phase.
