"""Storage abstraction for beam search."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from .types import BeamCandidate, BeamStep

if TYPE_CHECKING:
    from .._shared.metrics import UsageMetrics


@runtime_checkable
class BeamStorageProtocol(Protocol):
    """Protocol for beam search storage implementations.

    Any class that has `candidates` and `steps` properties can be used
    as storage for the beam search toolset.

    Example:
        ```python
        class MyCustomStorage:
            def __init__(self):
                self._candidates: dict[str, BeamCandidate] = {}
                self._steps: list[BeamStep] = []

            @property
            def candidates(self) -> dict[str, BeamCandidate]:
                return self._candidates

            @candidates.setter
            def candidates(self, value: BeamCandidate) -> None:
                self._candidates[value.candidate_id] = value

            @property
            def steps(self) -> list[BeamStep]:
                return self._steps

            @steps.setter
            def steps(self, value: BeamStep) -> None:
                # Update or append step
                ...
        ```
    """

    @property
    def candidates(self) -> dict[str, BeamCandidate]:
        """Get the current dictionary of candidates (candidate_id -> BeamCandidate)."""
        ...

    @candidates.setter
    def candidates(self, value: BeamCandidate) -> None:
        """Add or update a candidate in the dictionary."""
        ...

    @property
    def steps(self) -> list[BeamStep]:
        """Get the current list of beam steps."""
        ...

    @steps.setter
    def steps(self, value: BeamStep) -> None:
        """Add or update a step in the list."""
        ...

    def summary(self) -> dict[str, Any]:
        """Get comprehensive JSON summary of storage state and metrics.
        
        Returns:
            Dictionary containing storage state, statistics, and usage metrics.
        """
        ...


@dataclass
class BeamStorage:
    """Default in-memory beam search storage.

    Simple implementation that stores candidates and steps in memory.
    Use this for standalone agents or testing.

    Example:
        ```python
        from pydantic_ai_toolsets import create_beam_toolset, BeamStorage

        storage = BeamStorage()
        toolset = create_beam_toolset(storage=storage)

        # After agent runs, access candidates and steps directly
        print(storage.candidates)
        print(storage.steps)

        # With metrics tracking
        storage = BeamStorage(track_usage=True)
        toolset = create_beam_toolset(storage=storage)
        print(storage.metrics.total_tokens())
        ```
    """

    _candidates: dict[str, BeamCandidate] = field(default_factory=dict)
    _steps: list[BeamStep] = field(default_factory=list)
    _metrics: UsageMetrics | None = field(default=None)

    def __init__(self, *, track_usage: bool = False) -> None:
        """Initialize storage with optional metrics tracking.

        Args:
            track_usage: If True, enables usage metrics collection.
        """
        self._candidates = {}
        self._steps = []
        self._metrics = None
        if track_usage:
            import os

            toolsets_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if toolsets_dir not in sys.path:
                sys.path.insert(0, toolsets_dir)
            from .._shared.metrics import UsageMetrics

            self._metrics = UsageMetrics()

    @property
    def candidates(self) -> dict[str, BeamCandidate]:
        """Get the current dictionary of candidates."""
        return self._candidates

    @candidates.setter
    def candidates(self, value: BeamCandidate) -> None:
        """Add or update a candidate in the dictionary."""
        self._candidates[value.candidate_id] = value

    @property
    def steps(self) -> list[BeamStep]:
        """Get the current list of beam steps."""
        return self._steps

    @steps.setter
    def steps(self, value: BeamStep) -> None:
        """Add or update a step in the list."""
        for i, step in enumerate(self._steps):
            if step.step_index == value.step_index:
                self._steps[i] = value
                return
        self._steps.append(value)
        self._steps.sort(key=lambda s: s.step_index)

    @property
    def metrics(self) -> UsageMetrics | None:
        """Get usage metrics if tracking is enabled."""
        return self._metrics

    def get_statistics(self) -> dict[str, int | float]:
        """Get summary statistics about the beam search.

        Returns:
            Dictionary with candidate counts and beam metrics.
        """
        total = len(self._candidates)
        scored = sum(1 for c in self._candidates.values() if c.score is not None)
        terminal = sum(1 for c in self._candidates.values() if c.is_terminal)
        max_depth = max((c.depth for c in self._candidates.values()), default=0)
        avg_beam_width = (
            sum(s.beam_width for s in self._steps) / len(self._steps) if self._steps else 0
        )

        return {
            "total_candidates": total,
            "scored_candidates": scored,
            "terminal_candidates": terminal,
            "max_depth": max_depth,
            "total_steps": len(self._steps),
            "avg_beam_width": avg_beam_width,
        }

    def beam_width_history(self) -> list[tuple[int, int]]:
        """Get beam width at each step.

        Returns:
            List of (step_index, beam_width) tuples.
        """
        return [(s.step_index, s.beam_width) for s in sorted(self._steps, key=lambda s: s.step_index)]

    def summary(self) -> dict[str, Any]:
        """Get comprehensive JSON summary of storage state and metrics.

        Returns:
            Dictionary containing storage state, statistics, and usage metrics.
        """
        summary_dict: dict[str, Any] = {
            "toolset": "beam_search_reasoning",
            "statistics": self.get_statistics(),
        }

        # Add storage-specific data
        summary_dict["storage"] = {
            "candidates": {
                candidate_id: {
                    "candidate_id": candidate.candidate_id,
                    "content": candidate.content,
                    "depth": candidate.depth,
                    "score": candidate.score,
                    "is_terminal": candidate.is_terminal,
                }
                for candidate_id, candidate in self._candidates.items()
            },
            "steps": [
                {
                    "step_index": step.step_index,
                    "beam_width": step.beam_width,
                    "candidate_ids": step.candidate_ids,
                }
                for step in self._steps
            ],
        }

        # Add metrics if available
        if self._metrics:
            summary_dict["usage_metrics"] = self._metrics.to_dict()

        return summary_dict

    def clear(self) -> None:
        """Clear all candidates, steps, and reset metrics."""
        self._candidates.clear()
        self._steps.clear()
        if self._metrics:
            self._metrics.clear()
