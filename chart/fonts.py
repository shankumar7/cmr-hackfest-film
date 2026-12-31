"Brings the letter styles (all under the Open Font Licence, from @fontsource) into fonts/."
import sys
from fontTools.ttLib import TTFont
for n, p in dict(head='libre-caslon-text:700-normal', body='old-standard-tt:400-normal', bodyb='old-standard-tt:700-normal', ital='old-standard-tt:400-italic', fell='im-fell-english:400-normal', cinzel='cinzel:700-normal', flare='alegreya-sans-sc:900-italic', marc='marcellus:400-normal', fed='federo:400-normal', phil='philosopher:700-italic', bell='bellota:700-italic', cin9='cinzel:900-normal').items():
    f, s = p.split(':'); t = TTFont(f'{sys.argv[1]}/{f}/files/{f}-latin-{s}.woff2'); t.flavor = None; t.save(f'fonts/{n}.ttf')
