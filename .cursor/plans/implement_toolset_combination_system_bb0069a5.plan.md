---
name: Implement Toolset Combination System
overview: Implement a comprehensive system for combining multiple toolsets together, including a meta-orchestrator toolset, workflow templates, cross-toolset linking, unified state management, and comprehensive README documentation.
todos:
  - id: meta-orchestrator-types
    content: Create meta-orchestrator types.py with WorkflowState, ToolsetTransition, WorkflowTemplate, CrossToolsetLink
    status: pending
  - id: meta-orchestrator-storage
    content: Create meta-orchestrator storage.py with MetaOrchestratorStorage and WorkflowRegistry
    status: pending
  - id: meta-orchestrator-toolset
    content: Create meta-orchestrator toolset.py with read_unified_state, suggest_toolset_transition, start_workflow, link_toolset_outputs
    status: pending
  - id: workflow-templates
    content: Create workflow_templates.py with 4 predefined templates (Research Assistant, Creative Problem Solver, Strategic Decision Maker, Code Architect)
    status: pending
  - id: linking-infrastructure
    content: Create _shared/linking.py with LinkManager for cross-toolset references
    status: pending
  - id: update-storage-classes
    content: Add link tracking to existing storage classes (optional links and linked_from fields)
    status: pending
  - id: update-cot-toolset-names
    content: Update chain_of_thought_reasoning/toolset.py to use cot_ prefix for all function names
    status: pending
  - id: update-tot-toolset-names
    content: Update tree_of_thought_reasoning/toolset.py to use tot_ prefix for all function names
    status: pending
  - id: update-got-toolset-names
    content: Update graph_of_thought_reasoning/toolset.py to use got_ prefix for all function names
    status: pending
  - id: update-mcts-toolset-names
    content: Update monte_carlo_reasoning/toolset.py to use mcts_ prefix for all function names
    status: pending
  - id: update-beam-toolset-names
    content: Update beam_search_reasoning/toolset.py to use beam_ prefix for all function names
    status: pending
  - id: update-reflection-toolset-names
    content: Update reflection/toolset.py to use reflection_ prefix for all function names
    status: pending
  - id: update-self-refine-toolset-names
    content: Update self_refine/toolset.py to use self_refine_ prefix for all function names
    status: pending
  - id: update-self-ask-toolset-names
    content: Update self_ask/toolset.py to use self_ask_ prefix for all function names
    status: pending
  - id: update-persona-toolset-names
    content: Update multi_persona_analysis/toolset.py to use persona_ prefix for all function names
    status: pending
  - id: update-persona-debate-toolset-names
    content: Update multi_persona_debate/toolset.py to use persona_debate_ prefix for all function names
    status: pending
  - id: update-search-toolset-names
    content: Update search/toolset.py to use search_ prefix for all function names
    status: pending
  - id: update-todo-toolset-names
    content: Update to_do/toolset.py to use todo_ prefix for all function names
    status: pending
  - id: update-all-system-prompts
    content: Update all system prompts in toolset.py files to reference prefixed function names
    status: pending
  - id: update-all-tool-descriptions
    content: Update all tool descriptions to use prefixed names in examples
    status: pending
  - id: update-all-eval-files
    content: Update all *_eval.py files to expect and use prefixed function names
    status: pending
  - id: update-compare-functions
    content: Update compare_*.py files to handle prefixed names correctly
    status: pending
  - id: combination-helpers
    content: Create meta_orchestrator/helpers.py with create_combined_toolset and register_toolsets_with_orchestrator
    status: pending
  - id: update-init-exports
    content: Update __init__.py to export meta-orchestrator components and workflow templates
    status: pending
  - id: readme-combination-section
    content: Add Combining Toolsets section to README.md with overview, function collisions, and workflow templates
    status: pending
  - id: readme-examples
    content: Add combination examples to README.md showing each workflow template in action
    status: pending
  - id: readme-meta-orchestrator
    content: Add meta-orchestrator documentation to README.md with usage guide
    status: pending
  - id: example-research-assistant
    content: Create examples/combinations/research_assistant_example.py
    status: pending
  - id: example-creative-solver
    content: Create examples/combinations/creative_problem_solver_example.py
    status: pending
  - id: example-strategic-decision
    content: Create examples/combinations/strategic_decision_maker_example.py
    status: pending
  - id: example-code-architect
    content: Create examples/combinations/code_architect_example.py
    status: pending
  - id: create-combination-eval-infrastructure
    content: Create evals/categories/combinations/ directory with __init__.py and compare_combinations.py
    status: pending
  - id: create-research-assistant-eval
    content: Create evals/categories/combinations/research_assistant_eval.py with task function and dataset creation
    status: pending
  - id: create-creative-solver-eval
    content: Create evals/categories/combinations/creative_problem_solver_eval.py with task function and dataset creation
    status: pending
  - id: create-strategic-decision-eval
    content: Create evals/categories/combinations/strategic_decision_maker_eval.py with task function and dataset creation
    status: pending
  - id: create-code-architect-eval
    content: Create evals/categories/combinations/code_architect_eval.py with task function and dataset creation
    status: pending
  - id: create-combination-test-dataset
    content: Create evals/datasets/combination_cases.py with test cases for all 4 workflow templates (20-28 total cases)
    status: pending
  - id: update-run-evals-combinations
    content: Update run_evals.py to add run_combinations function and add combinations to category choices
    status: pending
  - id: update-datasets-init
    content: Update evals/datasets/__init__.py to export COMBINATION_CASES
    status: pending
---

# Implement Toolset Combination System

This plan implements a comprehensive system for combining multiple toolsets together, addressing function name collisions, workflow orchestration, and cross-toolset integration.

## Architecture Overview

The implementation will add:

1. **Meta-Orchestrator Toolset** - Suggests toolset transitions and tracks workflows
2. **Workflow Templates** - Predefined combinations for common patterns
3. **Cross-Toolset Linking** - Link outputs between toolsets
4. **Unified State Management** - Single read function across all toolsets
5. **Toolset Aliasing** - Namespace functions to avoid collisions
6. **README Updates** - Comprehensive combination documentation

## Implementation Steps

### Phase 1: Core Infrastructure

#### 1.1 Create Meta-Orchestrator Toolset

**File**: `pydantic_ai_toolsets/toolsets/meta_orchestrator/`

- **`types.py`**: Define types for workflow tracking, toolset registry, transition suggestions
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `WorkflowState` - tracks active toolsets and their states
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `ToolsetTransition` - suggests when to switch toolsets
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `WorkflowTemplate` - predefined workflow patterns
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `CrossToolsetLink` - links between toolset outputs

- **`storage.py`**: Unified storage for orchestrator state
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `MetaOrchestratorStorage` - tracks active toolsets, workflows, links
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `WorkflowRegistry` - stores workflow templates
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - Methods: `register_toolset()`, `track_transition()`, `create_link()`, `get_unified_state()`

- **`toolset.py`**: Main orchestrator toolset
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `read_unified_state()` - shows state across all active toolsets
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `suggest_toolset_transition()` - recommends next toolset based on current state
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `start_workflow()` - initialize a workflow template
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `link_toolset_outputs()` - create cross-toolset links
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `get_workflow_status()` - show current workflow progress

#### 1.2 Create Workflow Templates Module

**File**: `pydantic_ai_toolsets/toolsets/meta_orchestrator/workflow_templates.py`

Define 4 workflow templates:

- **Research Assistant**: Search → Self-Ask → Reflection → Todo
- **Creative Problem Solver**: Multi-Persona Analysis → Graph of Thoughts → Reflection
- **Strategic Decision Maker**: Multi-Persona Debate → MCTS → Reflection
- **Code Architect**: Self-Ask → Tree of Thoughts → Reflection → Todo

Each template includes:

- Toolset sequence
- Transition conditions
- Expected outputs at each stage
- Handoff instructions

### Phase 2: Cross-Toolset Linking

#### 2.1 Create Linking Infrastructure

**File**: `pydantic_ai_toolsets/toolsets/_shared/linking.py`

- `LinkManager` class to manage cross-toolset references
- Methods:
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `create_link(source_toolset, source_id, target_toolset, target_id, link_type)`
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `get_links(toolset_id, item_id)` - get all links for an item
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - `resolve_link(link_id)` - get linked item content

- Link types: `refines`, `explores`, `synthesizes`, `references`

#### 2.2 Update Storage Classes

Add optional link tracking to existing storage classes:

- Add `links: dict[str, list[str]]` to track outgoing links
- Add `linked_from: list[str]` to track incoming links
- Update storage protocols to include link methods

### Phase 3: Function Name Namespacing (BREAKING CHANGE)

#### 3.1 Update All Toolset Creation Functions

**Files**: All `toolset.py` files in each toolset directory

Update ALL `create_*_toolset()` functions to ALWAYS use prefixed function names:

- **Chain of Thought**: `read_thoughts` → `cot_read_thoughts`, `write_thoughts` → `cot_write_thoughts`
- **Tree of Thoughts**: `read_tree` → `tot_read_tree`, `create_node` → `tot_create_node`, `evaluate_branch` → `tot_evaluate_branch`, `prune_branch` → `tot_prune_branch`, `merge_insights` → `tot_merge_insights`
- **Graph of Thoughts**: `read_graph` → `got_read_graph`, `create_node` → `got_create_node`, `create_edge` → `got_create_edge`, `aggregate_nodes` → `got_aggregate_nodes`, `refine_node` → `got_refine_node`, `evaluate_node` → `got_evaluate_node`, `prune_node` → `got_prune_node`, `find_path` → `got_find_path`
- **Monte Carlo**: `read_mcts` → `mcts_read_mcts`, `select_node` → `mcts_select_node`, `expand_node` → `mcts_expand_node`, `simulate` → `mcts_simulate`, `backpropagate` → `mcts_backpropagate`, `get_best_action` → `mcts_get_best_action`
- **Beam Search**: `read_beam` → `beam_read_beam`, `create_candidate` → `beam_create_candidate`, `expand_candidate` → `beam_expand_candidate`, `score_candidate` → `beam_score_candidate`, `prune_beam` → `beam_prune_beam`, `get_best_path` → `beam_get_best_path`
- **Reflection**: `read_reflection` → `reflection_read_reflection`, `create_output` → `reflection_create_output`, `critique_output` → `reflection_critique_output`, `refine_output` → `reflection_refine_output`, `get_best_output` → `reflection_get_best_output`
- **Self-Refine**: `read_refinement_state` → `self_refine_read_refinement_state`, `generate_output` → `self_refine_generate_output`, `provide_feedback` → `self_refine_provide_feedback`, `refine_output` → `self_refine_refine_output`, `get_best_output` → `self_refine_get_best_output`
- **Self-Ask**: `read_self_ask_state` → `self_ask_read_self_ask_state`, `ask_main_question` → `self_ask_ask_main_question`, `ask_sub_question` → `self_ask_ask_sub_question`, `answer_question` → `self_ask_answer_question`, `compose_final_answer` → `self_ask_compose_final_answer`, `get_final_answer` → `self_ask_get_final_answer`
- **Multi-Persona Analysis**: `read_personas` → `persona_read_personas`, `initiate_persona_session` → `persona_initiate_persona_session`, `create_persona` → `persona_create_persona`, `add_persona_response` → `persona_add_persona_response`, `synthesize` → `persona_synthesize`
- **Multi-Persona Debate**: `read_persona_debate` → `persona_debate_read_persona_debate`, `initiate_persona_debate` → `persona_debate_initiate_persona_debate`, `create_persona` → `persona_debate_create_persona`, `propose_position` → `persona_debate_propose_position`, `critique_position` → `persona_debate_critique_position`, `agree_with_position` → `persona_debate_agree_with_position`, `defend_position` → `persona_debate_defend_position`, `orchestrate_round` → `persona_debate_orchestrate_round`, `resolve_debate` → `persona_debate_resolve_debate`
- **Search**: `search_web` → `search_search_web`, `extract_web_content` → `search_extract_web_content`
- **Todo**: `read_todos` → `todo_read_todos`, `write_todos` → `todo_write_todos`

#### 3.2 Update System Prompts

Update all system prompts in each toolset to reference the new prefixed function names.

#### 3.3 Update Tool Descriptions

Update all tool descriptions to use prefixed names in examples and instructions.

### Phase 4: Unified State Management

#### 4.1 Implement Unified Read Function

**File**: `pydantic_ai_toolsets/toolsets/meta_orchestrator/toolset.py` (continued)

- `read_unified_state()` implementation:
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - Iterate through all registered toolsets
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - Call their respective `read_*` functions
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - Aggregate results into structured format
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - Show cross-toolset links
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                - Display workflow progress

- Format:
  ```
  Unified State:
  ==============
  
  Active Toolsets: [list]
  
  [Toolset 1 State]
  [Toolset 2 State]
  ...
  
  Cross-Toolset Links:
 - [source] → [target] (type)
  
  Workflow Progress: [current stage]
  ```


### Phase 5: Workflow Template Implementation

#### 5.1 Research Assistant Template

**File**: `pydantic_ai_toolsets/toolsets/meta_orchestrator/workflow_templates.py`

```python
RESEARCH_ASSISTANT = WorkflowTemplate(
    name="research_assistant",
    toolsets=["search", "self_ask", "reflection", "todo"],
    stages=[
        Stage("research", "search", transition_condition="has_search_results"),
        Stage("decompose", "self_ask", transition_condition="has_final_answer"),
        Stage("refine", "reflection", transition_condition="has_best_output"),
        Stage("track", "todo", transition_condition="always"),
    ],
    handoff_instructions={
        "search→self_ask": "Use search results to formulate main question",
        "self_ask→reflection": "Use final answer as initial output for refinement",
        "reflection→todo": "Track refined output as completed task",
    }
)
```

#### 5.2 Other Templates

Implement similar structures for:

- Creative Problem Solver
- Strategic Decision Maker  
- Code Architect

### Phase 6: Integration Points

#### 6.1 Update Existing Toolsets

Add optional integration hooks to existing toolsets:

- Add `get_state_summary()` method to each storage class
- Add `get_outputs_for_linking()` method to return linkable items
- Update toolset creation to register with orchestrator if available

#### 6.2 Create Combination Helper Functions

**File**: `pydantic_ai_toolsets/toolsets/meta_orchestrator/helpers.py`

- `create_combined_toolset(toolsets, workflow_template=None)` - creates combined toolset
- `register_toolsets_with_orchestrator(toolsets, orchestrator)` - auto-registration
- `create_workflow_agent(template_name, model)` - convenience function

### Phase 7: README Updates

#### 7.1 Add Combination Section

**File**: `README.md`

Add new section after "Utility Toolsets":

```markdown
## Combining Toolsets

### Overview

Toolsets can be combined to create powerful multi-stage reasoning workflows. This section covers:
- How to combine multiple toolsets
- Workflow templates for common patterns
- Cross-toolset linking
- Unified state management

### Function Name Collisions

When combining toolsets, some functions may have similar names (e.g., `create_node` in Tree, Graph, and MCTS). Solutions:
- Use toolset aliasing (adds prefixes)
- Use workflow templates (handles transitions)
- Use meta-orchestrator (manages conflicts)

### Workflow Templates

#### Research Assistant
Search → Self-Ask → Reflection → Todo

Perfect for: Research tasks requiring information gathering, decomposition, and refinement

#### Creative Problem Solver  
Multi-Persona Analysis → Graph of Thoughts → Reflection

Perfect for: Complex problems needing diverse perspectives and synthesis

#### Strategic Decision Maker
Multi-Persona Debate → MCTS → Reflection

Perfect for: High-stakes decisions requiring expert debate and exploration

#### Code Architect
Self-Ask → Tree of Thoughts → Reflection → Todo

Perfect for: Software architecture requiring decomposition, exploration, and task tracking
```

#### 7.2 Add Combination Examples

Add code examples for each workflow template showing:

- How to initialize the workflow
- How toolsets transition
- How to access unified state
- How to create cross-toolset links

#### 7.3 Add Meta-Orchestrator Documentation

Document the meta-orchestrator toolset:

- When to use it
- How to register toolsets
- How to track workflows
- How to create custom workflows

### Phase 8: Update All Evals

#### 8.1 Update All Eval Files

**Files**: All `*_eval.py` files in `pydantic_ai_toolsets/evals/categories/`

Update all eval files to use prefixed function names:

- Update `create_*_task_function()` to expect prefixed names
- Update test assertions to check for prefixed names
- Update expected_tools metadata in test cases

#### 8.2 Update Compare Functions

**Files**: `compare_*.py` files in eval categories

Update comparison functions to handle prefixed names correctly.

### Phase 9: Combination Evals

#### 9.1 Create Combination Eval Infrastructure

**File**: `pydantic_ai_toolsets/evals/categories/combinations/`

- **`__init__.py`**: Export combination eval functions
- **`compare_combinations.py`**: Compare different workflow templates
- **`research_assistant_eval.py`**: Eval for Research Assistant workflow
- **`creative_problem_solver_eval.py`**: Eval for Creative Problem Solver workflow
- **`strategic_decision_maker_eval.py`**: Eval for Strategic Decision Maker workflow
- **`code_architect_eval.py`**: Eval for Code Architect workflow

#### 9.2 Create Combination Test Datasets

**File**: `pydantic_ai_toolsets/evals/datasets/combination_cases.py`

Create test cases for each workflow template:

**Research Assistant Cases** (5-7 cases):

1. "Research the latest developments in quantum computing and create a comprehensive summary"

                                                                                                - Expected toolsets: search, self_ask, reflection, todo
                                                                                                - Expected transitions: search → self_ask → reflection → todo
                                                                                                - Difficulty: medium

2. "Find information about renewable energy trends and break down the key factors affecting solar adoption"

                                                                                                - Expected toolsets: search, self_ask, reflection
                                                                                                - Difficulty: medium

3. "Research the pros and cons of remote work and synthesize findings into actionable recommendations"

                                                                                                - Expected toolsets: search, self_ask, reflection, todo
                                                                                                - Difficulty: complex

4. "Investigate recent AI safety research and create a detailed analysis"

                                                                                                - Expected toolsets: search, self_ask, reflection
                                                                                                - Difficulty: medium

5. "Research sustainable packaging solutions and develop a comprehensive report"

                                                                                                - Expected toolsets: search, self_ask, reflection, todo
                                                                                                - Difficulty: complex

**Creative Problem Solver Cases** (5-7 cases):

1. "Design a sustainable urban transportation system"

                                                                                                - Expected toolsets: persona, got, reflection
                                                                                                - Expected transitions: persona → got → reflection
                                                                                                - Difficulty: complex

2. "Create a comprehensive strategy for reducing food waste in cities"

                                                                                                - Expected toolsets: persona, got, reflection
                                                                                                - Difficulty: medium

3. "Design an inclusive educational platform for diverse learners"

                                                                                                - Expected toolsets: persona, got, reflection
                                                                                                - Difficulty: complex

4. "Develop a plan for carbon-neutral manufacturing"

                                                                                                - Expected toolsets: persona, got, reflection
                                                                                                - Difficulty: medium

5. "Create a mental health support system for remote workers"

                                                                                                - Expected toolsets: persona, got, reflection
                                                                                                - Difficulty: complex

**Strategic Decision Maker Cases** (5-7 cases):

1. "Should a company migrate from monolith to microservices?"

                                                                                                - Expected toolsets: persona_debate, mcts, reflection
                                                                                                - Expected transitions: persona_debate → mcts → reflection
                                                                                                - Difficulty: complex

2. "Should we invest in building an in-house AI team or partner with external vendors?"

                                                                                                - Expected toolsets: persona_debate, mcts, reflection
                                                                                                - Difficulty: medium

3. "Should we prioritize user acquisition or user retention?"

                                                                                                - Expected toolsets: persona_debate, mcts, reflection
                                                                                                - Difficulty: medium

4. "Should we expand to international markets now or wait?"

                                                                                                - Expected toolsets: persona_debate, mcts, reflection
                                                                                                - Difficulty: complex

5. "Should we adopt a fully remote work model permanently?"

                                                                                                - Expected toolsets: persona_debate, mcts, reflection
                                                                                                - Difficulty: complex

**Code Architect Cases** (5-7 cases):

1. "Design the architecture for a distributed task queue system"

                                                                                                - Expected toolsets: self_ask, tot, reflection, todo
                                                                                                - Expected transitions: self_ask → tot → reflection → todo
                                                                                                - Difficulty: complex

2. "Design a scalable real-time chat application"

                                                                                                - Expected toolsets: self_ask, tot, reflection, todo
                                                                                                - Difficulty: medium

3. "Create the architecture for a multi-tenant SaaS platform"

                                                                                                - Expected toolsets: self_ask, tot, reflection, todo
                                                                                                - Difficulty: complex

4. "Design a microservices architecture for an e-commerce platform"

                                                                                                - Expected toolsets: self_ask, tot, reflection, todo
                                                                                                - Difficulty: complex

5. "Plan the architecture for a data pipeline processing system"

                                                                                                - Expected toolsets: self_ask, tot, reflection, todo
                                                                                                - Difficulty: medium

**Test Case Structure**:

```python
@dataclass
class CombinationTestCase:
    name: str
    prompt: str
    workflow_template: str  # "research_assistant", "creative_problem_solver", etc.
    expected_toolsets: list[str]  # ["search", "self_ask", "reflection", "todo"]
    expected_transitions: list[tuple[str, str]]  # [("search", "self_ask"), ("self_ask", "reflection")]
    min_storage_items: int = 5
    difficulty: str = "medium"  # simple, medium, complex
    expected_cross_links: int = 0  # Minimum number of cross-toolset links expected
```

Total: 20-28 test cases across 4 workflow templates

#### 9.3 Update run_evals.py

**File**: `pydantic_ai_toolsets/evals/run_evals.py`

Add new function:

- `run_combinations(config)` - Run all combination workflow evals
- Add "combinations" to category choices in argparse
- Update `run_all()` to include combinations category

#### 9.4 Create Combination Task Functions

Each combination eval file needs a task function that:

**File**: `pydantic_ai_toolsets/evals/categories/combinations/research_assistant_eval.py`

```python
def create_research_assistant_task_function(config: EvaluationConfig) -> Callable:
    """Create task function for Research Assistant workflow evaluation."""
    async def task(case: Case) -> str:
        # Create storages for all toolsets
        search_storage = SearchStorage(track_usage=True)
        self_ask_storage = SelfAskStorage(track_usage=True)
        reflection_storage = ReflectionStorage(track_usage=True)
        todo_storage = TodoStorage(track_usage=True)
        orchestrator_storage = MetaOrchestratorStorage()
        
        # Create toolsets with prefixed names (already prefixed by default)
        search_toolset = create_search_toolset(search_storage)
        self_ask_toolset = create_self_ask_toolset(self_ask_storage)
        reflection_toolset = create_reflection_toolset(reflection_storage)
        todo_toolset = create_todo_toolset(todo_storage)
        orchestrator_toolset = create_meta_orchestrator_toolset(orchestrator_storage)
        
        # Create combined toolset
        combined_toolset = create_combined_toolset(
            toolsets=[search_toolset, self_ask_toolset, reflection_toolset, todo_toolset],
            orchestrator=orchestrator_toolset,
            workflow_template=RESEARCH_ASSISTANT_TEMPLATE
        )
        
        # Create agent
        agent = Agent(config.get_model_string(), toolsets=[combined_toolset])
        
        # Run agent
        result = await agent.run(case.inputs["prompt"])
        
        # Validate workflow progression
        # Check that all expected toolsets were used
        # Check transitions occurred
        # Check cross-toolset links exist
        # Check unified state is accessible
        
        return result.data
    return task
```

Similar structure for other combination evals:

- `create_creative_problem_solver_task_function()`
- `create_strategic_decision_maker_task_function()`
- `create_code_architect_task_function()`

Each task function:

- Creates combined toolset with meta-orchestrator
- Initializes workflow template
- Runs agent with combined toolsets
- Validates workflow progression (checks transitions occurred)
- Checks cross-toolset links exist
- Validates unified state is accessible
- Returns output for evaluation

### Phase 10: Testing & Examples

#### 10.1 Create Example Scripts

**File**: `examples/combinations/`

- `research_assistant_example.py`
- `creative_problem_solver_example.py`
- `strategic_decision_maker_example.py`
- `code_architect_example.py`

Each example demonstrates:

- Workflow initialization
- Toolset transitions
- Cross-toolset linking
- Unified state reading

#### 10.2 Update Package Exports

**File**: `pydantic_ai_toolsets/__init__.py`

Add exports for:

- Meta-orchestrator components
- Workflow templates
- Combination helpers
- Link manager

## File Structure

```
pydantic_ai_toolsets/
├── toolsets/
│   ├── meta_orchestrator/
│   │   ├── __init__.py
│   │   ├── types.py          # Workflow types
│   │   ├── storage.py         # Orchestrator storage
│   │   ├── toolset.py         # Main orchestrator toolset
│   │   ├── workflow_templates.py  # Predefined workflows
│   │   └── helpers.py         # Combination helpers
│   └── _shared/
│       └── linking.py          # Cross-toolset linking
├── evals/
│   ├── categories/
│   │   └── combinations/
│   │       ├── __init__.py
│   │       ├── compare_combinations.py
│   │       ├── research_assistant_eval.py
│   │       ├── creative_problem_solver_eval.py
│   │       ├── strategic_decision_maker_eval.py
│   │       └── code_architect_eval.py
│   └── datasets/
│       └── combination_cases.py
├── examples/
│   └── combinations/
│       ├── research_assistant_example.py
│       ├── creative_problem_solver_example.py
│       ├── strategic_decision_maker_example.py
│       └── code_architect_example.py
└── README.md                   # Updated with combination docs
```

## Implementation Order

1. **Week 1**: Function name namespacing (update all toolsets to use prefixed names)
2. **Week 2**: Update all evals to use prefixed names
3. **Week 3**: Core infrastructure (meta-orchestrator, linking)
4. **Week 4**: Workflow templates and unified state
5. **Week 5**: Combination evals and test datasets
6. **Week 6**: Integration, documentation, and examples

## Key Design Decisions

1. **BREAKING CHANGE**: All function names are now prefixed by default (no backward compatibility)
2. **Modularity**: Each component can be used independently
3. **Extensibility**: Easy to add new workflow templates
4. **Performance**: Lazy loading of toolset states in unified read
5. **Type Safety**: Full type hints for all new components
6. **Eval Coverage**: Comprehensive evals for both individual toolsets and combinations

## Testing Strategy

- Unit tests for each component
- Integration tests for workflow templates
- Example scripts as living documentation
- Eval tests for all individual toolsets (using prefixed names)
- Eval tests for all combination workflows
- Validation that prefixed names work correctly in all contexts