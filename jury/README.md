# The jury: an introduction of 63 seconds

Double exposures on old paper, one person for each track, cut on the beat (60 a minute).

| File | What it does |
|---|---|
| `cut.py` | Cuts the portraits out of the jury cards; the faces are not changed |
| `cut2.py` | Cuts people out of ordinary photos (IS-Net general-use, from the rembg project) |
| `better.py`, `clips.py` | Sharpen photos and the college's clips with Real-ESRGAN (general x4 v3, BSD-3-Clause), held to the original picture; no face generator |
| `ending.py` | Lets the song go out in a reverb under the logos |
| `music.py` | Shortens the song at a place where two bars are alike |
| `draw.py` | Draws the circuit board and the hall of servers |
| `fonts.py` | Gets the letters ready |
| `kit.py`, `film.py` | The tools and the scenes: `W=1920 python3 film.py OUT 0:1890` |
| `check.py` | Looks for cuts off the beat, jumps and dark frames |

The cards, the portraits, `people.json` (names and roles), the college's footage and the song are **not** in this repository.

## Where the pictures come from

| Picture | By | Licence |
|---|---|---|
| [Hyderabad ORR Wide angle (02)](https://commons.wikimedia.org/wiki/File:Hyderabad_ORR_Wide_angle_(02).jpg) | iMahesh | CC BY-SA 4.0 |
| [Hyderabad skyline (Charminar)](https://commons.wikimedia.org/wiki/File:Hyderabad_skyline.jpg) | Nagalakshmikavuri | CC BY-SA 4.0 |
| [FREE Time Lapse: Clouds and Blue Sky](https://archive.org/details/youtube-I39RKjerJss) | NatureClip: Free Stock Footage | CC BY 3.0 |
| [East Marathon Floor, Mars](https://archive.org/details/sol-3958-b-p-2379-1-l-257atc-true-color) | Mars Exploration Rover Opportunity, NASA | marked as public domain |

All four are changed in colour and cropped. Fire, sparks, drones, paper, circuit board and servers are drawn by the scripts. Letters: Bebas Neue, Barlow and Old Standard TT, SIL Open Font License 1.1.
