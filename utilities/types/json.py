"""Data that can be written as JSON."""

type Json = dict[str, Json] | list[Json] | str | int | float | bool | None
