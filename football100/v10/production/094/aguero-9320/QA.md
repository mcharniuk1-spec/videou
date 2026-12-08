# 094 release QA

**Verified local release master** `094-aguero-9320.mp4`.

**Title** AT 90 MINUTES CITY WERE LOSING. AT 93:20 THEY WERE CHAMPIONS.

**Master SHA-256** `09eadd5e6ea027e8fa3d00a4a9addb144eb6c55c437d6f74e5cf8ab823760193`.

**Event key** `2012-05-13-aguero-9320-first-premier-league-city-homecoming`. Event-key SHA-256 `a6757d3c1d90a469e249b963888bb150edce638966d69ca3e1c3a428966ee291`.

- The master decoded from first to last frame with `ffmpeg -v error -xerror`. H.264, 1080×1920, CFR24, 695 frames and 28.958333 s. Stereo AAC at 44.1 kHz. Measured −14.6 LUFS integrated, 1.3 LU range and −1.5 dBTP.
- 21 precise documentary shots, 20 cuts. Each of the 695 frames contains its original camera image in full. There are zero still-only frames. Per-frame comparisons reproduced all 406 observable within-shot camera changes. The other 268 within-shot steps were native-cadence repeats or below the motion-change threshold. Stott’s 10 fps camcorder coverage is the original source cadence. The master uses no optical flow, generated in-between footage or still-only holds.
- 26 verified transparent illustrated cels cover frames `[403,429)` over documentary video (3.74%). A separate authentic portrait inset covers `[76,105)`, 29 frames (4.17%). The 640 frames with camera and ordinary captions only comprise 92.09%. The authentic moving picture remains the main image in both accented sections.
- The first frame opens on the actual team parade bus. On-screen cues distinguish the 14 May homecoming from the 13 May pub reaction. The pub’s source time `0.570–1.986667` was inspected at 16 sampled fps and is clear of television pictures. All other pub material and the rooftop footage were excluded. All source audio was replaced. The goal and match clock are established by the Premier League, Opta, City and UEFA. No goal shot appears.
- British English narration and 28 uppercase cues with one to three words. The shortest cue is 300 ms. The final cue ends at 26.779 s. The sound bed and football Foley were generated locally without source music or commentary.
- The 1080×1920 and 2160×3840 poster shows dated real photographs of Agüero, Mancini and Nasri with the actual trophy. Stuart Grout’s Agüero close-up is under CC BY 2.0. Oldelpaso’s intact rescaled photo panel retains CC BY-SA 3.0. All footage attribution and editing treatment appear in public copy. Thumb-time guidance is separate in the operator notes. The embedded hook with real hero inset is at 3.333333 s and the final clean parade frame at 28.458333 s.
- No same-event hits across 104 current release slots, 100 legacy stories, 50 public channel metadata rows and two publication ledgers with 10 entries each at local check. The original slot compared Liverpool’s 2026 Anfield performance with Arsenal.

[Per-frame verification](qa/verification.json) · [Coverage](motion-coverage.json) · [Shot list](edl.json) · [Metadata](metadata.txt) · [Operator notes](OPERATOR.md) · [Source ledger](SOURCES.md) · [Cover](poster.jpg)
