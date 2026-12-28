"""Install the outsourced Claude skills at the commits that were reviewed.

They are not stored in this repository. To update one, review the newer commit
first, then change it here.
"""

import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "outsource" / "skills"


@dataclass(frozen=True, slots=True)
class Source:
    """Skills to copy from one repository at one commit."""

    url: str
    commit: str
    paths: tuple[str, ...]


SOURCES = (
    Source(
        "https://github.com/DietrichGebert/ponytail",
        "c01848810e995f356b91dfcf5d1d24fa8c5dda67",
        ("skills/ponytail",),
    ),
    Source(
        "https://github.com/Nutlope/hallmark",
        "04977e15f3dfd6ee4b74c887dac3eb52665d6c92",
        ("skills/hallmark",),
    ),
    Source(
        "https://github.com/meta/astryx",
        "7974268ec256d84fb73adf330ef796789d6ede0c",
        ("plugins/astryx/skills/astryx",),
    ),
    Source(
        "https://github.com/lucasmarkes/hairline",
        "034f4bf9902c6adcf3cf39d82f85e6010cb4e094",
        ("skills/hairline-create", "skills/hairline-adopt"),
    ),
    Source(
        "https://github.com/heydamir/unslop",
        "86c7e48a902b3ebab404a79489efdf16ae068773",
        ("skills/unslop",),
    ),
)


def _git(folder: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=folder, check=True)  # noqa: S603, S607


def install(source: Source, target: Path) -> list[str]:
    """Copy a source's skills into the target folder and return their names."""
    names = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        checkout = Path(temporary)
        _git(checkout, "init", "--quiet")
        _git(checkout, "sparse-checkout", "set", *source.paths)
        _git(
            checkout, "fetch", "--quiet", "--depth=1", "--filter=blob:none",
            source.url, source.commit,
        )  # fmt: skip
        _git(checkout, "remote", "add", "origin", source.url)
        _git(checkout, "checkout", "--quiet", source.commit)
        for path in source.paths:
            skill = checkout / path
            destination = target / skill.name
            shutil.rmtree(destination, ignore_errors=True)
            shutil.copytree(skill, destination)
            shutil.copy2(checkout / "LICENSE", destination / "LICENSE")
            names.append(skill.name)
    return names


def main() -> None:
    """Install every outsourced skill."""
    with ThreadPoolExecutor() as pool:
        for names in pool.map(lambda source: install(source, TARGET), SOURCES):
            print(f"installed {', '.join(names)}")


if __name__ == "__main__":
    main()
