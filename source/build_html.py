import base64,json
from pathlib import Path
p=Path('output/cisa-mastery')
data=(p/'data.json').read_text().replace('</','<\\/')
s=Path('mastery_app.html').read_text().replace('__FONT__',base64.b64encode(Path('tmp/pdfs/landscape/Inter-400.ttf').read_bytes()).decode()).replace('__FONT600__',base64.b64encode(Path('tmp/pdfs/landscape/Inter-600.ttf').read_bytes()).decode()).replace('__LOGO__',base64.b64encode(Path('renshi-logo.png').read_bytes()).decode()).replace('__DATA__',data)
(p/'Renshi-CISA-Adaptive-Learning.html').write_text(s)
print('HTML',len(s))
