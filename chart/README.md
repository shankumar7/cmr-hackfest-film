# The chart

A film of 40 seconds that tells CMR Hackfest as an old map: the compass finds Kandlakoya, the college is engraved, prints and a clipping recall Hackfest 2.0 and 3.0, the banner of 4.0 goes up, and its title writes itself. It is drawn with OpenCV: every scene is a sheet of paper, ink appears on it, and a camera with a real lens looks at it.

    python3 fonts.py NODE_MODULES/@fontsource    # letter styles
    python3 prep.py PHOTOS                       # photos and logos become prints
    Q=.25 bash draw.sh draft 4                   # a quarter of the size; Q=1 is 3840 x 2166
    python3 music.py music.wav long.wav          # the music, lengthened at the bars where it repeats itself
    SOUND=long.m4a bash join.sh draft out.mp4 17

Not in this repository, because they are not ours to publish: the photos (`stage.jpg`, `hall.jpg`, `college.jpg`, `banner/`, and `report/`: the pictures of the Hackfest 2.0 report, taken out with `pdfimages -all`), the music, and the finished film.

## Sources

| What | From | Terms |
|---|---|---|
| `maps/hyd.jpg`, `maps/oro.jpg`, `maps/madras.jpg` | Plates 40, 4 and 42 of the *Imperial Gazetteer of India, Atlas* (Oxford, Clarendon Press, 1909), scanned by the [Digital South Asia Library, University of Chicago](https://dsal.uchicago.edu/reference/gaz_atlas_1909/) | The library states that the book is no longer under Crown copyright; it asks to be written to before the scans are used commercially |
| Letter styles | Libre Caslon Text, Old Standard TT, Marcellus, Alegreya Sans SC, from the `@fontsource` packages | SIL Open Font Licence |
| Logos | `../emblems/art` | see `../emblems/README.md` |
| Facts and pictures of Hackfest 2.0 | [The college's own report](https://cmrcet.ac.in/wp-content/uploads/2025/07/Hackfest-2.0-Report.pdf) | The college's; the pictures are not in this repository |
| Facts about Hackfest 3.0 | [Unstop](https://unstop.com/hackathons/cmr-hackfest-30-cmr-college-of-engineering-and-technology-cmrcet-hyderabad-1578601) and [the organisers' pages](https://cmrhackfest.netlify.app/) | The clipping was written for this film; it is not from a newspaper |
