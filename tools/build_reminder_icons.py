"""Generate small original antialiased reminder badges. Pillow is developer-only."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / 'assets' / 'ui'
S = 4
N = 80
COLORS = {
    'water': ('#0c4a6e', '#38bdf8'), 'movement': ('#14532d', '#86efac'),
    'morning': ('#7c3f19', '#fde68a'), 'evening': ('#3b286d', '#c4b5fd'),
    'entertainment': ('#831843', '#fda4af'), 'deadline': ('#7f1d1d', '#fecaca'),
}


def build(event, dark, light):
    im = Image.new('RGBA', (N*S, N*S))
    d = ImageDraw.Draw(im)
    def xy(box): return tuple(round(v*S) for v in box)
    def rr(box, radius, fill, outline=None, width=1):
        d.rounded_rectangle(xy(box), radius*S, fill=fill, outline=outline, width=width*S)
    def ellipse(box, fill, outline=None, width=1):
        d.ellipse(xy(box), fill=fill, outline=outline, width=width*S)
    def line(points, fill, width=3):
        d.line([(round(x*S), round(y*S)) for x,y in points], fill=fill, width=width*S, joint='curve')
    def poly(points, fill):
        d.polygon([(round(x*S),round(y*S)) for x,y in points],fill=fill)
    rr((2,2,77,77),19,dark,light,1)
    if event == 'water':
        poly([(21,23),(59,23),(53,64),(27,64)],'#e0f2fe')
        poly([(25,38),(55,38),(51,59),(29,59)],'#38bdf8')
        line([(25,38),(33,35),(42,39),(50,36),(55,38)],'#0284c7',2)
        line([(28,28),(30,51)],'#ffffff',3)
        ellipse((45,42,49,46),'#e0f2fe')
        ellipse((37,46,40,49),'#e0f2fe')
        line([(21,23),(59,23)],'#ffffff',2)
    elif event == 'movement':
        ellipse((42,14,55,27),'#dcfce7')
        line([(43,30),(36,43),(43,49),(57,64)],'#dcfce7',6)
        line([(36,43),(28,55),(18,64)],'#dcfce7',6)
        line([(43,30),(55,39),(63,36)],light,5)
        line([(43,30),(30,34),(23,43)],light,5)
        line([(16,68),(64,68)],light,2)
    elif event == 'morning':
        ellipse((24,23,56,55),'#fbbf24')
        for p in [[(40,13),(40,19)],[(16,38),(22,38)],[(58,38),(65,38)],[(21,20),(26,25)],[(55,20),(60,15)]]:
            line(p,light,3)
        rr((15,49,65,66),5,'#fff7ed')
        line([(21,56),(30,61),(39,53)],'#ea580c',3)
        line([(45,57),(59,57)],'#ea580c',2)
    elif event == 'evening':
        ellipse((20,18,61,60),'#ddd6fe')
        ellipse((35,10,67,47),dark)
        poly([(57,18),(59,24),(65,26),(59,28),(57,34),(55,28),(49,26),(55,24)],'#f5e9ff')
        ellipse((62,45,67,50),light)
        line([(16,66),(64,66)],light,2)
    elif event == 'deadline':
        rr((17,20,63,65),7,'#fff1f2')
        rr((17,20,63,33),6,'#f87171')
        line([(28,14),(28,25)],'#fff1f2',4)
        line([(52,14),(52,25)],'#fff1f2',4)
        line([(40,39),(40,51)],'#b91c1c',5)
        ellipse((37,54,43,60),'#b91c1c')
    else:
        poly([(40,13),(46,33),(66,40),(46,47),(40,67),(33,47),(14,40),(33,33)],'#fce7f3')
        ellipse((60,15,65,20),light)
        ellipse((17,58,21,62),light)
    im.resize((N,N),Image.Resampling.LANCZOS).save(ROOT / f'reminder-{event}.png')


if __name__ == '__main__':
    ROOT.mkdir(parents=True,exist_ok=True)
    for event,(dark,light) in COLORS.items():build(event,dark,light)
