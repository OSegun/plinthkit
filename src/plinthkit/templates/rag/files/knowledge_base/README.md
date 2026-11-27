# Knowledge base

Source material for retrieval-augmented generation (RAG): the documents a
model may quote when it answers.

| Folder | Holds |
|---|---|
| `documents/` | Original documents (PDF, Markdown, HTML, text) |
| `processed/` | Cleaned text and chunks produced by `ai.rag.ingestion` and `ai.rag.chunking` |
| `metadata/` | Source, owner, licence and retention details for each document |

Contents are ignored by git (see `.gitignore`) because documents can be large
or contain personal or confidential data. Record where each document came
from and who may access it in `metadata/` before using it.
