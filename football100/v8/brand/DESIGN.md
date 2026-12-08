# About Football end card (v8): source = aboutfootball.uk design system
- Mark: `brand/mark-body.svg` (ball, white ring, navy panels) + `brand/mark-lines.svg` (4 amber motion lines). Identical to the live theme files at /wp-content/themes/matchweek-desk/assets/brand/. The navy tile rect of mark-body is dropped on the end card.
- Tokens: navy #0d1b32, navy-2 #14284a, amber #ffc247 (theme --af-*). Fonts: MWD Inter 800/700 (wordmark, tagline), MWD Barlow Condensed 900 (button), woff2 copied from the theme.
- Wordmark: "about" white + "football" amber + ".uk" white (same as the earlier video end cards `brand/outro_check.png`).
- Tagline NEWS · ANALYSIS · FORECASTS, button MORE AT ABOUTFOOTBALL.UK. No betting wording.
- Source of the PNG: `outro.html` (Chrome headless, 1080x1920, device scale 1). Rebuild: Google Chrome --headless=new --allow-file-access-from-files --window-size=1080,1920 --screenshot=outro_v8.png file://.../outro.html
