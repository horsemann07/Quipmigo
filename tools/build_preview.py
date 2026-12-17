from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'tools/preview.template.html').read_text(encoding='utf-8').replace('__RIG__',(ROOT/'assets/rig.json').read_text(encoding='utf-8')).replace('__DIALOGUES__',(ROOT/'assets/dialogues.json').read_text(encoding='utf-8'))
(ROOT/'playground/Spider-Man-Lab.html').write_text(s,encoding='utf-8')
