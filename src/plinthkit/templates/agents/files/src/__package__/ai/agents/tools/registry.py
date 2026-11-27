"""Registry of tools an agent may call.

A tool is a plain Python function with a name and a description. The model
chooses a tool by name and supplies arguments; the registry checks the name
and the arguments before calling the function, so a model can only run code
that was registered on purpose.
"""

import inspect
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Tool:
    """A callable the agent is allowed to use."""

    name: str
    description: str
    function: Callable[..., Any]

    @property
    def parameters(self) -> list[str]:
        """Names of the function's parameters, in order."""
        return list(inspect.signature(self.function).parameters)


class ToolRegistry:
    """Holds the tools available to an agent."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(
        self, name: str | None = None, description: str | None = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator that registers a function as a tool.

        The tool name defaults to the function name and the description to the
        first line of its docstring.

        Raises:
            ValueError: If a tool with the same name is already registered.
        """

        def decorator(function: Callable[..., Any]) -> Callable[..., Any]:
            tool_name = name or function.__name__
            if tool_name in self._tools:
                raise ValueError(f"A tool named {tool_name!r} is already registered.")
            doc = (function.__doc__ or "").strip().splitlines()
            self._tools[tool_name] = Tool(
                name=tool_name,
                description=description or (doc[0] if doc else ""),
                function=function,
            )
            return function

        return decorator

    def describe(self) -> list[dict[str, Any]]:
        """Return tool names, descriptions and parameters, for a model prompt."""
        return [
            {"name": t.name, "description": t.description, "parameters": t.parameters}
            for t in sorted(self._tools.values(), key=lambda t: t.name)
        ]

    def call(self, name: str, arguments: dict[str, Any]) -> Any:
        """Call a registered tool with keyword arguments.

        Raises:
            KeyError: If no tool has that name.
            TypeError: If the arguments do not match the tool's parameters.
        """
        if name not in self._tools:
            raise KeyError(f"Unknown tool {name!r}. Available: {sorted(self._tools)}")
        tool = self._tools[name]
        try:
            inspect.signature(tool.function).bind(**arguments)
        except TypeError as exc:
            raise TypeError(f"Invalid arguments for tool {name!r}: {exc}") from exc
        return tool.function(**arguments)
