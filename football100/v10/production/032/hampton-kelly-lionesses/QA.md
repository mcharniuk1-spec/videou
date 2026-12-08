# 032 release QA

**Verified local release master** `032-hampton-kelly-lionesses.mp4`.

**Title** HAMPTON SAVED TWO. SHE DIDN’T KNOW KELLY COULD WIN IT.

**Master SHA-256** `bdcc5847b708c481b910a870378732927305d574595ea66ba4b211e46a0ac8fa`.

**Event key** `2025-07-27-womens-euro-final-hampton-kelly-shootout-homecoming`. Event key SHA-256 `d9011fa61ec14ae791403c304eff45271e03692b89a1c4c60306f05ecdcbaa86`.

- Master decoded from start to finish with `ffmpeg -v error -xerror`. H.264 1080×1920, CFR 24 fps, 677 frames and 28.208333 s. Stereo AAC at 44.1 kHz. Measured −14.6 LUFS and −1.5 dBTP.
- Canonical authenticated camera range `[0,677)`. Full-portrait view of the exact 29 July creator camera remains visible in all frames. All EDL source intervals are separate and non-overlapping. Every encoded frame was compared to its original planar projection outside the overlays, including the native source mark where it is visible. After removal of the upload’s periodic duplicate-frame cadence, 644 of 659 within-shot adjacent steps (97.72382%) exceed the source-motion threshold. The master uses real recorded frames without interpolation or still-only holds.
- Two original goalkeeper poses and separate original glove and ball props create 24 transparent artwork frames `[120,144)` (3.54505%). The authentic DCMS portrait inset spans `[34,62)`, 28 frames (4.13589%). Both sit over continuous camera motion. All extra illustration and static portrait pixels occur within 52 of 677 frames, or 7.68095%. The other 625 frames (92.31905%) use camera with ordinary captions only.
- The first frame opens on the actual CHAMPIONS bus. The opening context dates the original footage to London’s 29 July 2025 homecoming. The direct original recording shows both buses and spectators. The UEFA final occurred on 27 July in Basel. Official facts check covers Mead’s first penalty miss, Hampton saving from Caldentey and Bonmatí, Kelly’s equaliser assist and deciding penalty, the 3–1 shoot-out score and the FA’s 65,000 homecoming figure. Hampton’s quote comes from her published FA account and is read by the narrator.
- The full-resolution spherical original is the creator’s verified CC BY 4.0 camera. Its author mark is retained in a live source orientation, and any panoramic reframe follows the buses and audience without a mark-masking operation. Original audio was replaced completely. The official same-day DCMS Hampton photo’s public-domain mark was verified at its direct original. The file is attributed under OGL 3.0. Raph_PH’s actual Kelly photo is separately attributed under CC BY 4.0. Both actual publication photos are available as source files.
- `032-en-GB.srt` contains 27 uppercase cues of one to three words. Minimum duration 300 ms. Last cue ends 26.263 s. Standalone covers 1080×1920 and 2160×3840 include both actual faces. `OPERATOR.md` records thumbnail times 2.041667 s for the Hampton hook and 27.708333 s for the caption-free live frame. Public copy is separate.
- No same-event hits across 104 current release slots, 100 legacy stories, 50 public channel metadata rows and two publication ledgers with 10 entries each at check. The original slot concerned the men’s Nations League and is a distinct storyline.
- [Per-frame checks](qa/verification.json), [normalised coverage](motion-coverage.json), [source timing](edl.json), [cover](poster.jpg), [operator notes](OPERATOR.md), [source ledger](SOURCES.md), [public title and description](metadata.txt).
