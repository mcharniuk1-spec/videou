# v8: 079, 091, 096, 097 with Codex SITCOM-YELLOW art, no transition SFX, free Mixkit music

1. Codex: paste `codex/v8/CODEX_V8_PROMPT.md` (or "read it and do it"). It writes `anim8/NNN/sKK/f0001.png...` (1344 frames, 24 fps).
2. Check: `python3 codex/v8/check_v8.py --fix` must print `32/32 sequences pass`.
3. Clips: `python3 v8/frames_to_seq.py` -> `v8/seq/NNN/sKK.mp4` (30 fps, N/24 s).
4. Build: `python3 v8/build_all.py 79 91 96 97` -> `v8/stage/NNN_*.mp4` (voice + music only, no SFX; interludes from v8/seq; cover from v7/cover).
5. Verify: adapt `v7/verify_v7.py` (paths v8), make `v7/sheets.py` contact sheets, eyeball, then copy to `publish/upload_v7/NNN.mp4` (<10 MB via make_upload_copies) and publish with `publish/metadata_v7/`.
Music pool `v8/music/*.mp3` (Mixkit Stock Music Free License, no attribution): 80 -> 079, 136 -> 091, 51 -> 096, 78 -> 097; spares 47 157 851 1077 989 1068.
Audio chain: Kokoro voice + music (loudnorm -19, sidechain duck under voice, rising to full), final loudnorm -14.5 LUFS.

End card: `v8/brand/outro_v8.png` (official site mark + Inter/Barlow + design-system tokens, see `v8/brand/DESIGN.md`), used by assemble_v8 (slow zoom, clips/outro_v8_*.mp4). It replaces the badly traced ball of `v6/outro_v6.png` that is still in the already published v7 videos (010 021 028 059 061 067 069 070 072 074).
