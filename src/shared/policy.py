"""Rules that decide whether a test may run against an environment."""

from collections.abc import Set as AbstractSet

from resources.messages import PolicyMessage
from src.shared.types.environment import Availability, Environment


def target_of(environment: Environment) -> str:
    """Return the short name of an environment, such as ``toolshop/prod``."""
    return PolicyMessage.TARGET.format(site=environment.site, name=environment.name)


def skip_reason(
    environment: Environment,
    required_features: AbstractSet[str],
    *,
    prod_safe: bool,
    intrusive: bool = False,
) -> str | None:
    """Explain why a test must not run here, or return ``None`` if it may.

    Args:
        environment: The environment the test would target.
        required_features: Features the test needs the site to have.
        prod_safe: Whether the test is marked as safe for a live public site.
        intrusive: Whether the test sends attack-style input. This overrides ``prod_safe``.
    """
    target = target_of(environment)
    if not environment.runnable:
        return PolicyMessage.NOT_AVAILABLE.format(target=target)
    if intrusive and environment.availability is not Availability.PRIVATE:
        return PolicyMessage.PRIVATE_ONLY.format(target=target)
    if environment.prod_safe_only and not prod_safe:
        return PolicyMessage.PROD_SAFE_ONLY.format(target=target)
    missing = sorted(required_features - environment.features)
    if missing:
        return PolicyMessage.MISSING_FEATURES.format(target=target, features=", ".join(missing))
    return None


def too_many_workers(environment: Environment, workers: int | None) -> str | None:
    """Explain why this many parallel workers is too many, or return ``None``."""
    if workers is None or workers <= environment.max_workers:
        return None
    return PolicyMessage.TOO_MANY_WORKERS.format(
        target=target_of(environment), limit=environment.max_workers, workers=workers
    )
