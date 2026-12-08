# 113 · Napoli’s 33-year wait · release checks

**Master complete and verified locally.** Title `ONE OSIMHEN GOAL. NAPOLI’S 33-YEAR WAIT WAS OVER.` Event `2023-05-04-udinese-napoli-osimhen-33-year-scudetto`.

| Check | Result |
| --- | --- |
| Master | `export/113-osimhen-33-years.mp4` · H.264 · 1080 × 1920 · 24 fps CFR · 677 decoded frames · 28.208 s |
| Sound | 44.1 kHz AAC stereo · −14.60 LUFS integrated · −2.72 dBTP · British narration and distinct original bass, kick, ball, turn and crowd accents. |
| Actual moving picture | 667/677 frames (98.5229%) across 18 cuts from two attributed exact city dispatches. Main 16:9 panel remains uncut. All 649 within-window adjacent picture pairs show changed luminance. |
| Generated overlay | 21/677 frames (3.1019%) · original scarf and ball over existing municipal motion, above the source watermark. |
| Cover | Both 1080 × 1920 and 2160 × 3840 standalone JPEGs. Embedded clean cover at 0.35 s. Authentic Osimhen in Napoli kit, a clearly labelled 1989 Maradona portrait and actual 2023 crowd still. |
| Captions | 30 timed all-uppercase cues and English subtitle file. Phrase length is 1–3 tokens. 52′, 1–1, 1990 and 33 years visually emphasised. |
| Rights and accuracy | Two original WebTV Comune di Napoli captures licence-read as CC BY. Dark/soft margins derive from the same original picture. The opening “NAPLES · 4 MAY 2023” label establishes the crowd setting while factual voiceover takes the viewer through Udine. Archive photos exclude the goal itself and the 1989 portrait is clearly dated. |

I inspected the full-source contact sheets, start/middle/end of every used camera range and a final rendered contact sheet. Final windows exclude the brief mayor interview at the start of one candidate range and all third-party match pictures and native music. Selected scene faces are the people actually in the city crowd. The only exposure to press-source attribution is the municipality’s own embedded producer marks. Programme duplicate review includes 49 audited upload titles and descriptions, the current queue and historical v9 text. The one public Udinese string was an unrelated coaching CV mention.

`python3 verify.py` confirmed source interval/non-overlap, decoded the complete master without errors, checked captions and metadata, wrote frame proof and generated `export/SHA256SUMS.txt`. Final master SHA-256 `af7c96e9b3a8f8983953b513076c8657db62bfbcc3ffd47c7912b2c495ed516b`. [Source review](SOURCE-REVIEW.md) · [Window samples](qa/source-window-endpoints.jpg) · [Final contact sheet](qa/final-story-contact.jpg) · [Canonical motion evidence](export/motion-coverage.json) · [Decoded motion update](qa/decoded-motion.json).
