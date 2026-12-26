from anvil import *

from ._anvil_designer import ShiftRowTemplate
from ... import px


class ShiftRow(ShiftRowTemplate):
    """One alert desk shift on #practice. item = a card from practice_hub."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, n = self.item, self.dom_nodes
        n["a"].setAttribute("href", x["href"])
        px.set_text(n["mins"], "%d min" % x["sim"])
        px.set_text(n["title"], x["title"])
        px.set_text(n["tag"], "Best %d" % x["best"] if x["best"] is not None else "Lifetime" if x["locked"] else "%d alerts" % x["alerts"])
