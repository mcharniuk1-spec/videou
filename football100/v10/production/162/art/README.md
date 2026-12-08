# Amsterdam on-field review art

One ImageGen producer generated these five independent layered source images. The three animation inserts use the same arena lighting, Ajax red strip, cyan keeper palette and dark navy treatment. The poster layers the generated environment behind photographs of the three named players.

| Artwork | Design and use |
| --- | --- |
| [Stadium](stadium.png) | Vertical Amsterdam-inspired stadium with neon magenta and cyan lighting. Used behind authentic footage, still photography and labelled schematics. |
| [Tagliafico sheet](tagliafico.png) | Three separate athletic poses for gathering, heading and landing. The ball uses a distinct stem. |
| [Tadić and Courtois sheet](interference.png) | Two separate poses per subject to show the ref’s interference criterion. The arrangement is a schematic and carries its own visible label. |
| [Football](ball.png) | Isolated football. Animated separately with rotation and a short trajectory trail. |
| [Pitchside monitor](monitor.png) | Isolated cable-free monitor illustration. Button, status and verdict graphics are composited as separate layers. |

Transparent [sprites](sprites/) remain editable. Final 1080 × 1920 PNG sequences in [heading](../frames/heading/), [interference](../frames/interference/) and [review](../frames/review/) run at 24 fps. Switches between pose drawings, position, trails, monitor motion, labels and verdict changes are recorded in the [renderer](../render.py).
