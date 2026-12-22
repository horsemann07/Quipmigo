"""Short, local, independently drawn water milestone overlay."""
import math
import random
import time
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QFont, QPen, QPainterPath
from PySide6.QtWidgets import QWidget
from tasks.hydration import liters


class WaterCelebration(QWidget):
    duration = 4.0

    def __init__(self, screen, milestone_ml):
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setGeometry(screen.geometry())
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setWindowTitle("Water log celebration")
        self.milestone = milestone_ml
        self.line = random.choice(("Water log: plot twist unlocked.",
                                   "The dashboard approves. No paperwork required.",
                                   "A little splash of progress. Nicely recorded."))
        self.motion = random.choice(("bounce", "sway", "spin"))
        self.particles = [(random.random(), random.uniform(-1, 0),
                           random.uniform(.35, .85), random.uniform(3, 9),
                           QColor(c)) for c in
                          random.choices(("#22d3ee", "#57e6b5", "#ffd46b", "#f98db4", "#a5b4fc"), k=120)]
        self.started = time.monotonic()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

    def tick(self):
        if time.monotonic()-self.started >= self.duration:self.close()
        else:self.update()

    def closeEvent(self,event):
        self.timer.stop()
        super().closeEvent(event)

    def mousePressEvent(self,event):self.close()

    def keyPressEvent(self,event):
        if event.key()==Qt.Key.Key_Escape:self.close()
        else:super().keyPressEvent(event)

    def paintEvent(self,event):
        w,h=self.width(),self.height()
        t=time.monotonic()-self.started
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(),QColor(9,18,32,178))
        p.setPen(Qt.PenStyle.NoPen)
        for x,y,speed,size,color in self.particles:
            px=(x*w+24*math.sin(t*3+x*18))%max(1,w)
            py=((y+t*speed)%1.3-.15)*h
            p.save();p.translate(px,py);p.rotate(t*110+x*360);p.setBrush(color)
            p.drawRoundedRect(QRectF(-size,-size/2,size*2,size),2,2);p.restore()
        # Compact text panel, original droplet mascot; no external art assets.
        width=min(620,w*.9);height=min(340,h*.8);box=QRectF((w-width)/2,(h-height)/2,width,height)
        p.setBrush(QColor(13,30,48,245));p.setPen(QPen(QColor("#38bdf8"),2));p.drawRoundedRect(box,30,30)
        p.save();p.translate(w/2,box.top()+height*.28+ (10*math.sin(t*8) if self.motion=="bounce" else 0))
        if self.motion=="sway":p.rotate(13*math.sin(t*6))
        elif self.motion=="spin":p.scale(max(.12,abs(math.cos(t*4))),1)
        p.scale(min(1,height/340),min(1,height/340))
        shape=QPainterPath(QPointF(0,-52));shape.cubicTo(22,-21,43,2,43,25);shape.cubicTo(43,78,-43,78,-43,25);shape.cubicTo(-43,2,-22,-21,0,-52)
        p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor("#38bdf8"));p.drawPath(shape)
        p.setBrush(QColor("#06304b"));p.drawEllipse(QPointF(-14,18),4,5);p.drawEllipse(QPointF(14,18),4,5)
        p.setPen(QPen(QColor("#06304b"),3));p.drawArc(QRectF(-12,20,24,20),180*16,180*16);p.restore()
        def line(text,y,fsize,color):
            p.setPen(QColor(color));font=QFont();font.setPixelSize(max(12,int(fsize*min(1,width/620))));p.setFont(font)
            p.drawText(QRectF(box.left()+10,box.top()+height*y,width-20,height*.17),Qt.AlignmentFlag.AlignCenter,text)
        line(f"{liters(self.milestone)} L recorded today",.49,32,"#e2f8ff")
        line(self.line,.68,17,"#b5cce4")
        line("Click anywhere to dismiss",.83,13,"#8fa7be")
        p.end()
