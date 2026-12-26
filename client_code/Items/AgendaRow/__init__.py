from anvil import *

from ._anvil_designer import AgendaRowTemplate
from ... import px


class AgendaRow(AgendaRowTemplate):
    """One part of the training hour on #kit. item = {min, title, line}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, n = self.item, self.dom_nodes
        px.set_text(n["mins"], "%d min" % x["min"])
        px.set_text(n["title"], x["title"])
        px.set_text(n["line"], x["line"])
