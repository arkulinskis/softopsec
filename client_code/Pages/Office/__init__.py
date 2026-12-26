from anvil import *

from ._anvil_designer import OfficeTemplate
from ... import px, state


class Office(OfficeTemplate):
    """#office: small office hardening. The list of measures (RangeStage, kind office) and the 3D office (OfficeScene) show the same
    computed result; the server works it out (range_office.result) after every tick."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = state.call("range_open", "office", "office")
        if not r:
            return
        v = r["view"]
        px.set_text(self.dom_nodes["firm"], "%s: %s" % (v["firm"]["name"], v["firm"]["what"]))
        px.set_text(self.dom_nodes["by"], v["firm"]["by"])
        self.scene.state = v
        self.stage.view = v
        self.join_line.visible = not v["signed_in"]

    @handle("stage", "changed")
    def stage_changed(self, view, finished, **event_args):
        self.scene.state = view
        px.set_text(self.dom_nodes["picked"], "Tap a room to read about it")

    @handle("scene", "room_picked")
    def scene_room_picked(self, room, **event_args):
        r = [x for x in self.stage.view["rooms"] if x["id"] == room][0]
        px.set_text(self.dom_nodes["picked"], "%s: %s. An intruder gets there in %d of 100 tries." % (r["name"], r["text"].lower(), r["pct"]))
