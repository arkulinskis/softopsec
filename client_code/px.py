"""SoftOpSec helpers on top of state.py: the JavaScript engines in theme/assets/px-kit.js (schematics, stamp,
certificate, progress ring, confetti, the landing attack map), dates in the browser's language and small text helpers.

    px.today()                the member's local date (YYYY-MM-DD): streaks and due dates follow their day
    px.fig(name)              a schematic as an SVG string: a module id, a program id (theme/assets/sos-figs.js) or a generic one in px-kit.js
    px.fig_caption(name)      that schematic's one-line caption
    px.date(iso, style)       'short' | 'long' | 'month' | 'time'
    px.confetti()             a short burst for a pass (nothing under reduced motion)
    px.verify_url(code)       the public verification address of a credential
    px.js(value)              a Python dict/list as a real JS object (for the engines)
    px.set_text(node, text)   textContent on an anvil:dom-node
    px.nodes(form)            dom_nodes for names worked out in code
    px.title(text)            the browser tab title: "<text> · SoftOpSec"
"""
import json

from anvil.js import window

APP_NAME = "SoftOpSec"
INSTITUTE = "SoftOpSec"

TRACK_FIG = {"fnd": "fnd", "rec": "rec", "web": "web", "wsa": "wsa", "net": "net", "cld": "cld", "hum": "hum",
             "dfn": "dfn", "exp": "exp", "pro": "pro", "fellow": "director"}


def today():
    return str(window.PX.today())


def fig(name):
    return str(window.PX.fig(name or "director"))


def fig_caption(name):
    return str(window.PX.figCaption(name or "director"))


def date(iso, style="short"):
    return str(window.PX.fmtDate(iso or "", style)) if iso else ""


def ago(iso):
    from . import state
    return state.ago(iso)


def confetti():
    window.PX.confetti()


def verify_url(code):
    return str(window.PX.verifyUrl(code))


def weekday(day):
    return str(window.PX.weekday(day))


def js(value):
    return window.JSON.parse(json.dumps(value))


def set_text(node, text):
    node.textContent = "" if text is None else str(text)


def nodes(form):
    """The form's dom nodes, for names worked out in code ("s%d" % i)."""
    return form.dom_nodes


def title(text):
    window.document.title = "%s · %s" % (text, APP_NAME)


def hours(minutes):
    """'~1.5' hours from minutes (one decimal)."""
    return "%g" % (round((minutes or 0) / 6.0) / 10.0)


def tone_badge(tone):
    """(text, badge roles) for a case file's tone."""
    if tone == "exemplary":
        return "Done right", ["badge", "badge-good"]
    if tone == "cautionary":
        return "Cautionary", ["badge", "badge-bad"]
    return "Mixed lessons", ["badge", "badge-warn"]
