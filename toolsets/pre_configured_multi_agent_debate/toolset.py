"""Debate toolset for pydantic-ai agents."""

from __future__ import annotations

import sys
import time
import uuid
from typing import Any

from pydantic_ai import Agent
from pydantic_ai.toolsets import FunctionToolset

from pydantic_ai_debate.storage import DebateStorage, DebateStorageProtocol
from pydantic_ai_debate.types import (
    CreateSubDebateItem,
    Critique,
    CritiquePositionItem,
    DebateSession,
    DefendPositionItem,
    InitiateDebateItem,
    OrchestrateRoundItem,
    Position,
    ProposePositionItem,
    ResolveDebateItem,
)

# =============================================================================
# SYSTEM PROMPT - Contains "when and why" to use the toolset
# =============================================================================

DEBATE_SYSTEM_PROMPT = """
## Debate

You have access to tools for managing structured debates:
- `read_debate`: Read current debate state
- `initiate_debate`: Start a new debate session
- `propose_position`: Propose your initial position
- `critique_position`: Critique an opposing position
- `defend_position`: Defend and strengthen your position
- `orchestrate_round`: Orchestrate a debate round with multiple agents
- `resolve_debate`: Resolve the debate with judgment or synthesis (FINAL STEP)
- `create_sub_debate`: Create a nested debate on a contested point

### When to Use Debate

Use these tools in these scenarios:
1. Complex decisions requiring multiple perspectives
2. Problems where adversarial reasoning improves outcomes
3. Situations where structured argumentation is valuable
4. Tasks where challenging assumptions leads to better solutions
5. Problems requiring evidence-based evaluation

### Debate Process

1. **Initiate**: Start a debate session with a topic
2. **Propose**: Agents propose initial positions (round 0-1)
3. **Critique**: Agents critique opposing positions
4. **Defend**: Agents defend and strengthen their positions
5. **Orchestrate**: Manage rounds of argumentation (2-5 rounds typical)
6. **Resolve**: Judge evaluates or synthesize best elements

### Debate Types

- **Binary**: Two agents, opposing positions (pro/con)
- **Multi-Agent**: 3+ agents with diverse viewpoints
- **Recursive**: Debates spawn sub-debates on contested points
- **Evidence-Based**: Agents must cite sources for claims
- **Socratic**: One agent asks probing questions, other defends

### Workflow

1. Call `read_debate` to see current state
2. If no debate exists, use `initiate_debate` to start one
3. Propose your position using `propose_position` (if round 0-1)
4. Critique opposing positions using `critique_position`
5. Defend your position using `defend_position` addressing critiques
6. Use `orchestrate_round` to manage multi-agent interactions
7. **STOP** and resolve using `resolve_debate` when:
   - Max rounds reached (status is "completed")
   - You have enough information to make a judgment
   - The user requests resolution

### Stopping Conditions

The debate MUST end when:
- Max rounds are reached (status becomes "completed")
- A resolution is provided via `resolve_debate` (status becomes "resolved")
- Once resolved, do NOT continue debating or call tools except `read_debate`

**IMPORTANT**: Always call `read_debate` before proposing, critiquing, or defending.
"""

# =============================================================================
# TOOL DESCRIPTIONS - Contains "how" to use each specific tool
# =============================================================================

READ_DEBATE_DESCRIPTION = """Read the current debate state.

Returns session info, positions, critiques, and round status.

Precondition: Call before every propose_position, critique_position, or defend_position.
"""

INITIATE_DEBATE_DESCRIPTION = """Initiate a new debate session.

Parameters:
- topic: Debate topic/question
- debate_type: binary, multi_agent, recursive, evidence_based, or socratic
- max_rounds: Maximum rounds (typically 3-5)

Returns session ID and setup confirmation.

Precondition: Call read_debate first to check if debate exists.
"""

PROPOSE_POSITION_DESCRIPTION = """Propose your initial position.

Parameters:
- position_content: Your position/argument
- agent_id: Your agent identifier

Returns position ID and round info.

Precondition: Call read_debate first. Use in rounds 0-1.
"""

CRITIQUE_POSITION_DESCRIPTION = """Critique an opposing position.

Parameters:
- position_id: Position to critique
- critique_points: List of specific critique points
- agent_id: Your agent identifier

Returns critique ID and summary.

Precondition: Call read_debate first.
"""

DEFEND_POSITION_DESCRIPTION = """Defend and strengthen your position.

Parameters:
- position_id: Your position to defend
- defense_content: Defense addressing critiques
- agent_id: Your agent identifier

Returns updated position info.

Precondition: Call read_debate first.
"""

ORCHESTRATE_ROUND_DESCRIPTION = """Orchestrate a debate round with multiple agents.

Parameters:
- round_plan: Plan for the round (who speaks, order)
- agent_actions: List of actions for each agent

Returns round summary and updated state.

Precondition: Call read_debate first.
"""

RESOLVE_DEBATE_DESCRIPTION = """Resolve the debate with judgment or synthesis.

Parameters:
- resolution_type: judge, vote, or synthesis
- resolution_content: Complete resolution (2-3 paragraphs)
- winner: Winner position ID (for judge/vote type)

FINAL STEP - Call once when debate should end.

Precondition: Call read_debate first.
"""

CREATE_SUB_DEBATE_DESCRIPTION = """Create a nested debate on a contested point.

Parameters:
- parent_debate_id: Parent debate ID
- sub_topic: Specific point to debate
- debate_type: Type for sub-debate

Returns sub-debate session ID.

Precondition: Call read_debate first.
"""

# Legacy constant for backward compatibility
DEBATE_TOOL_DESCRIPTION = PROPOSE_POSITION_DESCRIPTION

READ_DEBATE_DESCRIPTION = """
Read the current debate state.

**CRITICAL**: Call this BEFORE every propose_position, critique_position, or defend_position call to:
- Review the current debate state and round
- See existing positions and critiques
- Understand your role and turn order
- Know what critiques you need to address
- Make informed decisions about your next move

Returns:
- Current debate session (topic, type, round, status)
- All positions with their content and rounds
- All critiques with their targets and points
- Summary of debate progress
"""

INITIATE_DEBATE_DESCRIPTION = """
Initiate a new debate session.

Use this tool to start a debate on a topic. This creates the debate session
and sets up the structure for positions and critiques.

When initiating:
- Choose an appropriate debate type for the topic
- Set max_rounds based on complexity (typically 3-5 rounds)
- The debate will start at round 0 with status "active"
"""

PROPOSE_POSITION_DESCRIPTION = """
Propose an initial position in the debate.

Use this tool to present your initial argument for or against the debate topic.
This should be done in rounds 0-1, before extensive critique begins.

**CRITICAL**: Call read_debate first to see current state and ensure it's the right round.

When proposing:
- This should be your initial position (rounds 0-1)
- Make a clear, well-reasoned argument
- Include evidence if this is an evidence-based debate
- Your agent_role must match the debate type (pro/con for binary)
"""

CRITIQUE_POSITION_DESCRIPTION = """
Critique an opposing position.

Use this tool to challenge an opponent's position by identifying weaknesses,
questioning assumptions, or pointing out flaws.

**CRITICAL**: Call read_debate first to see which positions exist to critique.

When critiquing:
- Target a specific position by its position_id
- Be specific about weaknesses (logical errors, missing evidence, etc.)
- Provide concrete points that can be addressed
- Your agent_role should oppose the target position's role
"""

DEFEND_POSITION_DESCRIPTION = """
Defend and strengthen a position against critiques.

Use this tool to respond to critiques raised against your position and
strengthen your argument with additional reasoning or evidence.

**CRITICAL**: Call read_debate first to see critiques against your position.

When defending:
- Reference the position_id you're defending
- If there are critiques, address them by including their critique_ids in critiques_addressed
- If there are no critiques yet, you can still strengthen your position (critiques_addressed can be empty)
- Provide additional reasoning or evidence
- Strengthen your argument beyond just responding to critiques
"""

ORCHESTRATE_ROUND_DESCRIPTION = """
Orchestrate a debate round with multiple agents.

Use this tool to manage a round of debate where multiple agents interact.
This creates agents for each role and manages their turn-taking.

**CRITICAL**: Call read_debate first to see current debate state.

When orchestrating:
- Specify the round_number to orchestrate
- Agents will be created automatically for each role
- Each agent will critique opponents and defend their position
- The round will advance automatically
"""

RESOLVE_DEBATE_DESCRIPTION = """
Resolve the debate with judgment or synthesis.

Use this tool to conclude the debate by either:
- Judge: Evaluate both positions and declare a winner
- Synthesis: Combine best elements from both positions
- Vote: Record votes from multiple judges

**CRITICAL**: Call read_debate first to review all positions and critiques.

**IMPORTANT**: This tool directly resolves the debate. Do NOT call this tool recursively.
If you are a judge agent, provide your evaluation directly in resolution_content and winner fields.

When resolving:
- Choose appropriate resolution_type
- Provide clear reasoning in resolution_content (this is your final judgment)
- For judge/vote: specify the winner (must be 'pro' or 'con' for binary debates)
- For synthesis: list elements from each position in synthesis_elements
- The debate will be marked as resolved after calling this tool once
"""

CREATE_SUB_DEBATE_DESCRIPTION = """
Create a nested debate on a contested point.

Use this tool to spawn a sub-debate when a specific point needs deeper
examination. This is useful for recursive debates.

**CRITICAL**: Call read_debate first to identify contested points.

When creating sub-debates:
- Reference the parent_position_id that needs clarification
- Define a focused sub_topic for the nested debate
- Sub-debates typically have fewer rounds (2-3)
"""


def create_debate_toolset(
    storage: DebateStorageProtocol | None = None,
    *,
    id: str | None = None,
    agent_model: str | None = None,
    agent_configs: dict[str, dict[str, Any]] | None = None,
    auto_orchestrate: bool = False,
    track_usage: bool = False,
) -> FunctionToolset[Any]:
    """Create a debate toolset for multi-agent structured debates.

    This toolset provides tools for AI agents to engage in structured debates,
    with support for creating and orchestrating multiple agent instances.

    Args:
        storage: Optional storage backend. Defaults to in-memory DebateStorage.
            You can provide a custom storage implementing DebateStorageProtocol
            for persistence or integration with other systems.
        id: Optional unique ID for the toolset.
        agent_model: Default model string for creating agents (e.g., "openai:gpt-4").
            Required if agent_configs not provided or if auto_orchestrate=True.
        agent_configs: Per-role agent configurations:
            {
                "pro": {"model": "openai:gpt-4", "system_prompt": "..."},
                "con": {"model": "openai:gpt-4", "system_prompt": "..."},
                "judge": {"model": "openai:gpt-4", "system_prompt": "..."}
            }
        auto_orchestrate: If True, tools automatically orchestrate agent interactions.

    Returns:
        FunctionToolset compatible with any pydantic-ai agent.

    Example (standalone):
        ```python
        from pydantic_ai import Agent
        from pydantic_ai_debate import create_debate_toolset

        agent = Agent("openai:gpt-4", toolsets=[create_debate_toolset()])
        result = await agent.run("Debate: Should we adopt microservices?")
        ```

    Example (with multi-agent orchestration):
        ```python
        from pydantic_ai_debate import create_debate_toolset, DebateStorage

        storage = DebateStorage()
        toolset = create_debate_toolset(
            storage=storage,
            agent_model="openai:gpt-4",
            agent_configs={
                "pro": {"system_prompt": "You argue FOR positions persuasively."},
                "con": {"system_prompt": "You argue AGAINST positions critically."},
            },
            auto_orchestrate=True,
        )

        orchestrator = Agent("openai:gpt-4", toolsets=[toolset])
        result = await orchestrator.run("Start a debate on microservices")
        ```
    """
    if storage is not None:
        _storage = storage
    else:
        _storage = DebateStorage(track_usage=track_usage)

    # Store agent configs in closure for tools to use
    _agent_model = agent_model
    _agent_configs = agent_configs or {}
    _auto_orchestrate = auto_orchestrate

    # Cache for agent instances (by role)
    _agent_cache: dict[str, Agent] = {}
    
    # Flag to prevent recursive judge calls
    _judge_evaluating: bool = False

    toolset: FunctionToolset[Any] = FunctionToolset(id=id)
    _metrics = getattr(_storage, "metrics", None) if hasattr(_storage, "metrics") else None
    
    # Create restricted toolset for debater agents (pro/con/neutral)
    # They should NOT have access to orchestration tools
    debater_toolset: FunctionToolset[Any] = FunctionToolset(id=f"{id}_debater" if id else None)

    def _get_status_summary() -> str:
        """Get one-line status summary."""
        if not _storage.session:
            return "Status: ○ No session"
        session = _storage.session
        total_positions = len(_storage.positions)
        if session.status == "resolved":
            return f"Status: ✓ Resolved | Winner: {session.winner or 'N/A'}"
        return f"Status: ● Active | Round {session.current_round}/{session.max_rounds}, {total_positions} positions"

    def _get_next_hint() -> str:
        """Get contextual hint for next action."""
        if not _storage.session:
            return "Use initiate_debate to start a debate."
        session = _storage.session
        if session.status == "resolved":
            return "Debate resolved. Review resolution and winner."
        if not _storage.positions:
            return "Use add_position to present initial arguments (typically pro and con)."
        if session.current_round >= session.max_rounds:
            return "Max rounds reached. Use resolve_debate to determine winner."
        # Check if there are positions without critiques
        positions_with_critiques = {c.target_position_id for c in _storage.critiques.values()}
        current_round_positions = [p for p in _storage.positions.values() if p.round_number == session.current_round]
        uncritiqued = [p for p in current_round_positions if p.position_id not in positions_with_critiques]
        if uncritiqued:
            return f"Use add_critique to challenge position [{uncritiqued[0].position_id[:8]}...]."
        return "Use add_position to respond, or resolve_debate to conclude."

    def _read_debate_state() -> str:
        """Helper function to read debate state (used by tools and internally)."""
        if not _storage.session:
            return f"{_get_status_summary()}\n\nNo active debate session.\n\nNext: {_get_next_hint()}"

        session = _storage.session
        lines: list[str] = [_get_status_summary(), "", "Debate State:"]
        lines.append("")
        lines.append(f"Topic: {session.topic}")
        lines.append(f"Type: {session.debate_type}")
        lines.append(f"Round: {session.current_round} / {session.max_rounds}")
        lines.append(f"Status: {session.status}")
        if session.resolution:
            lines.append(f"Resolution: {session.resolution}")
        if session.winner:
            lines.append(f"Winner: {session.winner}")
        lines.append("")

        # Display positions by round
        positions_by_round: dict[int, list[Position]] = {}
        for position in _storage.positions.values():
            if position.round_number not in positions_by_round:
                positions_by_round[position.round_number] = []
            positions_by_round[position.round_number].append(position)

        if positions_by_round:
            lines.append("Positions by Round:")
            for round_num in sorted(positions_by_round.keys()):
                positions = positions_by_round[round_num]
                lines.append(f"  Round {round_num}:")
                for position in positions:
                    parent_str = (
                        f" (defends [{position.parent_position_id[:8]}...])"
                        if position.parent_position_id
                        else ""
                    )
                    evidence_str = (
                        f" [Evidence: {len(position.evidence)} citations]"
                        if position.evidence
                        else ""
                    )
                    lines.append(
                        f"    [{position.position_id[:8]}...] "
                        f"{position.agent_role.upper()}{parent_str}{evidence_str}"
                    )
                    lines.append(f"      {position.content[:150]}...")
                    if position.critiques_addressed:
                        lines.append(
                            f"      Addresses critiques: {', '.join([c[:8] + '...' for c in position.critiques_addressed])}"
                        )
                lines.append("")

        # Display critiques
        if _storage.critiques:
            lines.append("Critiques:")
            critiques_by_round: dict[int, list[Critique]] = {}
            for critique in _storage.critiques.values():
                if critique.round_number not in critiques_by_round:
                    critiques_by_round[critique.round_number] = []
                    critiques_by_round[critique.round_number].append(critique)

            for round_num in sorted(critiques_by_round.keys()):
                critiques = critiques_by_round[round_num]
                lines.append(f"  Round {round_num}:")
                for critique in critiques:
                    target = _storage.positions.get(critique.target_position_id)
                    target_ref = (
                        f"[{critique.target_position_id[:8]}...]"
                        if target
                        else f"[{critique.target_position_id[:8]}...] (missing)"
                    )
                    lines.append(
                        f"    [{critique.critique_id[:8]}...] "
                        f"{critique.agent_role.upper()} critiques {target_ref}"
                    )
                    lines.append(f"      {critique.content[:150]}...")
                    if critique.specific_points:
                        lines.append("      Points:")
                        for point in critique.specific_points[:3]:  # Show first 3
                            lines.append(f"        - {point}")
                lines.append("")

        # Summary
        total_positions = len(_storage.positions)
        total_critiques = len(_storage.critiques)
        pro_positions = sum(1 for p in _storage.positions.values() if p.agent_role == "pro")
        con_positions = sum(1 for p in _storage.positions.values() if p.agent_role == "con")

        lines.append("Summary:")
        lines.append(f"  Total positions: {total_positions}")
        lines.append(f"  Total critiques: {total_critiques}")
        if pro_positions > 0:
            lines.append(f"  Pro positions: {pro_positions}")
        if con_positions > 0:
            lines.append(f"  Con positions: {con_positions}")

        lines.append("")
        lines.append(f"Next: {_get_next_hint()}")

        return "\n".join(lines)

    def _create_agent_for_role(role: str) -> Agent:
        """Create an agent instance for a specific role."""
        # Check cache first
        if role in _agent_cache:
            return _agent_cache[role]

        # Get role-specific config or use defaults
        role_config = _agent_configs.get(role, {})
        model = role_config.get("model") or _agent_model

        if not model:
            raise ValueError(
                f"No model configured for role '{role}'. "
                "Provide agent_model or agent_configs with model for each role."
            )

        # Determine which toolset to use based on role
        # Orchestration tools (orchestrate_round, initiate_debate, resolve_debate) 
        # should only be available to orchestrator, not debaters
        if role in ["pro", "con", "neutral"]:
            # Debater agents get restricted toolset (no orchestration)
            agent_toolset = debater_toolset
            default_prompt = (
                f"You are a {role} debater. Use debate tools to participate in structured debates. "
                "You can use: read_debate, propose_position, critique_position, and defend_position. "
                "Do NOT use orchestrate_round, initiate_debate, or resolve_debate - those are for the orchestrator only."
            )
        else:
            # Judge/orchestrator gets full toolset
            agent_toolset = toolset
            default_prompt = role_config.get(
                "system_prompt",
                f"You are a {role} debater. Use debate tools to participate in structured debates.",
            )

        # Create agent with appropriate toolset (shared storage!)
        agent = Agent(
            model,
            toolsets=[agent_toolset],
            system_prompt=role_config.get("system_prompt", default_prompt),
        )

        # Cache the agent
        _agent_cache[role] = agent
        return agent

    @toolset.tool(description=READ_DEBATE_DESCRIPTION)
    async def read_debate() -> str:
        """Read the current debate state."""
        start_time = time.perf_counter()
        result = _read_debate_state()
        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("read_debate", "", result, duration_ms)
        return result
    
    # Add read_debate to debater toolset
    @debater_toolset.tool(description=READ_DEBATE_DESCRIPTION)
    async def read_debate_debater() -> str:
        """Read the current debate state."""
        start_time = time.perf_counter()
        result = _read_debate_state()
        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("read_debate", "", result, duration_ms)
        return result

    @toolset.tool(description=INITIATE_DEBATE_DESCRIPTION)
    async def initiate_debate(debate: InitiateDebateItem) -> str:
        """Initiate a new debate session."""
        start_time = time.perf_counter()
        input_text = debate.model_dump_json() if _metrics else ""

        if _storage.session and _storage.session.status == "active":
            return (
                f"Debate already active: {_storage.session.topic}. "
                "Use read_debate to see current state, or resolve current debate first."
            )

        session = DebateSession(
            debate_id=str(uuid.uuid4()),
            topic=debate.topic,
            debate_type=debate.debate_type,
            max_rounds=debate.max_rounds,
            current_round=0,
            status="active",
        )
        _storage.session = session

        result = (
            f"Debate initiated: {debate.topic}\n"
            f"Type: {debate.debate_type}\n"
            f"Max rounds: {debate.max_rounds}\n"
            f"Status: active\n\n"
            "Use propose_position to present initial positions (rounds 0-1)."
        )

        if _auto_orchestrate and _agent_model:
            # Automatically start debate with agent orchestration
            try:
                orchestration_result = await _orchestrate_initial_positions(session)
                result += f"\n\nAuto-orchestration started:\n{orchestration_result}"
            except Exception as e:
                result += f"\n\nAuto-orchestration failed: {e}"

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("initiate_debate", input_text, result, duration_ms)

        return result

    async def _orchestrate_initial_positions(session: DebateSession) -> str:
        """Orchestrate agents to propose initial positions."""
        results: list[str] = []

        if session.debate_type == "binary":
            # Create pro and con agents
            pro_agent = _create_agent_for_role("pro")
            con_agent = _create_agent_for_role("con")

            # Get their initial positions
            pro_prompt = (
                f"Debate topic: {session.topic}\n\n"
                "You are arguing FOR this position. "
                "Use propose_position with agent_role='pro' to present your initial argument. "
                "Make it clear, well-reasoned, and persuasive."
            )
            con_prompt = (
                f"Debate topic: {session.topic}\n\n"
                "You are arguing AGAINST this position. "
                "Use propose_position with agent_role='con' to present your initial argument. "
                "Make it clear, well-reasoned, and critical."
            )

            pro_result = await pro_agent.run(pro_prompt)
            con_result = await con_agent.run(con_prompt)

            results.append(f"Pro position proposed: {str(pro_result)[:100]}...")
            results.append(f"Con position proposed: {str(con_result)[:100]}...")

        return "\n".join(results)

    @toolset.tool(description=PROPOSE_POSITION_DESCRIPTION)
    @debater_toolset.tool(description=PROPOSE_POSITION_DESCRIPTION)
    async def propose_position(position: ProposePositionItem) -> str:
        """Propose an initial position in the debate."""
        start_time = time.perf_counter()
        input_text = position.model_dump_json() if _metrics else ""

        session = _storage.session
        if not session:
            return "No active debate. Use initiate_debate first."

        if session.status == "resolved":
            return (
                f"Debate is already resolved: {session.resolution}\n"
                "Cannot propose new positions. The debate is complete."
            )
        
        if session.status != "active":
            return f"Debate is {session.status}. Cannot propose positions."

        # Validate round (positions typically in rounds 0-1)
        if session.current_round > 1:
            return (
                f"Round {session.current_round} is too late for initial positions. "
                "Use defend_position to strengthen existing positions instead."
            )

        # Validate debate type
        if session.debate_type == "binary" and position.agent_role not in ["pro", "con"]:
            return (
                f"Binary debates require 'pro' or 'con' roles, not '{position.agent_role}'. "
                "Use 'pro' to argue for, 'con' to argue against."
            )

        position_id = str(uuid.uuid4())
        new_position = Position(
            position_id=position_id,
            agent_role=position.agent_role,
            round_number=session.current_round,
            content=position.content,
            evidence=position.evidence,
            critiques_addressed=[],
            parent_position_id=None,
        )

        _storage.positions = new_position

        result = (
            f"Position [{position_id[:8]}...] proposed by {position.agent_role.upper()} "
            f"in round {session.current_round}"
        )

        if _auto_orchestrate:
            # Trigger next agent's turn if applicable
            try:
                await _orchestrate_next_turn()
            except Exception:
                pass  # Don't fail if orchestration fails

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("propose_position", input_text, result, duration_ms)

        return result

    @toolset.tool(description=CRITIQUE_POSITION_DESCRIPTION)
    @debater_toolset.tool(description=CRITIQUE_POSITION_DESCRIPTION)
    async def critique_position(critique: CritiquePositionItem) -> str:
        """Critique an opposing position."""
        start_time = time.perf_counter()
        input_text = critique.model_dump_json() if _metrics else ""

        session = _storage.session
        if not session:
            return "No active debate. Use initiate_debate first."

        if session.status == "resolved":
            return (
                f"Debate is already resolved: {session.resolution}\n"
                "Cannot critique positions. The debate is complete."
            )
        
        if session.status != "active":
            return f"Debate is {session.status}. Cannot critique positions."

        # Validate target exists
        target = _storage.positions.get(critique.target_position_id)
        if not target:
            return (
                f"Position '{critique.target_position_id}' not found. "
                "Call read_debate to see available positions."
            )

        # Validate opposing role
        if session.debate_type == "binary":
            if critique.agent_role == target.agent_role:
                return (
                    f"Cannot critique your own position. "
                    f"You are {critique.agent_role}, target is {target.agent_role}. "
                    "Critique opposing positions only."
                )

        critique_id = str(uuid.uuid4())
        new_critique = Critique(
            critique_id=critique_id,
            target_position_id=critique.target_position_id,
            agent_role=critique.agent_role,
            round_number=session.current_round,
            content=critique.content,
            specific_points=critique.specific_points,
        )

        _storage.critiques = new_critique

        result = (
            f"Critique [{critique_id[:8]}...] created by {critique.agent_role.upper()} "
            f"targeting position [{critique.target_position_id[:8]}...] "
            f"in round {session.current_round}"
        )

        if _auto_orchestrate:
            try:
                # Convert CritiquePositionItem to Critique for orchestration
                critique_obj = new_critique
                await _orchestrate_response(critique_obj)
            except Exception:
                pass

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("critique_position", input_text, result, duration_ms)

        return result

    @toolset.tool(description=DEFEND_POSITION_DESCRIPTION)
    @debater_toolset.tool(description=DEFEND_POSITION_DESCRIPTION)
    async def defend_position(defense: DefendPositionItem) -> str:
        """Defend and strengthen a position against critiques."""
        start_time = time.perf_counter()
        input_text = defense.model_dump_json() if _metrics else ""

        session = _storage.session
        if not session:
            return "No active debate. Use initiate_debate first."

        if session.status == "resolved":
            return (
                f"Debate is already resolved: {session.resolution}\n"
                "Cannot defend positions. The debate is complete."
            )
        
        if session.status != "active":
            return f"Debate is {session.status}. Cannot defend positions."

        # Validate position exists
        original = _storage.positions.get(defense.position_id)
        if not original:
            return (
                f"Position '{defense.position_id}' not found. "
                "Call read_debate to see available positions."
            )

        # Validate role matches
        if defense.agent_role != original.agent_role:
            return (
                f"Role mismatch. Position is {original.agent_role}, "
                f"but defense is from {defense.agent_role}."
            )

        # Validate critiques exist (if any are provided)
        if defense.critiques_addressed:
            for critique_id in defense.critiques_addressed:
                if critique_id not in _storage.critiques:
                    return (
                        f"Critique '{critique_id}' not found. "
                        "Call read_debate to see available critiques."
                    )

        # Create new position (defense) as child of original
        position_id = str(uuid.uuid4())
        new_position = Position(
            position_id=position_id,
            agent_role=defense.agent_role,
            round_number=session.current_round + 1,
            content=defense.content,
            evidence=defense.evidence,
            critiques_addressed=defense.critiques_addressed,
            parent_position_id=defense.position_id,
        )

        _storage.positions = new_position

        # Advance round
        session.current_round = new_position.round_number
        if session.current_round >= session.max_rounds:
            session.status = "completed"

        critiques_str = (
            f"addressing {len(defense.critiques_addressed)} critique(s)"
            if defense.critiques_addressed
            else "strengthening the position"
        )
        result = (
            f"Position [{position_id[:8]}...] defended by {defense.agent_role.upper()} "
            f"in round {new_position.round_number}, {critiques_str}"
        )

        if session.status == "completed":
            result += "\n\nDebate reached max rounds. Consider resolving the debate."

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("defend_position", input_text, result, duration_ms)

        return result

    @toolset.tool(description=ORCHESTRATE_ROUND_DESCRIPTION)
    async def orchestrate_round(orchestration: OrchestrateRoundItem) -> str:
        """Manually orchestrate a debate round."""
        start_time = time.perf_counter()
        input_text = orchestration.model_dump_json() if _metrics else ""

        session = _storage.session
        if not session:
            return "No active debate. Use initiate_debate first."

        if session.status == "resolved":
            return (
                f"Debate is already resolved: {session.resolution}\n"
                "Cannot orchestrate more rounds. The debate is complete."
            )
        
        if session.status != "active":
            return f"Debate is {session.status}. Cannot orchestrate."

        if not _agent_model:
            return (
                "No agent_model configured. Provide agent_model or agent_configs "
                "to enable orchestration."
            )

        round_num = orchestration.round_number
        if round_num <= session.current_round:
            return (
                f"Round {round_num} already completed (current: {session.current_round}). "
                "Orchestrate a future round."
            )

        results: list[str] = []

        if session.debate_type == "binary":
            # Create agents
            pro_agent = _create_agent_for_role("pro")
            con_agent = _create_agent_for_role("con")

            # Get current debate state
            debate_state = _read_debate_state()

            # Pro agent critiques and defends
            pro_prompt = (
                f"{debate_state}\n\n"
                f"You are the PRO debater in round {round_num}. "
                "Review the debate and use critique_position to critique the CON position, "
                "then use defend_position to strengthen your own position addressing any critiques."
            )
            pro_result = await pro_agent.run(pro_prompt)
            results.append(f"Pro round {round_num}: {str(pro_result)[:200]}...")

            # Con agent critiques and defends
            con_prompt = (
                f"{debate_state}\n\n"
                f"You are the CON debater in round {round_num}. "
                "Review the debate and use critique_position to critique the PRO position, "
                "then use defend_position to strengthen your own position addressing any critiques."
            )
            con_result = await con_agent.run(con_prompt)
            results.append(f"Con round {round_num}: {str(con_result)[:200]}...")

            # Update round
            session.current_round = round_num
            if round_num >= session.max_rounds:
                session.status = "completed"
                results.append("\nDebate reached max rounds. Consider resolving.")

        result = "\n".join(results)

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("orchestrate_round", input_text, result, duration_ms)

        return result

    @toolset.tool(description=RESOLVE_DEBATE_DESCRIPTION)
    async def resolve_debate(resolution: ResolveDebateItem) -> str:
        """Resolve the debate with judgment or synthesis."""
        start_time = time.perf_counter()
        input_text = resolution.model_dump_json() if _metrics else ""
        nonlocal _judge_evaluating
        
        session = _storage.session
        if not session:
            return "No active debate to resolve."

        if session.status == "resolved":
            return (
                f"Debate already resolved: {session.resolution}\n"
                f"Winner: {session.winner or 'None'}\n"
                "The debate cannot be resolved again."
            )

        # Validate debate is ready for resolution
        if session.status != "active" and session.status != "completed":
            return (
                f"Debate status is '{session.status}'. "
                "Can only resolve debates that are 'active' or 'completed'."
            )

        # Validate winner for binary debates
        if session.debate_type == "binary" and resolution.resolution_type in ["judge", "vote"]:
            if resolution.winner and resolution.winner not in ["pro", "con"]:
                return (
                    f"Invalid winner '{resolution.winner}' for binary debate. "
                    "Winner must be 'pro' or 'con'."
                )

        if resolution.resolution_type == "judge":
            # Prevent recursive judge calls
            if _judge_evaluating:
                return (
                    "Judge evaluation already in progress. "
                    "Provide resolution_content directly instead of calling judge agent again."
                )
            
            # Optionally create judge agent if configured and resolution_content is not provided
            if (
                _agent_model
                and ("judge" in _agent_configs or {})
                and not resolution.resolution_content.strip()
            ):
                _judge_evaluating = True
                try:
                    judge_agent = _create_agent_for_role("judge")
                    debate_state = _read_debate_state()

                    judge_prompt = (
                        f"{debate_state}\n\n"
                        "You are the judge. Evaluate both positions and critiques carefully. "
                        "IMPORTANT: You must provide your final judgment by calling resolve_debate ONCE with:\n"
                        "- resolution_type='judge'\n"
                        "- resolution_content: Your detailed evaluation and reasoning (2-3 paragraphs explaining which position is stronger and why)\n"
                        "- winner: Either 'pro' or 'con' based on which position is stronger\n\n"
                        "CRITICAL: Call resolve_debate exactly ONCE with your complete judgment. "
                        "Do NOT call it multiple times or recursively. "
                        "After calling resolve_debate, STOP - the debate will be resolved."
                    )

                    judge_result = await judge_agent.run(judge_prompt)
                    # The judge agent should have called resolve_debate with the resolution
                    # Check if it was resolved
                    if _storage.session and _storage.session.status == "resolved":
                        _judge_evaluating = False
                        return (
                            f"✅ Judge evaluation completed.\n"
                            f"Resolution: {_storage.session.resolution}\n"
                            f"Winner: {_storage.session.winner or 'None'}"
                        )
                    else:
                        # Judge didn't resolve, return their response for manual resolution
                        _judge_evaluating = False
                        return (
                            f"⚠️ Judge provided evaluation but did not call resolve_debate.\n"
                            f"Judge response: {str(judge_result)[:300]}...\n\n"
                            "Please call resolve_debate manually with resolution_content and winner."
                        )
                except Exception as e:
                    _judge_evaluating = False
                    return (
                        f"Judge agent encountered an error: {e}\n"
                        "Please resolve the debate manually using resolve_debate with resolution_content and winner."
                    )
                finally:
                    _judge_evaluating = False

        # Validate resolution content is provided
        if not resolution.resolution_content.strip():
            return (
                "resolution_content is required. "
                "Provide your evaluation, reasoning, or synthesis in resolution_content."
            )

        # Update session - FINAL RESOLUTION
        session.status = "resolved"
        session.resolution = resolution.resolution_content
        session.winner = resolution.winner

        result = f"✅ Debate resolved ({resolution.resolution_type}):\n{resolution.resolution_content}"
        if resolution.winner:
            result += f"\n🏆 Winner: {resolution.winner.upper()}"
        if resolution.synthesis_elements:
            result += f"\n📋 Synthesis elements: {', '.join(resolution.synthesis_elements)}"

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("resolve_debate", input_text, result, duration_ms)

        return result

    @toolset.tool(description=CREATE_SUB_DEBATE_DESCRIPTION)
    async def create_sub_debate(sub_debate: CreateSubDebateItem) -> str:
        """Create a nested debate on a contested point."""
        start_time = time.perf_counter()
        input_text = sub_debate.model_dump_json() if _metrics else ""

        session = _storage.session
        if not session:
            return "No active debate. Use initiate_debate first."

        # Validate parent position exists
        parent = _storage.positions.get(sub_debate.parent_position_id)
        if not parent:
            return (
                f"Position '{sub_debate.parent_position_id}' not found. "
                "Call read_debate to see available positions."
            )

        # Create sub-debate session (simplified - would need separate storage in full impl)
        sub_session = DebateSession(
            debate_id=str(uuid.uuid4()),
            topic=sub_debate.sub_topic,
            debate_type="binary",  # Sub-debates are typically binary
            max_rounds=sub_debate.max_rounds,
            current_round=0,
            status="active",
            parent_debate_id=session.debate_id,
            parent_position_id=sub_debate.parent_position_id,
        )

        result = (
            f"Sub-debate created: {sub_debate.sub_topic}\n"
            f"Parent position: [{sub_debate.parent_position_id[:8]}...]\n"
            f"Sub-debate ID: {sub_session.debate_id}\n"
            "Note: Sub-debates require separate storage in full implementation."
        )

        if _metrics is not None:
            duration_ms = (time.perf_counter() - start_time) * 1000
            _metrics.record_invocation("create_sub_debate", input_text, result, duration_ms)

        return result

    async def _orchestrate_next_turn() -> None:
        """Internal helper for auto-orchestration."""
        # This would trigger the next agent's turn based on debate state
        # Simplified implementation
        pass

    async def _orchestrate_response(critique: Critique) -> None:
        """Internal helper for auto-orchestration after critique."""
        # This would trigger the critiqued agent's response
        # Simplified implementation
        pass

    return toolset


def get_debate_system_prompt() -> str:
    """Get the system prompt for debate-based reasoning.

    Returns:
        System prompt string that can be used with pydantic-ai agents.
    """
    return DEBATE_SYSTEM_PROMPT


def create_debate_toolset_agent(model: str = "openrouter:x-ai/grok-4.1-fast") -> Agent:
    """Create a Pydantic-ai agent with the debate toolset.

    Args:
        model: The model to use for the agent.

    Returns:
        Pydantic-ai agent with the debate toolset.
    """
    storage = DebateStorage()
    toolset = create_debate_toolset(storage=storage)
    agent = Agent(
        model,
        system_prompt="""
        You are a debate agent. You have access to tools for managing structured debates:
        - `read_debate`: Read the current debate state
        - `initiate_debate`: Start a new debate session
        - `propose_position`: Propose your initial position
        - `critique_position`: Critique an opposing position
        - `defend_position`: Defend and strengthen your position
        - `orchestrate_round`: Orchestrate a debate round
        - `resolve_debate`: Resolve the debate with judgment or synthesis

        **IMPORTANT**: Use these tools to participate in structured debates with multiple agents.
        """,
        toolsets=[toolset]
    )

    @agent.instructions
    async def add_prompt() -> str:
        """Add the debate system prompt."""
        return get_debate_system_prompt()

    return agent

