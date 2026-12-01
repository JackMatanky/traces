# Proposed amendment to the ticket 31 answer

Ticket: [What is the template engine boundary with query, schema, temporal,
and the host?](../../arch-design/issues/31-template-engine-boundary.md)

This file is a proposal. It changes no ticket. It follows a goal check for
performance, user friendliness, flexibility, maintainability, and
expandability.

## Fault

The accepted answer makes a comparison of a wrapper with a string literal
false. The rule is documented, but the failure is silent. A silent failure is
hostile to a template author, and `minijinja` has no operator hook to fix it.

## Amendment M1: typed methods on the wrappers

Each wrapper gets methods that accept a wrapper or a string:

- `Date` and `DateTime`: `on(x)`, `before(x)`, `after(x)`, and `between(a, b)`.
- `Duration`: `longer_than(x)` and `shorter_than(x)`.
- `Link`: `points_to(path)`.

A string argument goes through the typed value model of ticket 30. Bad text
raises a typed error, so the check fails closed. The methods use the relation
module of ticket 19. The operators stay for two wrappers of one type.

The change-table row for the mixed rule now points the author to these
methods. This is the recommended spelling for a string literal.

## Why this is better

- **User friendly.** The author has a discoverable, safe spelling. Bad text
  fails with a clear cause.
- **Performance.** Each method parses once and compares typed values. No string
  round trip is needed.
- **Expandable.** More methods add later with no language change.
- **Maintainable.** All comparison logic stays in the relation module.

## Gates

- Test each method with a wrapper, a valid string, and a bad string.
- Test the methods inside `include` and `import`.
