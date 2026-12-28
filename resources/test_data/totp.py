"""The published SHA1 examples of RFC 6238, appendix B."""

from base64 import b32encode

RFC_KEY = b32encode(b"12345678901234567890").decode()
RFC_DIGITS = 8
BROKEN_KEY = "not-base32!"
# Seconds since 1970, and the code at that time.
RFC_CODES = (
    (59, "94287082"),
    (1111111109, "07081804"),
    (1111111111, "14050471"),
    (1234567890, "89005924"),
    (2000000000, "69279037"),
    (20000000000, "65353130"),
)
