"""Evaluation for Debate toolset using pydantic-evals Dataset API."""

from typing import Any, Callable

from pydantic_ai.toolsets import FunctionToolset
from pydantic_evals import Case, Dataset

from poc.evals.base import AgentRunner
from poc.evals.config import EvaluationConfig
from poc.evals.datasets.multi_agent_cases import MULTI_AGENT_CASES

try:
    from pydantic_ai_debate import DebateStorage, create_debate_toolset
    from pydantic_ai_debate.toolset import DEBATE_SYSTEM_PROMPT
except ImportError:
    raise ImportError(
        "pydantic_ai_debate not found. Install it or check imports."
    )


def create_debate_task_function(
    config: EvaluationConfig,
) -> Callable[[dict[str, Any]], str]:
    """Create a task function for Debate toolset evaluation."""
    runner = AgentRunner(config)

    def debate_task(inputs: dict[str, Any]) -> str:
        """Task function for pydantic-evals."""
        import asyncio

        prompt = inputs.get("prompt", "")
        if not prompt:
            return ""

        storage = DebateStorage()

        def toolset_factory() -> FunctionToolset[Any]:
            return create_debate_toolset(storage=storage)

        async def run_agent():
            run_result = await runner.run_agent(
                toolset_factory=toolset_factory,
                prompt=prompt,
                storage=storage,
                system_prompt=DEBATE_SYSTEM_PROMPT,
            )

            if run_result.error:
                raise RuntimeError(f"Agent execution failed: {run_result.error}")

            return run_result.output

        return asyncio.run(run_agent())

    return debate_task


def create_debate_dataset(config: EvaluationConfig) -> tuple[Dataset, Callable]:
    """Create a pydantic-evals Dataset for Debate toolset."""
    debate_task = create_debate_task_function(config)

    pydantic_cases = []
    for case in MULTI_AGENT_CASES:
        pydantic_cases.append(
            Case(
                name=case.name,
                inputs={"prompt": case.prompt},
                metadata={
                    "difficulty": case.difficulty,
                    "expected_tools": case.expected_tools or [],
                    "expected_storage_keys": case.expected_storage_keys or [],
                    "min_storage_items": case.min_storage_items,
                },
            )
        )

    dataset = Dataset(
        name="debate_toolset_evaluation",
        cases=pydantic_cases,
        evaluators=[],
    )

    return dataset, debate_task


async def evaluate_debate_toolset(config: EvaluationConfig):
    """Evaluate Debate toolset using pydantic-evals.

    This creates an Experiment that will show up in Logfire.

    Args:
        config: Evaluation configuration.

    Returns:
        EvaluationReport from pydantic-evals.
    """
    dataset, debate_task = create_debate_dataset(config)
    # The experiment name comes from the function name (debate_task)
    report = await dataset.evaluate(debate_task)
    return report

