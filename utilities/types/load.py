"""What a load run measures."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class LoadEntry:
    """One kind of request, as Locust writes it. Times are in milliseconds."""

    num_requests: int
    num_failures: int
    response_times: dict[float, int]


@dataclass(frozen=True, slots=True, kw_only=True)
class LoadResult:
    """The requests of a whole run. Times are in milliseconds."""

    requests: int
    failures: int
    median: float
    percentile_95: float

    @classmethod
    def from_entries(cls, entries: list[LoadEntry]) -> "LoadResult":
        """Add up the entries of a run."""
        times = sorted(
            time
            for entry in entries
            for time, count in entry.response_times.items()
            for _ in range(count)
        )
        return cls(
            requests=sum(entry.num_requests for entry in entries),
            failures=sum(entry.num_failures for entry in entries),
            median=times[len(times) // 2] if times else 0,
            percentile_95=times[int(len(times) * 0.95)] if times else 0,
        )
