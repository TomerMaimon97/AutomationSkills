"""Keeps secrets out of what other people can read, such as reports and logs."""

import re

from resources.names import HIDDEN_VALUE, SECRET_WORDS
from utilities.types.json import Json


class SecretHider:
    """Replaces the values of secret-looking names."""

    _secret = re.compile("|".join(SECRET_WORDS), re.IGNORECASE)

    # A secret-looking name and its value, a login token, and a password in an address.
    _secret_in_text = re.compile(
        r"""(?P<name>[\w-]*(?:"""
        + "|".join(word.strip("^$") for word in SECRET_WORDS)
        + r""")[\w-]*["']*\s*[:=]\s*)(?:"[^"]*"|'[^']*'|(?:Bearer\s+)?[^\s,;&}]+)"""
        r"""|Bearer\s+\S+|eyJ[\w-]+\.[\w-]+\.[\w-]*|(?<=://)[^\s/@]+:[^\s/@]+(?=@)""",
        re.IGNORECASE,
    )

    @classmethod
    def hide_in_text(cls, text: str) -> str:
        """Return a text without the values that follow secret-looking names."""
        return cls._secret_in_text.sub(lambda found: (found["name"] or "") + HIDDEN_VALUE, text)

    @classmethod
    def names_a_secret(cls, name: str) -> bool:
        """Return whether a name, such as a header's, looks like it holds a secret."""
        return cls._secret.search(name) is not None

    @classmethod
    def hide(cls, data: Json) -> Json:
        """Return a copy with the values of secret-looking keys replaced."""
        if isinstance(data, dict):
            return {
                key: HIDDEN_VALUE if cls._secret.search(key) else cls.hide(value)
                for key, value in data.items()
            }
        if isinstance(data, list):
            return [cls.hide(item) for item in data]
        return data
