"""Storage abstraction for debate sessions."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from pydantic_ai_debate.types import Critique, DebateSession, Position

if TYPE_CHECKING:
    from _shared.metrics import UsageMetrics


@runtime_checkable
class DebateStorageProtocol(Protocol):
    """Protocol for debate storage implementations.

    Any class that has `session`, `positions`, and `critiques` properties can be used
    as storage for the debate toolset.

    Example:
        ```python
        class MyCustomStorage:
            def __init__(self):
                self._session: DebateSession | None = None
                self._positions: dict[str, Position] = {}
                self._critiques: dict[str, Critique] = {}

            @property
            def session(self) -> DebateSession | None:
                return self._session

            @session.setter
            def session(self, value: DebateSession) -> None:
                self._session = value

            @property
            def positions(self) -> dict[str, Position]:
                return self._positions

            @positions.setter
            def positions(self, value: Position) -> None:
                self._positions[value.position_id] = value

            @property
            def critiques(self) -> dict[str, Critique]:
                return self._critiques

            @critiques.setter
            def critiques(self, value: Critique) -> None:
                self._critiques[value.critique_id] = value
        ```
    """

    @property
    def session(self) -> DebateSession | None:
        """Get the current debate session."""
        ...

    @session.setter
    def session(self, value: DebateSession) -> None:
        """Set the debate session."""
        ...

    @property
    def positions(self) -> dict[str, Position]:
        """Get all positions (position_id -> Position)."""
        ...

    @positions.setter
    def positions(self, value: Position) -> None:
        """Add or update a position in the dictionary."""
        ...

    @property
    def critiques(self) -> dict[str, Critique]:
        """Get all critiques (critique_id -> Critique)."""
        ...

    @critiques.setter
    def critiques(self, value: Critique) -> None:
        """Add or update a critique in the dictionary."""
        ...


@dataclass
class DebateStorage:
    """Default in-memory debate storage.

    Simple implementation that stores debate sessions, positions, and critiques in memory.
    Use this for standalone agents or testing.

    Example:
        ```python
        from pydantic_ai_debate import create_debate_toolset, DebateStorage

        storage = DebateStorage()
        toolset = create_debate_toolset(storage=storage)

        # After agent runs, access debate state directly
        print(storage.session)
        print(storage.positions)
        print(storage.critiques)

        # With metrics tracking
        storage = DebateStorage(track_usage=True)
        toolset = create_debate_toolset(storage=storage)
        print(storage.metrics.total_tokens())
        ```
    """

    _session: DebateSession | None = None
    _positions: dict[str, Position] = field(default_factory=dict)
    _critiques: dict[str, Critique] = field(default_factory=dict)
    _metrics: UsageMetrics | None = field(default=None)

    def __init__(self, *, track_usage: bool = False) -> None:
        """Initialize storage with optional metrics tracking.

        Args:
            track_usage: If True, enables usage metrics collection.
        """
        self._session = None
        self._positions = {}
        self._critiques = {}
        self._metrics = None
        if track_usage:
            import os

            toolsets_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if toolsets_dir not in sys.path:
                sys.path.insert(0, toolsets_dir)
            from _shared.metrics import UsageMetrics

            self._metrics = UsageMetrics()

    @property
    def session(self) -> DebateSession | None:
        """Get the current debate session."""
        return self._session

    @session.setter
    def session(self, value: DebateSession) -> None:
        """Set the debate session."""
        self._session = value

    @property
    def positions(self) -> dict[str, Position]:
        """Get all positions (position_id -> Position)."""
        return self._positions

    @positions.setter
    def positions(self, value: Position) -> None:
        """Add or update a position in the dictionary."""
        self._positions[value.position_id] = value

    @property
    def critiques(self) -> dict[str, Critique]:
        """Get all critiques (critique_id -> Critique)."""
        return self._critiques

    @critiques.setter
    def critiques(self, value: Critique) -> None:
        """Add or update a critique in the dictionary."""
        self._critiques[value.critique_id] = value

    @property
    def metrics(self) -> UsageMetrics | None:
        """Get usage metrics if tracking is enabled."""
        return self._metrics

    def get_statistics(self) -> dict[str, int | float]:
        """Get summary statistics about debate operations.

        Returns:
            Dictionary with debate counts and metrics.
        """
        total_positions = len(self._positions)
        total_critiques = len(self._critiques)
        current_round = self._session.current_round if self._session else 0
        max_round = self._session.max_rounds if self._session else 0

        return {
            "has_session": 1 if self._session else 0,
            "total_positions": total_positions,
            "total_critiques": total_critiques,
            "current_round": current_round,
            "max_rounds": max_round,
        }

    def clear(self) -> None:
        """Clear all debate data and reset metrics."""
        self._session = None
        self._positions.clear()
        self._critiques.clear()
        if self._metrics:
            self._metrics.clear()
