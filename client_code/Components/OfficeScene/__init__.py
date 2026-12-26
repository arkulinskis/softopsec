from anvil import *
from anvil.js import window

from ._anvil_designer import OfficeSceneTemplate
from ... import px


class OfficeScene(OfficeSceneTemplate):
    """The office in 3D: orange rooms are reached, blue doors are shut, and a figure walks the easiest way that is left. The drawing is
    three.js (SO.office); the same rooms as a plain list stay underneath for browsers without WebGL and for screen readers."""

    def __init__(self, **properties):
        self._state = None
        self._scene = None
        self._shown = False
        super().__init__(**properties)

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value):
        self._state = value
        if not value:
            return
        ul = self.dom_nodes["still"]
        ul.textContent = ""
        for r in value["rooms"]:
            li = window.document.createElement("li")
            li.className = "hot" if r["open"] else ""
            px.set_text(li, "%s: %s" % (r["name"], "an intruder gets there" if r["open"] else "closed"))
            ul.appendChild(li)
        if self._scene is not None:
            self._scene.set(px.js(value))
        elif self._shown:
            self._mount()

    def _mount(self):
        if self._state and self._scene is None and window.get("SO") and window.SO.get("office"):
            self._scene = window.SO.office(self.dom_nodes["box"], px.js(self._state), self._pick)

    def _pick(self, room):
        self.raise_event("room_picked", room=str(room))

    @handle("", "show")
    def form_show(self, **event_args):
        self._shown = True
        self._mount()

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._shown = False
        if self._scene is not None:
            self._scene.destroy()
            self._scene = None
