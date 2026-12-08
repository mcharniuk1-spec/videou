# Episode 149 release verification

**Final local master.** Publication remains with the channel operator. `2021-07-11-euro-italy-england-donnarumma-saka` is distinct from the original pending Inter–Stuttgart lead and the existing V9 and V10 sporting events. [Local preview](preview.html) · [Rights and match evidence](SOURCE-REVIEW.md)

| Check | Result |
| --- | --- |
| Master | 35.500 s, 852 frames, 24 fps CFR. H.264, 1,080 × 1,920, yuv420p. Stereo AAC at 44.1 kHz. Fast-start and full picture/audio decode passed. [MP4](149-donnarumma-last-penalty.mp4) |
| Picture proof | All 852 frames matched the intact original Palazzo Chigi motion picture at the central source area. The sequence uses 16 separately verified windows. No still-only frames. [Proof](qa/verification.json) · [Edit list](149-edl.json) |
| Motion split | 784/852 clean moving frames, 92.02%, after conservatively excluding every cover, context or illustrated frame. No near-identical clean frames on the temporal check. Generated accent occupies 35/852 frames, 4.11%, during a single 1.458-second window. [Coverage](motion-coverage.json) |
| Opening and archive | The fixed portrait and cover title occupy frames 0–13. Real footage moves from the opening frame, including Donnarumma on the team stage. The label places the reception in Rome on 12 July 2021, one day after the 11 July Wembley final. Three short source excerpts are distinct from the retained main film windows. The finished contact sheet shows intact picture edges, recognisable athlete, date and distinct labelled comic accent. [Encoded contact](qa/encoded-contact.jpg) · [Thumbnail frame 10](qa/thumbnail-frame.jpg) |
| Score and sequence | 1–1 after extra time. The final three attempts are Sancho saved, Jorginho saved and Saka saved, then Italy 3–2 on penalties. The delay before celebrating is Donnarumma's attributed recollection. [UEFA official report](https://www.uefa.com/newsfiles/EURO/2020/2024491_FR.pdf) · [Sky Sport Italia interview](https://sport.sky.it/calcio/europei/2021/07/13/donnarumma-rigori-italia-europei-video) |
| Captions | All 40 uppercase cues passed exact text comparison, positive length, monotonic timing and non-overlap. Numeric caption accents are 2021, 3–2 and 53 YEARS. [CAPS SRT](149.srt) |
| Audio | Measured −14.0 LUFS, −2.6 dBTP. Source sound is muted. The final mix carries original percussion, boot and impact accents under the UK narrator. [Foley cue sheet](149-sound-cues.tsv) |
| Covers | Genuine March 2021 portrait of Donnarumma and 12 July 2021 Quirinale portrait of Chiellini with the trophy. Both dates are visible. The photos sit on top of the original design with AboutFootball branding and the focal 3–2 and 53-year figures. [1080p cover](poster-1080x1920.jpg) · [4K cover](poster-2160x3840.jpg) |
| Release text | Uppercase title, English UK story and audience prompt, hashtags, AboutFootball.uk, original audiovisual owner terms, photographer credits and match facts. [Metadata](metadata.txt) |
| Master SHA-256 | `635dcc99c5ec96cf8e7c252d98c1bec64b9b446e05a0853a4ed7784d24944ab4`. [Digest collection](SHA256SUMS) |

Rebuild narration with the project's offline Kokoro interpreter and `voice.py`. Use the existing Pillow and FFmpeg environment with `render.py`, then run `verify.py` against the generated master. The rendered cover and short use independent layer files exported from the original atlas. [Art record](art/generation.md)
