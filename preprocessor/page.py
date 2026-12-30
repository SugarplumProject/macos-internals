"""What both parts of the guide's preprocessor need."""
import html


class PageError(Exception):
    """A page with something that cannot be shown."""


def escape(text):
    return html.escape(str(text), quote=True)


def tag(name, inner, css="", **attributes):
    attributes = {"class": css} | attributes if css else attributes
    return f"<{name}" + "".join(f' {key.replace("_", "-")}="{escape(value)}"' for key, value in attributes.items()) + f">{inner}</{name}>"
