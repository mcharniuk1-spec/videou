# 106 · Release verification

**Complete local production.** 31.375 s and 753 CFR24 frames at 1080 × 1920. H.264 and 44.1 kHz stereo AAC, full output decode passed. Measured −14.5 LUFS and −2.8 dBFS true peak.

- 744 frames of the intact source-camera panel over 19 independently selected, non-overlapping original cuts. All 744 are matched against decoded source windows. Mean panel luma error 1.5674, max 2.1399. 722 measured within-shot changes above 0.1. **98.8048% real picture**, **3.0544% generated**. The first nine frames are a live-readable real-photo cover. The generated editorial header moves for 23 frames below the authentic footage.
- The full source frame preserves its authentic regional-government mark. The shot resolution is 640 × 360 natively. The player panel scales this archive without interpolating faces with generative software. The camera records the actual 25 May 2014 Madrid homecoming, and the final’s action is narrated with original music and football sound accents. Exact source cut ranges are in `106-edl.json`.
- Cover contains the real 2012 club photo of Ramos, his exact 25 May 2014 archival image, Modrić’s 2013 club photo and the 25 May 2014 balcony. Both still sizes open and pass JPEG integrity and dimensions. Cover at 0.250 s is present in the final. The in-video and separately openable native English UK cues use the same timed CAPS with 29 valid spans. Key cues 92:48, 1–1, 4–1 and the tenth trophy were checked in motion.
- The programme duplicate gate uses the 2014 Lisbon final, exact goal and regional reception evidence. The 2017 Cibeles parade and 2017 Super Cup remain separate story identities. Metadata includes AboutFootball.uk, title, source attribution and CC licence statements.

SHA-256 `501f58df24908c8e9a37d469cad5acc6940d1f7a0fc2fa15ea669b62fe1baa35`. [Original source review](SOURCES.md) · [Verification](qa/verification.json).
