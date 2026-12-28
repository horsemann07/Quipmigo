"""Dashboard-only simulation controls; no operating-system action buttons."""
from PySide6.QtCore import QTime
from PySide6.QtWidgets import QHBoxLayout, QGridLayout, QLabel, QTimeEdit, QComboBox
from ..host import card, button, plain


def build_simulation_page(dashboard, host):
    layout = dashboard.page('macOS Simulator',
                            'Test macOS reminder behaviour on this computer with disposable data.')
    banner = plain('SIMULATION ONLY — No real lock, shutdown, login, or system integration. Your usual tasks and settings are not loaded.', 'accent')
    banner.setWordWrap(True)
    layout.addWidget(banner)
    frame, content = card('Simulated clock', 'Today’s local date; the clock runs normally and can be moved to any time today.')
    row = QHBoxLayout()
    clock = QTimeEdit(QTime(8, 0))
    clock.setDisplayFormat('HH:mm')
    row.addWidget(clock)
    def set_clock(hour, minute):
        clock.setTime(QTime(hour, minute))
        host.simulation.clock.set_time(hour, minute)
        host.schedule_tick()
    row.addWidget(button('Apply time', lambda: set_clock(clock.time().hour(), clock.time().minute()), True))
    row.addWidget(button('10 AM', lambda: set_clock(10, 0)))
    row.addWidget(button('7 PM', lambda: set_clock(19, 0)))
    content.addLayout(row)
    row = QHBoxLayout()
    row.addWidget(button('Advance 5 min', lambda: host.simulate_advance(5)))
    row.addWidget(button('Advance 30 min', lambda: host.simulate_advance(30)))
    row.addWidget(button('Evaluate now', host.schedule_tick))
    content.addLayout(row)
    content.addWidget(plain('Fast-forward stops at an open reminder. Normal idle, lock, snooze and reminder rules still apply.', 'smallMuted'))
    layout.addWidget(frame)

    frame, content = card('Synthetic session events', 'Configure daily trigger conditions in Settings first. Events do not affect your actual computer.')
    grid = QGridLayout()
    for index, (label, event) in enumerate((
        ('App start / login', 'startup'), ('Session inactive / lock', 'lock'),
        ('Session active / unlock', 'unlock'), ('Sleep', 'suspend'),
        ('Wake', 'resume'), ('Power off', 'shutdown'),
        ('Display sleep', 'display_sleep'), ('Display wake', 'display_wake'),
    )):
        grid.addWidget(button(label, lambda checked=False, e=event: host.simulate_event(e)), index//2, index%2)
    content.addLayout(grid)
    row = QHBoxLayout()
    row.addWidget(QLabel('Activity'))
    idle = QComboBox()
    for label, seconds in [('Active', 0), ('Away (10 min idle)', 600), ('Activity unavailable', None)]:
        idle.addItem(label, seconds)
    def update_idle():
        host.simulation.idle = idle.currentData()
        host.schedule_tick()
    idle.currentIndexChanged.connect(update_idle)
    row.addWidget(idle, 1)
    content.addLayout(row)
    layout.addWidget(frame)

    frame, content = card('Live reminder status')
    status = plain('', 'accent')
    status.setWordWrap(True)
    content.addWidget(status)
    labels = {}
    for event, name in [('water', 'Water'), ('movement', 'Walk / stretch'), ('morning', 'Morning'), ('evening', 'Evening')]:
        labels[event] = plain('', 'muted')
        labels[event].setWordWrap(True)
        content.addWidget(labels[event])
    layout.addWidget(frame)
    layout.addStretch()

    def refresh(rows, local):
        session = 'Inactive / sleeping' if host.scheduler.locked else 'Active session'
        status.setText(f'{local:%H:%M:%S}  ·  {session}')
        for event, name in [('water', 'Water'), ('movement', 'Walk / stretch'), ('morning', 'Morning'), ('evening', 'Evening')]:
            row = rows[event]
            labels[event].setText(f"{name}: {row['next']}  ·  {row['status']}")
    return refresh
