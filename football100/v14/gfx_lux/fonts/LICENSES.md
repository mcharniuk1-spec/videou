# gfx_dot fonts

| File | Family / weight | Licence | Source | Size (bytes) |
|---|---|---|---|---|
| Poppins-Regular.ttf | Poppins 400 | SIL OFL 1.1 (`OFL-poppins.txt`) | https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Regular.ttf | 160316 |
| Poppins-Medium.ttf | Poppins 500 | SIL OFL 1.1 | https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Medium.ttf | 158576 |
| Poppins-SemiBold.ttf | Poppins 600 | SIL OFL 1.1 | https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-SemiBold.ttf | 157312 |
| Poppins-Bold.ttf | Poppins 700 | SIL OFL 1.1 | https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Bold.ttf | 155996 |
| Poppins-ExtraBold.ttf | Poppins 800 | SIL OFL 1.1 | https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-ExtraBold.ttf | 154836 |
| OFL-poppins.txt | licence text | SIL OFL 1.1 | https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/OFL.txt | 4385 |
| Impact.ttf | Impact 400 (subtitles ONLY) | Proprietary system font (Monotype), copied from `/System/Library/Fonts/Supplemental/Impact.ttf` on this Mac for local rendering; not redistributed | local | 138488 |

Poppins copyright: 2020 The Poppins Project Authors (https://github.com/itfoundry/Poppins). Verified 2026-12-06 with `file` (TrueType Font data) and `fc-scan` (family Poppins, distinct weights 80/100/180/200/205).

`public/fonts` is a symlink to this folder. Faces are declared in `src/fonts.ts` (explicit `@font-face` via the FontFace API + `delayRender` until loaded).
