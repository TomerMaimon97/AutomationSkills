"""Tests for the Allure integration."""

from pathlib import Path

from src.shared.settings import Availability, Environment
from utilities.allure_report import Json, hide_secrets, write_environment


def test_hides_secrets_at_any_depth() -> None:
    data: Json = {
        "email": "a@example.com",
        "Password": "p",
        "headers": [{"Authorization": "Bearer x"}, {"accept": "json"}],
        "access_token": "t",
    }

    assert hide_secrets(data) == {
        "email": "a@example.com",
        "Password": "***",
        "headers": [{"Authorization": "***"}, {"accept": "json"}],
        "access_token": "***",
    }


def test_writes_the_target_into_the_report(tmp_path: Path) -> None:
    environment = Environment(
        site="shop",
        name="prod",
        label="Exists: live public site",
        availability=Availability.EXISTS,
        ui_url="https://shop.example",
    )

    write_environment(tmp_path / "results", environment)

    text = (tmp_path / "results" / "environment.properties").read_text(encoding="utf-8")
    assert "Site=shop\n" in text
    assert "Environment=prod\n" in text
    assert "UI=https://shop.example\n" in text
    assert "API" not in text
