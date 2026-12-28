"""Original, resolution-independent reminder illustrations; no network or image packages."""
from math import cos, sin, pi
import sys
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QLinearGradient, QFont
from PySide6.QtWidgets import QWidget
from tasks.hydration import bottle_level, liters

PALETTES={
    'water':('#082d4b','#0b647e','#38bdf8'),
    'movement':('#123c33','#257453','#86efac'),
    'morning':('#63371b','#aa7027','#fde68a'),
    'evening':('#292454','#5a4087','#d8b4fe'),
    'deadline':('#572238','#8e4050','#fda4af'),
    'entertainment':('#40234a','#864567','#fbcfe8'),
}

class ReminderArtwork(QWidget):
    """A compact 330 × 108 logical-pixel vector scene. Water fill is data-driven."""
    def __init__(self,parent=None):
        super().__init__(parent)
        self.kind='water';self.total=0;self.available=True
        self.setFixedHeight(109);self.setMinimumWidth(100)
        self.setAccessibleName('Water logged today: 0 mL')
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def configure(self,event,total=0):
        self.kind=event if event in PALETTES else 'entertainment';self.available=total is not None;self.total=max(0,total) if self.available else 0
        self.setAccessibleName((f'Water logged: {total} mL' if self.available else 'Water total unavailable') if event=='water' else
                               {'movement':'Walking and overhead stretching illustrations','morning':'Sunrise, calendar and checklist',
                                'evening':'Moon, stars and completed checklist','deadline':'Calendar and clock','entertainment':'Sparkles and speech bubble'}[self.kind])
        self.update()

    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale=min(self.width()/330, self.height()/108)
        p.translate((self.width()-330*scale)/2,(self.height()-108*scale)/2);p.scale(scale,scale)
        base,bright,accent=PALETTES[self.kind]
        def color(v):return QColor(v)
        def line(points,c,w=2):
            p.setPen(QPen(color(c),w,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
            p.setBrush(Qt.BrushStyle.NoBrush)
            for a,b in zip(points,points[1:]):p.drawLine(QPointF(*a),QPointF(*b))
        def rounded(x,y,w,h,r,fill,edge=None,ew=1):
            p.setPen(QPen(color(edge),ew) if edge else Qt.PenStyle.NoPen);p.setBrush(color(fill))
            p.drawRoundedRect(QRectF(x,y,w,h),r,r)
        def ellipse(x,y,w,h,fill,edge=None,ew=1):
            p.setPen(QPen(color(edge),ew) if edge else Qt.PenStyle.NoPen);p.setBrush(color(fill));p.drawEllipse(QRectF(x,y,w,h))
        def path(points,fill,edge=None,ew=1):
            q=QPainterPath();q.moveTo(*points[0])
            for x,y in points[1:]:q.lineTo(x,y)
            q.closeSubpath();p.setPen(QPen(color(edge),ew) if edge else Qt.PenStyle.NoPen);p.setBrush(color(fill));p.drawPath(q)
        def text(x,y,w,h,value,size,c,bold=False):
            p.setPen(color(c));p.setFont(QFont('Segoe UI' if sys.platform=='win32' else QFont().family(),size,QFont.Weight.DemiBold if bold else QFont.Weight.Normal))
            p.drawText(QRectF(x,y,w,h),Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter,value)
        def star(x,y,r,c):
            path([(x,y-r),(x+r*.24,y-r*.24),(x+r,y),(x+r*.24,y+r*.24),(x,y+r),(x-r*.24,y+r*.24),(x-r,y),(x-r*.24,y-r*.24)],c)
        # Rounded gradient canvas, subtle ornamental arcs and soft glow.
        clip=QPainterPath();clip.addRoundedRect(QRectF(0,0,330,108),12,12);p.setClipPath(clip)
        gradient=QLinearGradient(0,0,330,108);gradient.setColorAt(0,color(base));gradient.setColorAt(1,color(bright))
        p.fillRect(QRectF(0,0,330,108),gradient)
        ellipse(250,-55,135,135,'#24ffffff');ellipse(-49,48,135,135,'#10ffffff')
        ellipse(284,77,83,83,'#13ffffff')
        if self.kind=='water':
            # Bottle silhouette with cap, shoulders, translucent interior and level marks.
            ellipse(24,92,95,10,'#37000000')
            bottle=QPainterPath();bottle.moveTo(56,14);bottle.lineTo(80,14);bottle.lineTo(80,25);bottle.cubicTo(80,29,95,33,95,44)
            bottle.lineTo(95,88);bottle.quadTo(95,96,87,96);bottle.lineTo(49,96);bottle.quadTo(41,96,41,88);bottle.lineTo(41,44);bottle.cubicTo(41,33,56,29,56,25);bottle.closeSubpath()
            p.setPen(QPen(color('#9de9ff'),1.6));p.setBrush(color('#35c7f2ff'));p.drawPath(bottle)
            p.save();p.setClipPath(bottle,Qt.ClipOperation.IntersectClip)
            level=bottle_level(self.total)
            if level:
                top=94-level*62
                wave=QPainterPath();wave.moveTo(38,top);wave.cubicTo(55,top-5,72,top+5,100,top);wave.lineTo(100,98);wave.lineTo(38,98);wave.closeSubpath()
                g=QLinearGradient(0,top,0,96);g.setColorAt(0,color('#69e8ff'));g.setColorAt(1,color('#0394e5'));p.setPen(Qt.PenStyle.NoPen);p.setBrush(g);p.drawPath(wave)
                if level>.25:ellipse(57,84,5,5,'#bceeff');ellipse(74,76,4,4,'#93eaff')
            p.restore()
            rounded(53,8,30,10,3,'#e0f7ff','#9ce4ff')
            for x in (59,65,71,77):line([(x,10),(x,16)],'#6bb9ce',1)
            line([(48,45),(48,84)],'#8cf0ff',2)
            for y in (32,47,63,79,94):line([(83,y),(92,y)],'#ddf7ff',1.1)
            star(105,24,6,'#b6f4ff');ellipse(20,45,5,5,'#54c9e9')
            text(119,14,204,35,liters(self.total)+' L' if self.available else '—',23,'#ffffff',True)
            text(120,51,203,20,f'{self.total:,} mL recorded' if self.available else 'Total unavailable',11,'#d5f4ff')
            full,partial=divmod(self.total,1000)
            scale=(f'{full} × 1 L + {partial} mL' if full and partial else f'{full} × 1 L bottles' if full>1 else '1 L per bottle (visual scale)')
            text(120,77,203,16,scale,8,'#b7ddec')
        elif self.kind=='movement':
            # Two human figures with clear walking and overhead stretch silhouettes.
            rounded(17,90,296,4,2,'#64d79c')
            ellipse(43,88,103,10,'#3b000000');ellipse(179,88,105,10,'#3b000000')
            # Walking: articulated silhouette, bends, sneakers and rolled sleeves.
            for x,y in [(30,35),(25,46),(30,56)]:line([(x,y),(x+16,y)],'#6bc99a',2)
            ellipse(91,9,22,23,'#fbd5ab');path([(89,19),(90,11),(98,6),(110,9),(114,18),(108,15),(104,12),(94,17)],'#172f45')
            line([(99,32),(92,51),(97,59)],'#d1fae5',16)
            line([(97,54),(117,70),(129,86)],'#23445c',11);line([(97,55),(78,73),(58,88)],'#3a6680',11)
            line([(124,87),(139,89)],'#e5fff4',7);line([(50,89),(65,89)],'#e5fff4',7)
            line([(98,34),(114,46),(127,36)],'#fbd5ab',7);line([(95,35),(82,46),(68,49)],'#fbd5ab',7)
            rounded(84,33,21,25,7,'#bafbd5')
            line([(89,40),(95,54)],'#80dbab',2)
            # Stretching: both arms above head, stable stance and flexed upper body.
            ellipse(218,19,20,22,'#f8d2a8');path([(216,28),(217,19),(223,14),(235,18),(239,28),(232,22),(224,21)],'#23374b')
            line([(225,43),(211,28),(205,12)],'#f8d2a8',7);line([(230,43),(246,28),(252,12)],'#f8d2a8',7)
            ellipse(201,6,9,10,'#f8d2a8');ellipse(249,6,9,10,'#f8d2a8')
            rounded(215,39,25,28,7,'#e7fda5')
            line([(221,66),(216,79),(207,87)],'#344d6a',10);line([(234,66),(239,79),(249,88)],'#344d6a',10)
            line([(201,89),(214,89)],'#e5fff4',7);line([(243,89),(256,89)],'#e5fff4',7)
            star(277,25,7,'#bbf7d0');star(163,29,4,'#86efac')
        elif self.kind in ('morning','evening'):
            # Sun or moon above a landscape and a paper checklist.
            if self.kind=='morning':
                for i in range(8):
                    a=i*pi/4;line([(92+cos(a)*29,46+sin(a)*29),(92+cos(a)*35,46+sin(a)*35)],'#fde68a',2)
                ellipse(69,22,46,46,'#fbbf24');ellipse(74,25,17,13,'#fde68a')
                path([(0,82),(45,58),(89,81),(127,55),(186,87),(225,108),(0,108)],'#9a482b')
                path([(0,95),(62,76),(111,91),(167,71),(238,108),(0,108)],'#c27d2e')
            else:
                ellipse(62,14,53,53,'#ddd6fe');ellipse(84,7,49,46,base)
                for x,y,r in [(38,25,5),(127,30,5),(135,65,3),(49,58,3),(113,12,4)]:star(x,y,r,'#e9d5ff')
                path([(0,85),(54,65),(103,91),(151,57),(207,108),(0,108)],'#43356c')
                path([(0,96),(68,78),(123,96),(183,81),(244,108),(0,108)],'#6b4c91')
            rounded(207,13,91,85,9,'#42000000');rounded(201,9,91,85,8,'#fff9ee')
            rounded(224,5,45,13,4,'#e4ad68' if self.kind=='morning' else '#a9a1d9')
            for i,y in enumerate((31,52,73)):
                rounded(212,y,13,13,3,'#f4e4ce' if self.kind=='morning' else '#e5ddff')
                if self.kind=='evening' or i==0:line([(215,y+6),(218,y+10),(223,y+3)],'#0e9876',2.4)
                line([(231,y+7),(279-i*8,y+7)],'#a0a2a8',2.5)
            star(185,24,6,accent)
        elif self.kind=='deadline':
            rounded(39,19,125,76,9,'#34000000')
            rounded(30,14,125,76,9,'#fff4f3');rounded(30,14,125,23,8,'#f87171')
            for x in (51,134):rounded(x,7,7,17,3,'#ffe6e6')
            for y in (43,60,77):
                for x in (44,66,88,110,132):rounded(x,y,9,8,2,'#e7c5cd')
            rounded(88,60,12,12,3,'#d6415b')
            ellipse(189,14,76,76,'#31000000');ellipse(183,9,76,76,'#fff5e9','#ffc0c8',3)
            ellipse(192,18,58,58,'#fcedef');line([(221,29),(221,46),(237,56)],'#a72d50',4);ellipse(218,43,6,6,'#a72d50')
            star(281,31,8,'#ffb1c3');star(171,77,5,'#ffb1c3')
        else:
            rounded(52,19,143,69,18,'#fff0fa');path([(80,78),(71,99),(102,83)],'#fff0fa')
            for x in (90,124,158):ellipse(x,47,10,10,'#9e4679')
            star(242,47,27,'#ffd7a2');star(284,18,8,'#fcc7e1');star(221,84,9,'#f6b6ef')
            star(25,24,6,'#fbcfe8')
        p.end()


class WaterGauge(QWidget):
    """Fixed aspect-ratio bottle for the overview; all numbers use native labels."""
    def __init__(self,parent=None):
        super().__init__(parent);self.total=0;self.available=True
        self.setFixedSize(65,96)
    def configure(self,event,total=0):
        self.available=total is not None;self.total=max(0,total or 0)
        self.setAccessibleName(f'Water logged: {self.total} mL' if self.available else 'Water total unavailable')
        self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(self.width()/65,self.height()/96)
        # Tall, distinct silhouette; reserve a fixed box rather than stretching.
        shape=QPainterPath();shape.moveTo(23,13);shape.lineTo(42,13);shape.lineTo(42,24)
        shape.cubicTo(42,29,53,30,53,40);shape.lineTo(53,85);shape.quadTo(53,91,46,91)
        shape.lineTo(19,91);shape.quadTo(12,91,12,85);shape.lineTo(12,40)
        shape.cubicTo(12,30,23,29,23,24);shape.closeSubpath()
        p.setPen(QPen(QColor('#63b8df'),1.8));p.setBrush(QColor('#284ba0ca'));p.drawPath(shape)
        p.save();p.setClipPath(shape)
        level=bottle_level(self.total)
        if level:
            top=89-level*60;g=QLinearGradient(0,top,0,89);g.setColorAt(0,QColor('#79e2fa'));g.setColorAt(1,QColor('#0b94d5'))
            wave=QPainterPath();wave.moveTo(9,top);wave.cubicTo(25,top-3,36,top+3,57,top);wave.lineTo(57,94);wave.lineTo(9,94);wave.closeSubpath()
            p.setBrush(g);p.setPen(Qt.PenStyle.NoPen);p.drawPath(wave)
        p.restore();p.setBrush(QColor('#89d9f7'));p.setPen(QPen(QColor('#63b8df'),1))
        p.drawRoundedRect(QRectF(21,5,23,11),3,3)
        p.setPen(QPen(QColor('#8fd1eb'),1.2))
        for y in (32,46,60,74,88):p.drawLine(QPointF(43,y),QPointF(51,y))
        p.end()
