"""Run evaluations for reflection and self-ask toolsets only."""

import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Add toolsets directory to path
toolsets_dir = project_root / "poc" / "toolsets"
sys.path.insert(0, str(toolsets_dir))

load_dotenv()

from poc.evals.config import EvaluationConfig, default_config
from poc.evals.categories.reflection.compare_reflection import (
    compare_reflection_and_self_ask,
)


async def main():
    """Run evaluations for reflection and self-ask toolsets."""
    print("Running evaluations for reflection and self-ask toolsets...")
    print("=" * 60)
    
    config = default_config
    config.setup_environment()
    
    results = await compare_reflection_and_self_ask(config)
    
    # Print summary
    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    
    summary = results["summary"]
    print(f"\nTotal cases: {summary.get('total', 0)}")
    print(f"Errors: {summary.get('errors', 0)}")
    print(f"Success rate: {summary.get('success_rate', 0):.2%}")
    
    print("\nBy toolset:")
    for toolset_name, toolset_data in results["by_toolset"].items():
        print(f"\n  {toolset_name}:")
        
        if "error" in toolset_data:
            print(f"    Error: {toolset_data['error']}")
            continue
        
        print(f"    Cases: {toolset_data.get('num_cases', 0)}")
        print(f"    Passed: {toolset_data.get('passed', 0)}")
        print(f"    Failed: {toolset_data.get('failed', 0)}")
        
        avg_time = toolset_data.get("avg_execution_time", 0.0)
        total_tokens = toolset_data.get("total_tokens", 0)
        
        if avg_time > 0:
            print(f"    Avg duration: {avg_time:.2f}s")
        if total_tokens > 0:
            print(f"    Total tokens: {total_tokens}")
    
    print("\n" + "=" * 60)
    print("Evaluation complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
