"""Storage abstraction for graph of thoughts."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from .types import GraphEdge, GraphNode, NodeEvaluation

if TYPE_CHECKING:
    from .._shared.metrics import UsageMetrics


@runtime_checkable
class GoTStorageProtocol(Protocol):
    """Protocol for graph of thoughts storage implementations.

    Any class that has `nodes`, `edges`, and `evaluations` properties can be used
    as storage for the GoT toolset.

    Example:
        ```python
        class MyCustomStorage:
            def __init__(self):
                self._nodes: dict[str, GraphNode] = {}
                self._edges: dict[str, GraphEdge] = {}
                self._evaluations: dict[str, NodeEvaluation] = {}

            @property
            def nodes(self) -> dict[str, GraphNode]:
                return self._nodes

            @nodes.setter
            def nodes(self, value: GraphNode) -> None:
                self._nodes[value.node_id] = value

            @property
            def edges(self) -> dict[str, GraphEdge]:
                return self._edges

            @edges.setter
            def edges(self, value: GraphEdge) -> None:
                self._edges[value.edge_id] = value

            @property
            def evaluations(self) -> dict[str, NodeEvaluation]:
                return self._evaluations

            @evaluations.setter
            def evaluations(self, value: NodeEvaluation) -> None:
                self._evaluations[value.node_id] = value
        ```
    """

    @property
    def nodes(self) -> dict[str, GraphNode]:
        """Get the current dictionary of nodes (node_id -> GraphNode)."""
        ...

    @nodes.setter
    def nodes(self, value: GraphNode) -> None:
        """Add or update a node in the dictionary."""
        ...

    @property
    def edges(self) -> dict[str, GraphEdge]:
        """Get the current dictionary of edges (edge_id -> GraphEdge)."""
        ...

    @edges.setter
    def edges(self, value: GraphEdge) -> None:
        """Add or update an edge in the dictionary."""
        ...

    @property
    def evaluations(self) -> dict[str, NodeEvaluation]:
        """Get the current dictionary of node evaluations (node_id -> NodeEvaluation)."""
        ...

    @evaluations.setter
    def evaluations(self, value: NodeEvaluation) -> None:
        """Add or update a node evaluation in the dictionary."""
        ...

    def summary(self) -> dict[str, Any]:
        """Get comprehensive JSON summary of storage state and metrics.
        
        Returns:
            Dictionary containing storage state, statistics, and usage metrics.
        """
        ...


@dataclass
class GoTStorage:
    """Default in-memory graph of thoughts storage.

    Simple implementation that stores nodes, edges, and evaluations in memory.
    Use this for standalone agents or testing.

    Example:
        ```python
        from pydantic_ai_toolsets import create_got_toolset, GoTStorage

        storage = GoTStorage()
        toolset = create_got_toolset(storage=storage)

        # After agent runs, access nodes, edges, and evaluations directly
        print(storage.nodes)
        print(storage.edges)
        print(storage.evaluations)

        # With metrics tracking
        storage = GoTStorage(track_usage=True)
        toolset = create_got_toolset(storage=storage)
        print(storage.metrics.total_tokens())
        ```
    """

    _nodes: dict[str, GraphNode] = field(default_factory=dict)
    _edges: dict[str, GraphEdge] = field(default_factory=dict)
    _evaluations: dict[str, NodeEvaluation] = field(default_factory=dict)
    _metrics: UsageMetrics | None = field(default=None)

    def __init__(self, *, track_usage: bool = False) -> None:
        """Initialize storage with optional metrics tracking.

        Args:
            track_usage: If True, enables usage metrics collection.
        """
        self._nodes = {}
        self._edges = {}
        self._evaluations = {}
        self._metrics = None
        if track_usage:
            import os

            toolsets_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if toolsets_dir not in sys.path:
                sys.path.insert(0, toolsets_dir)
            from .._shared.metrics import UsageMetrics

            self._metrics = UsageMetrics()

    @property
    def nodes(self) -> dict[str, GraphNode]:
        """Get the current dictionary of nodes."""
        return self._nodes

    @nodes.setter
    def nodes(self, value: GraphNode) -> None:
        """Add or update a node in the dictionary."""
        self._nodes[value.node_id] = value

    @property
    def edges(self) -> dict[str, GraphEdge]:
        """Get the current dictionary of edges."""
        return self._edges

    @edges.setter
    def edges(self, value: GraphEdge) -> None:
        """Add or update an edge in the dictionary."""
        self._edges[value.edge_id] = value

    @property
    def evaluations(self) -> dict[str, NodeEvaluation]:
        """Get the current dictionary of node evaluations."""
        return self._evaluations

    @evaluations.setter
    def evaluations(self, value: NodeEvaluation) -> None:
        """Add or update a node evaluation in the dictionary."""
        self._evaluations[value.node_id] = value

    @property
    def metrics(self) -> UsageMetrics | None:
        """Get usage metrics if tracking is enabled."""
        return self._metrics

    def get_statistics(self) -> dict[str, int | float]:
        """Get summary statistics about the graph.

        Returns:
            Dictionary with node, edge, and evaluation counts.
        """
        total_nodes = len(self._nodes)
        active = sum(1 for n in self._nodes.values() if n.status == "active")
        pruned = sum(1 for n in self._nodes.values() if n.status == "pruned")
        solutions = sum(1 for n in self._nodes.values() if n.is_solution)
        aggregated = sum(1 for n in self._nodes.values() if n.aggregated_from)
        refined = sum(1 for n in self._nodes.values() if n.refinement_count > 0)

        # Edge statistics
        edges_by_type: dict[str, int] = {}
        for e in self._edges.values():
            edges_by_type[e.edge_type] = edges_by_type.get(e.edge_type, 0) + 1

        return {
            "total_nodes": total_nodes,
            "active_nodes": active,
            "pruned_nodes": pruned,
            "solution_nodes": solutions,
            "aggregated_nodes": aggregated,
            "refined_nodes": refined,
            "total_edges": len(self._edges),
            "edges_by_type": edges_by_type,
            "evaluations": len(self._evaluations),
        }

    def graph_complexity(self) -> dict[str, float]:
        """Calculate graph complexity metrics.

        Returns:
            Dictionary with complexity metrics (density, avg degree).
        """
        n_nodes = len(self._nodes)
        n_edges = len(self._edges)

        if n_nodes <= 1:
            return {"density": 0.0, "avg_degree": 0.0}

        # Density: actual edges / possible edges
        max_edges = n_nodes * (n_nodes - 1)
        density = n_edges / max_edges if max_edges > 0 else 0.0

        # Average degree
        avg_degree = (2 * n_edges) / n_nodes if n_nodes > 0 else 0.0

        return {"density": density, "avg_degree": avg_degree}

    def summary(self) -> dict[str, Any]:
        """Get comprehensive JSON summary of storage state and metrics.

        Returns:
            Dictionary containing storage state, statistics, and usage metrics.
        """
        summary_dict: dict[str, Any] = {
            "toolset": "graph_of_thought_reasoning",
            "statistics": self.get_statistics(),
        }

        # Add storage-specific data
        summary_dict["storage"] = {
            "nodes": {
                node_id: {
                    "node_id": node.node_id,
                    "content": node.content,
                    "status": node.status,
                    "is_solution": node.is_solution,
                    "aggregated_from": node.aggregated_from,
                    "refinement_count": node.refinement_count,
                }
                for node_id, node in self._nodes.items()
            },
            "edges": {
                edge_id: {
                    "edge_id": edge.edge_id,
                    "source_id": edge.source_id,
                    "target_id": edge.target_id,
                    "edge_type": edge.edge_type,
                }
                for edge_id, edge in self._edges.items()
            },
            "evaluations": {
                node_id: {
                    "node_id": eval.node_id,
                    "score": eval.score,
                    "reasoning": eval.reasoning,
                }
                for node_id, eval in self._evaluations.items()
            },
        }

        # Add metrics if available
        if self._metrics:
            summary_dict["usage_metrics"] = self._metrics.to_dict()

        return summary_dict

    def clear(self) -> None:
        """Clear all nodes, edges, evaluations, and reset metrics."""
        self._nodes.clear()
        self._edges.clear()
        self._evaluations.clear()
        if self._metrics:
            self._metrics.clear()
