# 023 Bilbao release QA

**Verified local release master** `023-bilbao-gabarra.mp4`.

**Title** BILBAO WAITED 40 YEARS TO PUT THE COPA DEL REY ON A BOAT.

**Master SHA-256** `73891eac17da56f7628a2ee9a9d15722f7a8a72fce2418a22e70ffdd49670764`.

**Event key** `2024-04-11-athletic-club-gabarra-40-year-copa-return`. Event key SHA-256 `ccf0888657971f05fe13b68345c0ed96276e9c1602e1e9785fbe0ceb5b8536b5`.

- Master decoded from start to finish with `ffmpeg -v error -xerror`. H.264 1080×1920, CFR 24 fps, 705 frames and 29.375 s. Stereo AAC at 44.1 kHz. Measured −14.6 LUFS and −1.5 dBTP.
- Canonical authenticated camera range `[0,705)`. The real 11 April 2024 Ertzaintza video remains visible in full 1080×608 proportions in all 705 frames, including its original provenance mark. Compared every encoded picture and its crest region with the source window in `edl.json`. 682 of 686 within-shot adjacent steps (99.41691%) changed beyond the measurement threshold. The 19 underlying camera windows use separate, non-overlapping source intervals. No picture-only or illustration-only frames.
- Original boat and supporter art at `[607,633)`, 26 frames (3.68794%). Separate 2023 Nico picture inset at `[0,30)`, 30 frames (4.25532%). Together the extras are 56 of 705 (7.94326%) with the full moving-source plate still visible underneath. 649 frames (92.05674%) have neither type of inset. The 26 transparent cels, four individually separated props and both detached supporter poses are included.
- The opener identifies Bilbao 11 April 2024 and the separate real Nico Williams portrait April 2023. The final’s 6 April date appears in the upload description, and the script explicitly moves between match narration and the five-days-later celebration. Verified 40-year gap, six Copa final defeats, Nico’s equaliser assist, Agirrezabala’s shoot-out save, Berenguer’s decisive kick and 4–2 on penalties. The archival portrait is a screen inset and does not imply the old photograph is from the final.
- The exact Irekia item carries CC BY 3.0 ES. Added credit to Ertzaintza and Irekia in the detailed description. The 2023 independently copyrighted Nico photograph is an unchanged, separately bordered panel, retained under Maider Goikoetxea’s source CC BY-SA 2.0. The licensed image is separately supplied under the same licence. The full audio of the regional original was replaced.
- `023-en-GB.srt` contains 28 uppercase cues of one to three words. Minimum duration 200 ms. Last cue ends 27.638 s. Standalone covers 1080×1920 and 2160×3840 visibly date the authentic photographs and retain the Ertzaintza crest on the real 2024 boat frame. Recommended hook thumbnail `0.375 s`. Caption-free original balcony frame `28.875 s`.
- No same-event hits across 104 current release slots, 100 legacy stories, 50 public channel metadata rows and two publication ledgers with 10 entries each at check. The Yamal and other national-team episodes involve distinct events and cameras.
- [Per-frame checks](qa/verification.json), [normalised coverage](motion-coverage.json), [source timing](edl.json), [hook thumbnail](qa/thumbnail-hook.jpg), [caption-free thumbnail](qa/thumbnail.jpg), [source ledger](SOURCES.md), [title and description](metadata.txt).
