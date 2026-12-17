"""Pure hover timing and placement; no global hooks or persisted cursor data."""
from dataclasses import dataclass

@dataclass
class HoverGate:
    delay: float = 0.55
    entered: float | None = None
    suppressed: bool = False

    def reset(self, *, suppress=False):
        self.entered = None
        self.suppressed = suppress

    def update(self, over: bool, blocked: bool, now: float) -> bool:
        if not over:
            self.reset()
            return False
        if blocked:
            self.reset(suppress=True)
            return False
        if self.suppressed:
            return False
        if self.entered is None:
            self.entered = now
        return now - self.entered >= self.delay


def popup_location(anchor, size, work, gap=8):
    """All coordinates in Qt logical pixels, supports negative monitor origins."""
    ax, ay, aw, ah = anchor
    w, h = size
    x, y, ww, wh = work
    left = ax + (aw-w)//2
    top = ay-h-gap
    if top < y:
        top = ay+ah+gap
    return (max(x,min(left,x+max(0,ww-w))),
            max(y,min(top,y+max(0,wh-h))))
