"""Rules that decide whether a test may run against an environment."""

from collections.abc import Set as AbstractSet

from automation.shared.settings import Environment


def skip_reason(
    environment: Environment, required_features: AbstractSet[str], *, prod_safe: bool
) -> str | None:
    """Explain why a test must not run here, or return ``None`` if it may.

    Args:
        environment: The environment the test would target.
        required_features: Features the test needs the site to have.
        prod_safe: Whether the test is marked as safe for a live public site.
    """
    target = f"{environment.site}/{environment.name}"
    if not environment.runnable:
        return f"{target} is not available"
    if environment.prod_safe_only and not prod_safe:
        return f"{target} only runs tests marked prod_safe"
    missing = sorted(required_features - environment.features)
    if missing:
        return f"{target} does not support: {', '.join(missing)}"
    return None


def too_many_workers(environment: Environment, workers: int | None) -> str | None:
    """Explain why this many parallel workers is too many, or return ``None``."""
    if workers is None or workers <= environment.max_workers:
        return None
    return (
        f"{environment.site}/{environment.name} allows at most "
        f"{environment.max_workers} parallel workers, not {workers}"
    )
