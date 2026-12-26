from anvil import *

from ._anvil_designer import DrillLinkTemplate
from ... import px


class DrillLink(DrillLinkTemplate):
    """One log drill in the list on #practice. item = a card from practice_hub."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, n = self.item, self.dom_nodes
        n["a"].setAttribute("href", x["href"])
        px.set_text(n["a"], x["title"] + ("" if x["best"] is None else " (done)"))
