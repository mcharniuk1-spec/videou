# 040 comic-realism cover proof

The cover pairs an original illustrated stadium with a genuine archival portrait in a separate photo panel. Artwork is for presentation and style review. The match described is Barcelona 3–0 Aston Villa, 3 November 2026. Yamal opened the scoring on seven minutes and Raphinha scored twice after the break. [UEFA match report](https://www.uefa.com/newsfiles/UCL/2027/2049607_FR.pdf), [FC Barcelona match account](https://www.fcbarcelona.com/en/news/4603860/fc-barcelona-3-0-aston-villa-three-goals-three-points)

| File | Role |
| --- | --- |
| [040-poster.png](040-poster.png) | Preview composite, 1080 × 1920 |
| [040-poster-4k.jpg](040-poster-4k.jpg) | 2160 × 3840 JPG export with embedded photo credit, 2.03 MB |
| [040-stadium.png](040-stadium.png) | Original OpenAI ImageGen illustration at native 941 × 1672; resampled for the two assembled poster sizes |
| [040-render.py](040-render.py) | Reproducible two-layer cover layout, using local Barlow Condensed Black and Inter plus the About Football corner badge |

## Photo source and treatment

“Lamine Yamal in 2025.jpg” by Biso, photographed 4 September 2025 per the original file's EXIF. The local original is `v9/art/inserts/067/wm/w02.jpg`. The layout frames head and shoulders above stadium advertising. The displayed pixels are the cropped, scaled original photo. The poster says “SPAIN ARCHIVE • 4 SEP 2025” in the photo panel and marks the separate art as “AI STADIUM ILLUSTRATION”. [Wikimedia Commons file](https://commons.wikimedia.org/wiki/File:Lamine_Yamal_in_2025.jpg), [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

## Validation

- Inspected the original photograph before assembly and both the generated stadium and 360 × 640 preview after assembly. The head and shoulders remain intact; the header, score, team names and portrait are distinct at phone size.
- Compared pixels across the entire PNG portrait panel with the specified source crop/resampling. They matched exactly. Reopened and verified both poster files, dimensions and 4K JPG attribution metadata.
- Main text, score and face are inside the vertical Shorts safe area. The photo's attribution is in the frame and embedded in the larger JPG. Illustration players are generic and seen from behind. Match footage and full video QA are outside this design proof.

## Built-in ImageGen prompt

> Use case: illustration-story. Create the original full-bleed illustration layer for a 9:16 About Football UK editorial poster. The real archival player photo, labels and typography will be placed later as separate layers. Draw a plausible European night football stadium as an original graphic-novel sports illustration, with steel-blue grandstands and finely inked spectators along a slanted perspective, a muted emerald regulation pitch, and cream-gold stadium lights catching amber edge highlights. Put one small, unmistakably drawn generic adult player in a burgundy/navy football kit accelerating beside one generic adult defender in pale blue, in the LOWER LEFT quarter only, at mid-distance and viewed from slightly behind. Their feet, knees, torso weight, kit folds, ball scale, pitch markings and shadows follow plausible anatomy and mechanics. Neither resembles a known public figure. The scene uses detailed ink contours, sparse hatching and subtle newsprint halftone, realistic adult proportions and spatial depth, with a contemporary sports editorial feel. Restrict lit action and graphic detail to lower-left and distant edges. Keep the whole upper fifth and central-right two-thirds deep dark navy #0d1b32 with gentle architectural texture, leaving clear poster space. Allow a hint of warm amber #ffc247 and burgundy in the stands. This is a thematic comic illustration that must look clearly drawn. No branded kits, advertisements, lettering, badges, numbers, watermark, score bug, logos, celebrity faces, celebrity photo, exact stadium replica, existing cartoon characters, or close-ups. The photo and type are intentionally excluded from this generation.

