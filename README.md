# CMR Hackfest 4.0: the welcome film

A two-minute film that welcomes the participants of CMR Hackfest 4.0 (8 & 9 January 2027) at CMR College of Engineering & Technology, Hyderabad. The campus is a paper model, built and lit in Blender.

| File | What it is |
|---|---|
| `film/paper.py` | Card, trees, lamps and camera: what every set is built with |
| `film/places.py` | The sets: entrance, avenue, palm avenue, college front, Block 4, auditorium and stage, the people, the signs of Hackfest 3.0 and 4.0 |
| `film/tour.py` | The sets of the college tour before the hall: the court, Block II, the cafeteria, the buses, the avenue, the whole college from the air |
| `film/shots.py` | The shots: camera, light and movement, timed to the bars of the music |
| `film/plan.py` | Draws the plans that are printed on the card |
| `film/look.py`, `film/cut.py` | Colour, titles, and the finished film |
| `film/parts.py`, `.github/workflows/draw.yml` | Share the drawing between machines (Actions, Draw, Run workflow) |
| `jury/` | The introduction of the jury, 59 seconds: see `jury/README.md` |
| `status/status.py` | A 22-second title for a phone status, by itself: `cd status && npm i`, then `python3 status.py . SONG OUT.mp4` |

One picture, drawn on your own computer: `pip install bpy==5.3.1`, then `cd film && python shots.py rise 60:61 1280 24 out`.

Everything that is drawn is card, the people too, except two photographs: the principal and the main convener. Those photographs, their names and the music are **not** in this repository; `cut.py --people FOLDER` lays them in.

## Rights

- The names, logos, emblem and banner in `film/art` belong to CMR College of Engineering & Technology / CMR Group of Institutions and are here only for this film.
- Fonts: Poppins, Libre Baskerville and Big Shoulders Stencil, all under the SIL Open Font License 1.1 (texts beside them in `film/art`).
- The title in `status` takes its letters from about 60 free fonts, listed in `status/package.json` and not stored here: SIL Open Font License 1.1, two of them Apache License 2.0.
