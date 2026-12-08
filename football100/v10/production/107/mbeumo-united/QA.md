# Slot 107 delivery QA

**Title** CHAMPIONS LEAGUE CLUBS WANTED MBEUMO. HE PICKED 15TH.

**Event key** `2025-07-21-bryan-mbeumo-brentford-manchester-united-transfer`

**Master** `export/107-mbeumo-united.mp4`, SHA-256 `92c917a37df74b4aa96e3a00aee08562857f665ff5978bf84a84fcafc5355056`. Embedded cover switch target 00:00.35. Separate 1080×1920 and 2160×3840 photo-led covers, English CAPS SRT with 35 synchronized one- to three-word cues, metadata, film source and license dossier, frame accounting and matching digests are present.

- Master decoded from start to finish under `ffmpeg -xerror`. All 680 frame timestamps strictly match the exact 24 fps grid. H.264 1080×1920, 28.333333 s, BT.709, AAC 44.1 kHz stereo. Measured −14.64 LUFS integrated, −1.76 dBTP.
- 24 distinct native camera windows. 670 real moving frames inclusive of the small art overlay. The canonical `export/motion-coverage.json` excludes the opening 10 photo frames and all 20 illustrated frames even though the underlying interview continues. Strict result 650/680 (95.5882%) authentic motion and 20/680 (2.9412%) illustrated. No still insert after the cover. `../../check_motion_coverage.py` validated exact expected keys and SHA. Every studio shot carries an untouched 16:9 panel with the full author mark.
- Per-window native panel decode matches its original source. All 24 inspected windows pass motion through their spans compared with the authorized original timed clips. After visual review the synced quote was centered from the original split and single setups. The last close was updated to an actual hand gesture and checked again. Date cues identify the original March 2026 interview and independent Old Trafford 2023 shots while on screen, separate from the narrated match or transfer dates.
- Original 3.14s French audio is preserved and captioned in English. Its direct source excerpt matched the processed final mixes within 6ms at three spoken intervals, and each processed voice stem window matched with more than 0.999 normalized correlation at zero shift. Score and original synthesized football foley duck during the source words.
- The final all-shot contact, source contacts, native-frame readback, source offset proof and measurable delivery checks remain in `qa/`. The narrow 10-frame cover showcases two genuine images of Mbeumo and independent aerial footage of the stadium. Both standalone sizes and release digests passed structural readback.
- Dates, primary facts, editable camera permissions and exact CC credits are in `SOURCE-REVIEW.md`. The intended November 2026 United–Brentford match remains demand-only because no affirmative reusable exact event camera was established. That sourcing check is in `scout/SOURCE-SCOUT.md`.

Built in the episode directory with `voice.py`, `render.py` and `sound.py`. Recheck with `verify.py`, `check_native_motion.py`, `verify_delivery.py` and the adjacent production `check_motion_coverage.py`. This packet is local and ready for the channel owner’s release queue.
