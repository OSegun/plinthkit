"""Run a planned sequence of tool calls with a step limit and a trace.

An agent's plan (usually produced by a model) is a list of steps, each naming
a tool and its arguments. Running the plan through :func:`run_plan` gives two
safeguards every agent needs: a hard limit on the number of steps, and a
trace of what was called and what came back, for debugging and evaluation.
"""

from dataclasses import dataclass, field
from typing import Any

from ..tools.registry import ToolRegistry


@dataclass(frozen=True)
class PlanStep:
    """One planned tool call."""

    tool: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class StepResult:
    """What happened when one step ran."""

    step: PlanStep
    output: Any = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        """True when the step ran without an error."""
        return self.error is None


def run_plan(registry: ToolRegistry, plan: list[PlanStep], max_steps: int = 10) -> list[StepResult]:
    """Run each step in order, stopping at the first error or at ``max_steps``.

    Raises:
        ValueError: If ``max_steps`` is not positive.
    """
    if max_steps <= 0:
        raise ValueError("max_steps must be positive.")
    trace: list[StepResult] = []
    for step in plan[:max_steps]:
        try:
            trace.append(StepResult(step=step, output=registry.call(step.tool, step.arguments)))
        except (KeyError, TypeError, ValueError) as exc:
            trace.append(StepResult(step=step, error=str(exc)))
            break
    return trace
