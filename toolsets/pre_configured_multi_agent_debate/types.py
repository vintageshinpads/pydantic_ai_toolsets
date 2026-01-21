"""Type definitions for pydantic-ai-debate."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Position(BaseModel):
    """A position/argument in a debate.

    Each position represents an argument made by an agent in a specific round.
    Positions can be critiqued and defended across rounds.

    Attributes:
        position_id: Unique identifier for this position.
        agent_role: Role of the agent making this position (pro, con, neutral, judge).
        round_number: The debate round in which this position was made.
        content: The actual argument content.
        evidence: List of evidence citations (for evidence-based debates).
        critiques_addressed: List of critique IDs that this position addresses.
        parent_position_id: ID of parent position if this is a defense/refinement.
    """

    position_id: str
    agent_role: Literal["pro", "con", "neutral", "judge"]
    round_number: int = Field(ge=0, description="The debate round number")
    content: str = Field(..., description="The argument content")
    evidence: list[str] = Field(
        default_factory=list,
        description="List of evidence citations (for evidence-based debates)",
    )
    critiques_addressed: list[str] = Field(
        default_factory=list,
        description="List of critique IDs that this position addresses",
    )
    parent_position_id: str | None = Field(
        default=None,
        description="ID of parent position if this is a defense/refinement",
    )


class Critique(BaseModel):
    """A critique of a position.

    Each critique identifies weaknesses or challenges to a specific position.
    Critiques guide the defense and refinement process.

    Attributes:
        critique_id: Unique identifier for this critique.
        target_position_id: ID of the position being critiqued.
        agent_role: Role of the agent making this critique.
        round_number: The debate round in which this critique was made.
        content: The critique content.
        specific_points: List of specific weaknesses or points raised.
    """

    critique_id: str
    target_position_id: str = Field(..., description="ID of the position being critiqued")
    agent_role: Literal["pro", "con", "neutral", "judge"]
    round_number: int = Field(ge=0, description="The debate round number")
    content: str = Field(..., description="The critique content")
    specific_points: list[str] = Field(
        default_factory=list,
        description="List of specific weaknesses or points raised",
    )


class DebateSession(BaseModel):
    """Complete debate session.

    Tracks the overall state of a debate, including topic, type, rounds, and resolution.

    Attributes:
        debate_id: Unique identifier for this debate session.
        topic: The debate topic/question.
        debate_type: Type of debate (binary, multi_agent, recursive, evidence_based, socratic).
        max_rounds: Maximum number of debate rounds.
        current_round: Current round number (0-indexed).
        status: Current status of the debate (active, completed, resolved).
        resolution: Final resolution text (if resolved).
        winner: Winner of the debate (agent_role, "synthesis", or None).
        parent_debate_id: ID of parent debate if this is a sub-debate.
        parent_position_id: ID of position that spawned this sub-debate.
    """

    debate_id: str
    topic: str = Field(..., description="The debate topic/question")
    debate_type: Literal[
        "binary", "multi_agent", "recursive", "evidence_based", "socratic"
    ] = Field(..., description="Type of debate")
    max_rounds: int = Field(default=5, ge=1, description="Maximum number of debate rounds")
    current_round: int = Field(default=0, ge=0, description="Current round number")
    status: Literal["active", "completed", "resolved"] = Field(
        default="active", description="Current status of the debate"
    )
    resolution: str | None = Field(
        default=None, description="Final resolution text (if resolved)"
    )
    winner: str | None = Field(
        default=None,
        description="Winner of the debate (agent_role, 'synthesis', or None)",
    )
    parent_debate_id: str | None = Field(
        default=None, description="ID of parent debate if this is a sub-debate"
    )
    parent_position_id: str | None = Field(
        default=None, description="ID of position that spawned this sub-debate"
    )


# Input models for tools


class ProposePositionItem(BaseModel):
    """Input model for the propose_position tool."""

    agent_role: Literal["pro", "con", "neutral"] = Field(
        ..., description="Role of the agent proposing this position"
    )
    content: str = Field(..., description="The argument content")
    evidence: list[str] = Field(
        default_factory=list,
        description="List of evidence citations (for evidence-based debates)",
    )


class CritiquePositionItem(BaseModel):
    """Input model for the critique_position tool."""

    target_position_id: str = Field(..., description="ID of the position to critique")
    agent_role: Literal["pro", "con", "neutral"] = Field(
        ..., description="Role of the agent making this critique"
    )
    content: str = Field(..., description="The critique content")
    specific_points: list[str] = Field(
        ...,
        min_length=1,
        description="List of specific weaknesses or points raised",
    )


class DefendPositionItem(BaseModel):
    """Input model for the defend_position tool."""

    position_id: str = Field(
        ..., description="ID of the position to defend/strengthen"
    )
    agent_role: Literal["pro", "con", "neutral"] = Field(
        ..., description="Role of the agent defending this position"
    )
    content: str = Field(
        ...,
        description="The defense content addressing critiques and strengthening the position",
    )
    critiques_addressed: list[str] = Field(
        default_factory=list,
        description="List of critique IDs that this defense addresses. Can be empty if strengthening position without addressing specific critiques.",
    )
    evidence: list[str] = Field(
        default_factory=list,
        description="Additional evidence citations",
    )


class ResolveDebateItem(BaseModel):
    """Input model for the resolve_debate tool."""

    resolution_type: Literal["judge", "synthesis", "vote"] = Field(
        ..., description="Type of resolution"
    )
    resolution_content: str = Field(..., description="The resolution text/explanation")
    winner: str | None = Field(
        default=None,
        description="Winner agent_role (for judge/vote) or None for synthesis",
    )
    synthesis_elements: list[str] = Field(
        default_factory=list,
        description="List of elements synthesized from both positions (for synthesis type)",
    )


class InitiateDebateItem(BaseModel):
    """Input model for the initiate_debate tool."""

    topic: str = Field(..., description="The debate topic/question")
    debate_type: Literal[
        "binary", "multi_agent", "recursive", "evidence_based", "socratic"
    ] = Field(..., description="Type of debate")
    max_rounds: int = Field(default=5, ge=1, description="Maximum number of debate rounds")


class OrchestrateRoundItem(BaseModel):
    """Input model for the orchestrate_round tool."""

    round_number: int = Field(..., ge=1, description="Round number to orchestrate")


class CreateSubDebateItem(BaseModel):
    """Input model for the create_sub_debate tool."""

    parent_position_id: str = Field(
        ..., description="ID of the position that needs sub-debate"
    )
    sub_topic: str = Field(..., description="Topic for the sub-debate")
    max_rounds: int = Field(default=3, ge=1, description="Maximum rounds for sub-debate")

