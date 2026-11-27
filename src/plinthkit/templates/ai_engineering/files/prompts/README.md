# Prompts

Prompts are stored as files so they can be reviewed in pull requests,
versioned, and evaluated against `evaluations/datasets/`.

| Folder | Holds |
|---|---|
| `system/` | System prompts: the model's role and rules |
| `user/` | Reusable user-message prompts |
| `templates/` | Prompts with `$placeholders`, filled by `ai.llm.prompts.loader.render_prompt` |

Placeholders use `$name` syntax (Python's `string.Template`). A missing
value raises an error instead of sending an incomplete prompt.
