"""Debate toolset for pydantic-ai agents.

Provides structured debate capabilities for AI agents through multi-agent argumentation.
Compatible with any pydantic-ai agent - no specific deps required.

Example:
    ```python
    from pydantic_ai import Agent
    from pydantic_ai_debate import create_debate_toolset, DebateStorage

    # Simple usage
    agent = Agent("openai:gpt-4", toolsets=[create_debate_toolset()])
    result = await agent.run("Debate: Should we adopt microservices?")

    # With multi-agent orchestration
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
    print(storage.session)  # Access debate state directly
    ```
"""

from pydantic_ai_debate.storage import DebateStorage, DebateStorageProtocol
from pydantic_ai_debate.toolset import (
    CREATE_SUB_DEBATE_DESCRIPTION,
    CRITIQUE_POSITION_DESCRIPTION,
    DEBATE_SYSTEM_PROMPT,
    DEBATE_TOOL_DESCRIPTION,
    DEFEND_POSITION_DESCRIPTION,
    INITIATE_DEBATE_DESCRIPTION,
    ORCHESTRATE_ROUND_DESCRIPTION,
    PROPOSE_POSITION_DESCRIPTION,
    READ_DEBATE_DESCRIPTION,
    RESOLVE_DEBATE_DESCRIPTION,
    create_debate_toolset,
    get_debate_system_prompt,
)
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

__all__ = [
    # Main factory
    "create_debate_toolset",
    "get_debate_system_prompt",
    # Types
    "Position",
    "Critique",
    "DebateSession",
    "ProposePositionItem",
    "CritiquePositionItem",
    "DefendPositionItem",
    "ResolveDebateItem",
    "InitiateDebateItem",
    "OrchestrateRoundItem",
    "CreateSubDebateItem",
    # Storage
    "DebateStorage",
    "DebateStorageProtocol",
    # Constants (for customization)
    "DEBATE_TOOL_DESCRIPTION",
    "DEBATE_SYSTEM_PROMPT",
    "READ_DEBATE_DESCRIPTION",
    "INITIATE_DEBATE_DESCRIPTION",
    "PROPOSE_POSITION_DESCRIPTION",
    "CRITIQUE_POSITION_DESCRIPTION",
    "DEFEND_POSITION_DESCRIPTION",
    "ORCHESTRATE_ROUND_DESCRIPTION",
    "RESOLVE_DEBATE_DESCRIPTION",
    "CREATE_SUB_DEBATE_DESCRIPTION",
]

__version__ = "0.1.0"

