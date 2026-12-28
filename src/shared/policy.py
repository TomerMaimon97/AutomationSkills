"""Rules that decide whether a test may run against an environment."""

from collections.abc import Set as AbstractSet

from resources.messages import PolicyMessage
from resources.names import Marker
from src.shared.types.environment import Availability, Environment


class RunPolicy:
    """What may run against one environment."""

    def __init__(self, environment: Environment) -> None:
        self._environment = environment

    @property
    def target(self) -> str:
        """Short name of the environment, such as ``toolshop/prod``."""
        return PolicyMessage.TARGET.format(site=self._environment.site, name=self._environment.name)

    def skip_reason(
        self,
        required_features: AbstractSet[str],
        *,
        prod_safe: bool,
        intrusive: bool,
        load: bool = False,
        private_only: bool = False,
    ) -> str | None:
        """Explain why a test must not run here, or return ``None`` if it may.

        Args:
            required_features: Features the test needs the site to have.
            prod_safe: Whether the test is marked as safe for a live public site.
            intrusive: Whether the test sends attack-style input. This overrides ``prod_safe``.
            load: Whether the test sends many requests at once.
            private_only: Whether the test needs a private copy. This overrides ``prod_safe``.
        """
        environment = self._environment
        if not environment.runnable:
            return PolicyMessage.NOT_AVAILABLE.format(target=self.target)
        if (intrusive or private_only) and environment.availability is not Availability.PRIVATE:
            marker = Marker.INTRUSIVE if intrusive else Marker.PRIVATE_ONLY
            return PolicyMessage.PRIVATE_ONLY.format(target=self.target, marker=marker)
        if load and not environment.allows_load:
            return PolicyMessage.NO_LOAD.format(target=self.target)
        if environment.prod_safe_only and not prod_safe:
            return PolicyMessage.PROD_SAFE_ONLY.format(target=self.target)
        missing = ", ".join(sorted(required_features - environment.features))
        if missing:
            return PolicyMessage.MISSING_FEATURES.format(target=self.target, features=missing)
        return None

    def too_many_workers(self, workers: int | None) -> str | None:
        """Explain why this many parallel workers is too many, or return ``None``."""
        limit = self._environment.max_workers
        if workers is None or workers <= limit:
            return None
        return PolicyMessage.TOO_MANY_WORKERS.format(
            target=self.target, limit=limit, workers=workers
        )
