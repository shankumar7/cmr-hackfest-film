import os; from fontTools.ttLib import TTFont
os.makedirs('fonts',exist_ok=True); B='../loki/fonts/node_modules/@fontsource/'
for o,f in dict(r='barlow/files/barlow-latin-400-normal',m='barlow/files/barlow-latin-500-normal',l='barlow/files/barlow-latin-300-normal',s='old-standard-tt/files/old-standard-tt-latin-400-italic',t='old-standard-tt/files/old-standard-tt-latin-400-normal',h='bebas-neue/files/bebas-neue-latin-400-normal').items():
    x=TTFont(B+f+'.woff2'); x.flavor=None; x.save(f'fonts/{o}.ttf'); print(o)
