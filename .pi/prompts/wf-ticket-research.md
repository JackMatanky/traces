---
description: Research a Wayfinder ticket before grilling.
skill: rust-design, ste
thinking: high
---

# Research a Wayfinder ticket

Ticket path: `$@`

Accept one local ticket path. Ask for the path if it is missing or ambiguous.
Check for `Type: grilling`. Stop if the type differs.

Read the map's Notes section and `docs/agents/issue-tracker.md`. Use the Notes
section to identify other skills. Continue through the draft checks before you
ask for approval.

Obey these gates:

- Do not claim or resolve the ticket. Do not start grilling.
- Ask for approval before you change the ticket, a related ticket, or the map.
- Apply only the changes that the user approves. Approval to record a scope
  decision does not give approval to resolve the ticket.

## 1. Check the current code

Start with CodeGraph in the active worktree. Check each code claim against
the source. Cite file paths and symbols. Record code drift separately from
conflicts between target decisions. Code drift alone is not a decision conflict.

## 2. Check earlier decisions

Check the earlier decisions in this order:

1. Read the map and scan all resolved ticket summaries.
2. Read each blocker and linked resolution.
3. Check other tickets for shared concepts, interfaces, invariants, or users.
4. Read the research behind each relevant decision.
5. Record which rules the ticket must keep and which rules it can change.

## 3. Break down the ticket and collect evidence

Split the ticket into decisions, constraints, and questions about facts. For
each decision, list the concepts and research routes. Include indirect routes
that can reveal a constraint or a different design.

Use these sources:

- Read the map's research and relevant material in `docs/digests/`.
- Use `rust-docs-mcp` for relevant crate APIs and implementations. Use only the
  local `.rust-docs/` index for crate queries.
- Use primary web sources for general and Rust-specific designs. Check claims
  against specifications, official documentation, or source code.

Cite each finding. Use the map's evidence tags. Explain which lessons apply to
this project. Record evidence gaps and their effect on the decision. Stop a
research route when it adds no evidence that can change a decision.

## 4. Compare and stress-test designs

Compare materially different designs with the current design. For each design,
identify the invariant owner, contract changes, costs, and removable code.
Test edge cases and failure paths. Try to disprove the preferred design.

Distinguish observations from predictions. State the lessons from each design.
Recommend options without making the human decisions.

## 5. Prepare the grilling material

Write the research notes to `.scratch/research/<ticket-number>-prep/`. Write
the notes and proposed ticket text in ASD STE100. Keep technical facts,
citations, uncertainty, and trade-offs exact. Check the drafts against earlier
decisions and downstream tickets. List conflicts and proposed changes.

Use this check workflow for each draft:

1. Run `~/.agents/skills/ste/scripts/check_ste.py check <file>` with
   `--domain-verbs grill,grilling`.
2. Correct each error.
3. Compare each draft with its source text with
   `check_ste.py check --compare <before> <after>`. Explain each intentional
   change to a protected fact. For new research notes, check the facts against
   their cited sources.
4. Report the manual check results for R4, R7, R9, and R14.

Present the result in this order:

1. The current text and the proposed replacement.
2. The evidence and the design comparison.
3. The grilling questions. Put independent questions in one round. Put
   dependent questions after the decisions they need.

Ask for approval to apply the proposed rewrite. After approval, apply the
approved text and run the checks for touched files in `AGENTS.md`.
