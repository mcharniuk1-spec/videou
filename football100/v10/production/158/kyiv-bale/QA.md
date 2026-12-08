# 158 — Kyiv final release checks

The 32.917-second dark neo-synthwave master passed the local release checks. It is the Gareth Bale Kyiv alternate for the original 158 Warsaw source review. It uses two official Real Madrid cameras filmed at the 2018 final and a licensed photo cover with Bale and Zidane. The narration follows the 61st-minute substitution, the 64th- and 83rd-minute goals, plus Varane's dressing-room reaction. The title and description are frozen in `metadata.txt`.

| Item | Result |
| --- | --- |
| Master | `export/158-bale-kyiv.mp4`, 1080 × 1920 H.264, 24.000 fps CFR, yuv420p, BT.709, embedded fast-start metadata |
| Audio | AAC stereo at 44,100 Hz. Integrated loudness −14.48 LUFS and true peak −3.36 dBTP. Full decode of both tracks succeeded. |
| Real motion | 780 of 790 final frames, 32.500 seconds, 98.7342%. Opening cover is the only still-only range. All 12 moving windows were compared with the camera source by frame index. Maximum source comparison error was 2.1293 on a 0–255 grayscale scale. |
| Original illustration | 21 frames, 0.875 seconds, 2.6582%, at output frames 277–297 inclusive. Detached stopwatch stays below the unoccluded original camera panel. Zero generated-only frames. |
| Pacing | Ten-frame opening cover. Twelve distinct original-camera cuts of about 2.17–3.04 seconds. Picture movement begins at 0.417 seconds. |
| Covers | `export/poster-1080x1920.jpg` and `export/poster-2160x3840.jpg`, both full-dimension decode passed. Embedded cover verified at 0.350 seconds. |
| Captions | `export/158.srt` has 26 ordered, non-overlapping uppercase cues of one to three words. Every approved spoken token was accounted for. The deck has separately timed 34 visual caption pulses. |
| Speech alignment | Local ASR recovered the full speech, with 0.92 exact token ratio. The style captions and approved SRT retain official participant spellings. Display captions show scores as numerals. |
| Integrity | SHA-256 `7e0e464d882a2e791b42acae83fc2c7623c8ada2dfcd22df5987e5f79336e420` |

## Visual review

Checked the standalone layout and the final cut contact sheet. Bale’s celebration photograph and its original credit are clear in the hero cover. The photo inset shows Zidane at the final. The moving opening shows Bale’s surname and number. The second Bale shot shows his face inside the dressing room. Varane’s reaction remains visibly attributed. The source’s own explanatory caption remains legible. The two rough pans with stadium board video were removed. The final pre-kick-off room has a physical green tactics board and a blank black monitor. The remaining shots show first-hand source action in the room, the tunnel or immediate post-whistle pitch without using any field gameplay. The image is presented full width. Actual camera markings remain unobstructed in each used source window.

Release evidence is in `158-edl.json`, `qa/verification.json`, `qa/final-contact.jpg`, `qa/embedded-cover.jpg` and `SOURCES.md`. The root integration agent controls publication. No upload occurred in this lane.
