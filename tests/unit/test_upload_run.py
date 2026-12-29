"""Tests for sending a run to Test Runner."""

import pytest

from resources.test_data.runs import PLAIN_ADDRESSES, SAFE_ADDRESSES
from src.scripts.upload_run import RunUploader
from utilities.verifications.verify import Verify


@pytest.mark.parametrize("address", PLAIN_ADDRESSES)
def test_the_token_never_travels_unencrypted(address: str) -> None:
    """Uploading to another computer needs an encrypted connection."""
    with pytest.raises(ValueError, match="https"):
        RunUploader(address)


@pytest.mark.parametrize(("address", "is_local"), SAFE_ADDRESSES.items())
def test_only_this_computer_signs_in_by_itself(address: str, is_local: bool) -> None:
    """The local sign-in is used only for an address on this computer."""
    Verify.value(RunUploader(address).is_local).equals(is_local)
