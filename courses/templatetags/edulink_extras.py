import re
from textwrap import dedent

from django import template
from django.templatetags.static import static
from django.utils import timezone
from django.utils.html import escape, format_html
from django.utils.safestring import mark_safe
from django.utils.timesince import timesince

from courses.covers import cover_for, drawing_for

register = template.Library()

ICONS = {
    "book": '<path d="M12 6.5C10 5 7 4.5 3.5 5v13.5c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5zM12 6.5V20"/>',
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c.6-3.9 3.7-6 7.5-6s6.9 2.1 7.5 6"/>',
    "people": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 19.5c.4-3.4 3-5.5 6.5-5.5s6.1 2.1 6.5 5.5M15.5 4.8a3.5 3.5 0 0 1 0 6.4M18.5 14.5c1.7.9 2.8 2.6 3 5"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "star": '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>',
    "heart": '<path d="M12 20s-8-4.7-8-10.3A4.4 4.4 0 0 1 12 7.2a4.4 4.4 0 0 1 8 2.5C20 15.3 12 20 12 20z"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "chevron": '<path d="M9.5 6l6 6-6 6"/>',
    "back": '<path d="M14.5 6l-6 6 6 6"/>',
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0"/>',
    "close": '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4"/>',
    "play": '<rect x="3.5" y="4.5" width="17" height="15" rx="3"/><path d="M10 9v6l5-3z"/>',
    "logout": '<path d="M14 4h3.5a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H14M10 16l-4-4 4-4M6 12h9"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4"/>',
    "moon": '<path d="M20 14.2A8.5 8.5 0 0 1 9.8 4 8.5 8.5 0 1 0 20 14.2z"/>',
    "info": '<path d="M12 11v6M12 7v.01"/>',
    "alert": '<path d="M12 6.5v7M12 17v.01"/>',
    "question": '<circle cx="12" cy="12" r="8.5"/><path d="M9.7 9.6a2.4 2.4 0 1 1 3.4 2.2c-.7.4-1.1.8-1.1 1.6M12 16.2v.01"/>',
    "chart": '<path d="M5 19.5v-7M12 19.5v-15M19 19.5V9"/>',
}


@register.simple_tag
def icon(name, size=20):
    paths = ICONS.get(name, "")
    return format_html(
        '<svg class="icon" width="{}" height="{}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>',
        size, size, mark_safe(paths),
    )


@register.filter
def rating_stars(value):
    if value is None or value == "":
        return "No ratings yet"
    full = int(value + 0.5)
    return "\u2605" * full + "\u2606" * (5 - full)


@register.filter
def money(value):
    if value is None:
        return ""
    value = float(value)
    if value == 0:
        return "Free"
    if value == int(value):
        return "$" + str(int(value))
    return "$" + format(value, ".2f")


@register.simple_tag
def cover(course):
    return format_html(
        '<span class="cover" data-morph="cover-{}"><img src="{}" alt="" width="1280" height="800" decoding="sync"></span>',
        course.pk, cover_for(course),
    )


@register.simple_tag
def drawing(course):
    return drawing_for(course)


@register.simple_tag
def avatar(kind, pk="", size=""):
    if kind != "tutor":
        kind = "student"
    return format_html(
        '<img class="avatar {}" src="{}" alt="" width="256" height="256" decoding="sync" data-morph="{}-{}">',
        size, static("img/avatars/" + kind + ".png"), kind, pk,
    )


@register.filter
def duration(minutes):
    hours = minutes // 60
    rest = minutes % 60
    if hours == 0:
        return str(rest) + " min"
    if rest == 0:
        return str(hours) + " h"
    return str(hours) + " h " + str(rest) + " min"


@register.filter
def ago(value):
    seconds = (timezone.now() - value).total_seconds()
    if seconds < 60:
        return "Just now"
    return timesince(value, depth=1) + " ago"


@register.filter
def lesson_text(value):
    parts = []
    for line in value.splitlines():
        last = parts[-1][0] if parts else ""
        if not line.strip():
            kind = "code" if last == "code" else "empty"
        elif line.startswith("# "):
            kind = "title"
        elif line.startswith("    "):
            kind = "code"
        else:
            kind = "text"
        if kind == last and kind in ["code", "text"]:
            parts[-1][1] += "\n" + line
        else:
            parts.append([kind, line])
    html = ""
    for kind, text in parts:
        if kind == "code":
            html += "<pre>" + escape(dedent(text).rstrip()) + "</pre>"
        elif kind == "title":
            html += "<h2>" + escape(text[2:].strip()) + "</h2>"
        elif kind == "text":
            text = escape(text.strip()).replace("\n", "<br>")
            html += "<p>" + re.sub(r"`([^`]+)`", r"<code>\1</code>", text) + "</p>"
    return mark_safe(html)
