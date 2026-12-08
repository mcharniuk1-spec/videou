# Final QA

**150 local master verified.** NEWCASTLE WAITED 70 YEARS FOR THIS BUS. Event key 2025-03-29-newcastle-carabao-cup-parade. The 2025 match and the parade dates, score, trophy wording and Isak and Burn goals were read back against the EFL and club records. See [source and reuse evidence](SOURCES.md).

- The encoded master contains 695 frames at a fixed 24 fps and lasts 28.958 seconds. It is H.264, 1080 × 1920, Rec.709, stereo 44.1 kHz AAC. The full audio and picture decoded successfully. Measured audio is −14.51 LUFS integrated, −2.81 dBTP.
- FotoFree’s moving, exact-event image leads 685 frames, 98.56% of the entire Short. The rest are the 10 opening cover frames. Twelve nonrepeated time windows preserve complete street footage and signs. Two factual stills appear as small insets over the existing video.
- The calendar animation occupies frames 30–52 inclusive, 23 frames, 3.31%. It sits below the original frame and leaves the motion visible. Its assets, exact frame ranges, cut order and caption pulses are recorded in [the EDL](150-edl.json).
- Opening cover selection is 0.35 seconds. The portrait posters are 1080 × 1920 and 2160 × 3840. They show Alexander Isak from the actual parade and Dan Burn from the labelled 2026 archive alongside the authentic same-day Cup photo.
- Checked readable phone-sized frames across all scenes. The [contact sheet](qa/final-story-contact.jpg) includes the date, big hook, complete original camera, applause/fans, calendar, the Burn inset, Isak’s name, and actual trophy inset. Thirty-three uppercase one-to-three-word caption cues match the picture overlays. The sidecar follows the spoken order.
- [YouTube metadata](metadata.txt) includes the uppercase title, EFL information, creator and licence credits, hashtags and AboutFootball.uk. The MP4 also embeds the CC BY-SA 4.0 statement. Studio publication is owned by the programme controller.
- Verified against [export SHA256 sums](export/SHA256SUMS.txt) and [machine checks](qa/verification.json). The studio scheduler may select only the exact frozen export.

Rebuild using the existing Kokoro voice environment for voice.py, followed by system Python and FFmpeg for render.py, sound.py and verify.py. The replay writes only inside this episode folder.
