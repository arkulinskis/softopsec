from anvil import *

from ._anvil_designer import MachineRowTemplate
from ... import px


class MachineRow(MachineRowTemplate):
    """One practice machine in the list on #practice. item = a card from practice_hub."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, n = self.item, self.dom_nodes
        n["a"].setAttribute("href", x["href"])
        px.set_text(n["title"], x["title"])
        px.set_text(n["org"], "%s, %s, %d minutes" % (x["org"], x["level"].lower(), x["minutes"]))
        px.set_text(n["line"], x["line"])
        px.set_text(n["tag"], "Best %d" % x["best"] if x["best"] is not None else "Lifetime" if x["locked"] else "")
