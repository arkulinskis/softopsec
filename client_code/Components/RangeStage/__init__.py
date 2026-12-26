import json

from anvil import *
from anvil.js import window

from ._anvil_designer import RangeStageTemplate
from ... import px, state


class RangeStage(RangeStageTemplate):
    """One practice exercise. The drawing is plain JavaScript (SO.mount: many small controls that change with every step); every
    decision goes to the server (range_act) and only the server's next view comes back."""

    def __init__(self, **properties):
        self._view: dict = {}
        self._stage = None
        self._shown = False
        super().__init__(**properties)

    @property
    def view(self):
        return self._view

    @view.setter
    def view(self, value):
        self._view = value or {}
        if self._shown:
            self._mount()

    def _mount(self):
        self._unmount()
        if self._view:
            self._stage = window.SO.mount(self.dom_nodes["box"], px.js(self._view), self._act)

    def _unmount(self):
        if self._stage is not None:
            self._stage.destroy()
            self._stage = None

    @handle("", "show")
    def form_show(self, **event_args):
        self._shown = True
        self._mount()

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._shown = False
        self._unmount()

    def _act(self, action, data):
        """Called by the JavaScript side for every step: the next view as JSON, or "" when the server said no (toast shown)."""
        r = state.call("range_act", self._view["kind"], self._view["ref"], str(action), json.loads(str(data)), px.today())
        if not r:
            return ""
        self._view = r["view"]
        if r.get("finished"):
            state.toast("Done. +%d XP" % r["xp"] if r.get("xp") else "Done.", "ok")
        self.raise_event("changed", view=self._view, finished=bool(r.get("finished")))
        return json.dumps(self._view)
