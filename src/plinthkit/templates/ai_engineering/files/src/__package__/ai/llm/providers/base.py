"""Provider-neutral interface for large language models (LLMs).

Application code depends on :class:`LLMProvider`, not on a vendor SDK. Adding a
hosted model means writing one class with a ``generate`` method in this
package; nothing else changes.

:class:`EchoProvider` needs no network or API key. It makes local development
and tests deterministic and free.
"""

from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field


class LLMResponse(BaseModel):
    """Text returned by a model, with basic usage information."""

    text: str
    model: str
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)


@runtime_checkable
class LLMProvider(Protocol):
    """Anything that turns a prompt into a response."""

    def generate(self, prompt: str, *, system: str | None = None) -> LLMResponse:
        """Return the model's response to ``prompt``."""
        ...


class EchoProvider:
    """Offline provider that echoes the prompt. For development and tests only."""

    model = "echo"

    def generate(self, prompt: str, *, system: str | None = None) -> LLMResponse:
        """Return the prompt (prefixed by the system message, if any) as the response."""
        text = f"[{system}] {prompt}" if system else prompt
        words = len(prompt.split())
        return LLMResponse(text=text, model=self.model, input_tokens=words, output_tokens=words)
