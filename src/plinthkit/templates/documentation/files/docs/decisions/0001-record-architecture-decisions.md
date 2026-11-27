# 1. Record architecture decisions

* Status: accepted

## Context

Decisions about structure, tools and infrastructure are made throughout a
project. Without a record, the reasons are lost and decisions are revisited
or silently reversed.

## Decision

Significant decisions are recorded as Architecture Decision Records (ADRs)
in `docs/decisions/`, one Markdown file per decision, numbered in order and
written from `template.md`.

A decision is significant when it is hard to reverse or affects several
modules: for example choosing a database, an orchestrator, a model provider
or a deployment platform.

## Consequences

* New team members can read why the system looks the way it does.
* Replacing a decision means writing a new ADR that marks the old one as
  superseded, rather than editing history.
