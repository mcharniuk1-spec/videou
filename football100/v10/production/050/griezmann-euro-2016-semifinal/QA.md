# 050 Griezmann EURO 2016 semi-final release QA

Frozen title **GRIEZMANN’S DOUBLE ENDED A 58-YEAR WAIT | EURO 2016**.

Canonical event `2016-07-07-griezmann-euro-semifinal-germany-brace`. Event-key SHA-256 `19ea31eeda2e6837cadf342fe0f22a5ae048e7564984eff0ca876a3fed4c1881`. Master SHA-256 `8df2f1fbfb5891c10a69a7afd872dbd7c123975277b9638ad3b24378f2f8cd2f`.

## Release assets

- `050-griezmann-euro-2016-semifinal.mp4`, 30.041667 seconds, 721 frames, 1080 × 1920, CFR 24 fps H.264. A complete FFmpeg decode with `-xerror` passed. AAC stereo at 44.1 kHz. Measured −14.5 LUFS integrated and −1.5 dBTP.
- 21 independent source windows. Every decoded master frame matched its corresponding projected native camera patch, including the frames carrying overlays. All 700 within-shot frame pairs showed visible pixel change by the verifier. Native camera underlays continue through all 721 frames.
- The canonical checker excludes the 24 frames with a dated photo inset and all 26 frames that contain illustrated pixels. It reports **671/721 frames, 93.0652% real motion**, and **26/721, 3.6061% illustration**. The authentic photo inset occupies 3.3287%. No full-frame still, freeze, synthetic actor as a photograph or repeated source interval.
- `050-en-GB.srt` has 31 timed uppercase cues, one to three words per cue, minimum duration 300 ms, no timestamp overlaps. The final voice readback recognised Griezmann, Neuer, Lille and Marseille and matched the five script beats. Music and whistle/football Foley use original procedural audio. Crowd chants and other audio in the licensed source stay outside the master.
- `poster.jpg` 1080 × 1920 and `poster-4k.jpg` 2160 × 3840. Checked original athlete portraits, visible years, 2–0, the hook and About Football logo. The master’s 29.542s selectable frame is the native crowd plus the result. The opening alternative at 0.417s shows Griezmann’s archive photo, the 58-year hook and the exact Lille location.
- `art/` retains the generated atlas and six separated assets. `frames/` retains 26 unique 1080 × 1920 transparent frames bounded below source picture. Motion and authored prop progression checked separately from the native camera.

## Editorial, source and duplicates

- Three-part proof uses federation and UEFA references. The 58-year wait refers to major tournaments, beginning at the 1958 World Cup. The semi-final was in Marseille on Thursday 7 July 2016. The goals are accounted for in the federation record. The edit’s moving footage consists of Lille fans, the fan-zone entrance and original walk-throughs from MEMOIRES 2 LEGENDES’s camera. The date/venue cue establishes the distinction from the start.
- Final 21-window visual review and camera patch readback passed. Selected windows and reframes show fan-zone attendees, flags or the entry environment. Original source segments with an actual screen image, opening remarks, sung audio and the uploader’s later closing graphic are outside the edit. The authentic shots include the naturally variable motion of a handheld fan camera. The cover’s Neuer portrait is from a later international friendly and visibly labelled 2018.
- Release rights are credited at item level in `SOURCES.md` and `metadata.txt`. One original CC BY 3.0 camera and two separately credited CC BY-SA 4.0 photos. One additional exact CC upload with borrowed television images was excluded. The candidate Atlético–Bayern and other Griezmann footage holds are recorded in the source ledger.
- Duplicate queries covered all 104 current `QUEUE.tsv` rows, 100 legacy stories, V9 plan/beats/story, channel metadata snapshot, V9 and V10 publication records, old YouTube metadata and current newsroom slates. Results returned no Griezmann story, exact event key or source video ID. The related EURO 2016 slot 166 covers Portugal’s final and the parade in Lisbon, using different moving media and different football outcome.

`qa/verification.json` contains the frame-level readback, caption/cover checks, envelope measurements and digests. Canonical `motion-coverage.json` was checked using `../../check_motion_coverage.py`. `edl.json` shows actual source windows and authored insert frame bounds. `qa/final-frame-contact.jpg` is the final decoded contact sheet. No publication or Studio step was taken in this lane.
