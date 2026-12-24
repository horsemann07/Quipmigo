"""Compact checklists for dialogue language and humour."""
from PySide6.QtCore import Signal, QSignalBlocker
from PySide6.QtWidgets import QWidget,QCheckBox,QPushButton,QHBoxLayout,QVBoxLayout
from .filter_choices import selected_choices,filter_value,toggle_choice

class DialogueChecklist(QWidget):
    selectionChanged = Signal(str)

    def __init__(self, value, *, humour=False, parent=None):
        super().__init__(parent)
        self.humour=humour
        self.choices={'friendly':'Jokes / playful','savage':'Roast / savage'} if humour else {'en':'English','hi-Latn':'Hinglish'}
        self._selected=selected_choices(value,humour=humour)
        self._smart=value!='all' if humour else False
        self._value=value
        outer=QVBoxLayout(self);outer.setContentsMargins(0,0,0,0);outer.setSpacing(5)
        row=QHBoxLayout();row.setContentsMargins(0,0,0,0);row.setSpacing(10)
        self.all_button=QPushButton('Select all');self.all_button.setToolTip('Enable all available options')
        self.all_button.clicked.connect(self.select_all);row.addWidget(self.all_button)
        self.checks={}
        for key,label in self.choices.items():
            w=QCheckBox(label);self.checks[key]=w;row.addWidget(w)
            w.toggled.connect(lambda checked,k=key:self.toggle(k,checked))
        row.addStretch();outer.addLayout(row)
        if humour:
            self.smart=QCheckBox('Smart Mix (vary styles and avoid recent repeats)')
            self.smart.setToolTip('Available when both humour types are selected. Turn off for regular Mixed Comedy.')
            self.smart.toggled.connect(self.change_smart);outer.addWidget(self.smart)
        self.render()

    def currentData(self):
        return self._value

    def select_all(self,*_):
        self._selected=tuple(self.choices)
        self.commit()

    def toggle(self,key,checked):
        self._selected=toggle_choice(self._selected,key,checked,humour=self.humour)
        self.commit()

    def change_smart(self,checked):
        self._smart=checked
        self.commit()

    def render(self):
        for key,w in self.checks.items():
            blocker=QSignalBlocker(w)
            w.setChecked(key in self._selected)
            w.setEnabled(len(self._selected)>1 or key not in self._selected)
            w.setToolTip('At least one option must stay selected.' if not w.isEnabled() else '')
            del blocker
        both=len(self._selected)==len(self.choices)
        self.all_button.setEnabled(not both)
        if self.humour:
            blocker=QSignalBlocker(self.smart)
            self.smart.setChecked(self._smart and both)
            self.smart.setEnabled(both)
            del blocker

    def commit(self):
        value=filter_value(self._selected,humour=self.humour,smart=self._smart)
        self.render()
        if value!=self._value:
            self._value=value
            self.selectionChanged.emit(value)
