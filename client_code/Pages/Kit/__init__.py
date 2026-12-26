import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import KitTemplate
from ... import lifetime, px, state


class Kit(KitTemplate):
    """#kit: the staff training kit. The plan of the hour (kit_outline) is for everyone; kit_build makes the documents with the
    firm's name and contact in them (lifetime access). SO.docs draws them as text, ready to print."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.docs_box.visible = False
        self._text = ""
        d = anvil.server.call("kit_outline")
        self.agenda_panel.items = d["agenda"]
        n = px.nodes(self)
        for i, (label, url) in enumerate(d["sources"]):
            a = n["s%d" % i]
            a.setAttribute("href", url)
            px.set_text(a, label)
        self.open = d["open"]
        self.paid_line.visible = not d["open"]

    @handle("build_button", "click")
    def build_button_click(self, **event_args):
        if not self.open and not lifetime.gate("Staff training kit", was_free=True):
            return
        r = state.call("kit_build", self.org_box.text or "", self.contact_box.text or "", str(self.date_box.text or ""))
        if not r:
            return
        self._text = "\n\n".join(x["text"] for x in r["docs"])
        self.docs_box.visible = True
        window.SO.docs(self.dom_nodes["docs"], px.js(r["docs"]), px.js(r["cards"]))
        self.docs_box.scroll_into_view()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("download_button", "click")
    def download_button_click(self, **event_args):
        window.SO.save("training-hour.md", self._text)
