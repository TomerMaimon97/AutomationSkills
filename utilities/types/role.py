"""Roles by which assistive technology, and our page objects, find elements."""

from typing import Literal

type Role = Literal[
    "alert",
    "button",
    "checkbox",
    "combobox",
    "dialog",
    "heading",
    "link",
    "listitem",
    "option",
    "radio",
    "searchbox",
    "textbox",
]
