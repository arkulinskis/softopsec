from anvil import *

from ._anvil_designer import StoryRowTemplate
from ... import px


class StoryRow(StoryRowTemplate):
    """One breach story on #stories. item = a story from list_stories, with now = this month's."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, n = self.item, self.dom_nodes
        n["a"].setAttribute("href", x["href"])
        px.set_text(n["title"], x["title"])
        px.set_text(n["org"], "%s, %s" % (x["org"], x["when"]))
        px.set_text(n["line"], x["line"])
        px.set_text(n["tag"], "Read" if x["read"] else x["month_name"])
