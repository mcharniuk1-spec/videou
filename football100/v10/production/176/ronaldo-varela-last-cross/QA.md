# Release QA for 176

Title `RONALDO HAD ONE LAST CROSS. VARELA SCORED AT 90+5′.`  
Event `2014-06-22-ronaldo-varela-world-cup-last-cross`  
Master `176-ronaldo-varela-last-cross.mp4`  
SHA-256 `1b84ff0771de38ca4de9a3a0561634d8fb9628e02cf57878e8ac285dde609b6b`

## Picture and sound

- FFprobe readback is 32.000 s, H.264 yuv420p at 1080 × 1920 and constant 24 fps, AAC stereo 44.1 kHz. Fast-start and full video/audio decode passed.
- Compared the native in-picture window for each of the 768 output frames against the three original source files. The match was within the recorded tolerance for every frame. All 19 original camera ranges are within the source bounds and distinct within each source file. Native 854 × 470 geometry and source-camera marks remain intact. Contact sheet and per-shot pixel comparisons are in `qa/`.
- Conservative release count excludes 14 portrait-overlay frames, 31 generated-overlay frames and two near-identical native frames. It counts 721/768 unadorned moving frames, 93.88% or 30.042 s. Generated illustration occupies 31/768 frames, 4.04% or 1.292 s. The LUSA moving camera remains visible underneath all those overlays. No frame has still-only footage.
- Encoded captions were inspected on the contact sheet across all cuts. The insert clearly uses drawn figures to show the cross. The preceding return to practice is marked as training, and matchday supporters appear with the before-kick-off label when the narrator describes the equaliser.
- Both players' real Fanny Schertzer portraits are labelled June 2013. The branded 1080 × 1920 and 2160 × 3840 standalone covers were checked. Embedded cover elements occupy frames 0 through 13 over genuine training video. Choose frame 10 (0.417 s) if the app exposes a thumbnail frame selector.
- EBU R128 measurement is −14.0 LUFS integrated and −1.5 dBTP. The UK English speech matches all 35 uppercase SRT entries. Local rhythm, boot impact, camera click and the stoppage-time chime sit below narration. Captions are chronologically ordered and remain within master duration.
- In the archive shots, neither player can be confidently identified from all camera distances. Their portraits provide the explicit visual identification. Read `SOURCE-REVIEW.md` before using the package. Match highlights were used only to corroborate facts. The gallery and meeting-room visuals from episode 091 are absent.

`motion-coverage.json` binds the counted frame ranges to the master digest. `qa/verification.json` records native match measurements. The app preview, captions, printed cover and all 31 RGBA comic frames are present. No upload was performed in this work lane.
