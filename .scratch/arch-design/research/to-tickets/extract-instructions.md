# Extraction instructions

Read-only. Do not write files. Give all output in your final answer.

Read each assigned file in full, from top to bottom. Use offset and limit in
chunks of about 250 lines. Do not skim.

## What to extract

A deliverable is a thing that an implementer must build, change, delete, pin,
measure, or test because of a decision in the file. Include these items:

- Behavior changes.
- New user-visible capabilities, for example query syntax, grouping,
  natural-language dates, functions, flags, and output modes.
- Current behavior that the text says to keep and pin with a test.
- Compatibility changes and migrations.
- Diagnostics and diagnostic codes.
- Gates, measurements, benchmarks, and profiling.
- Test layers that the text names: BDD scenario, integration, e2e, property
  test, fuzz test, benchmark, flamegraph, mutation, fault injection, and
  deterministic schedule.
- Updates to docs, ADRs, and glossaries.
- Items that the text defers or puts out of scope. Use kind `deferred`.

## Output format

Write one line for each deliverable:

```text
D | <file basename>:<line> | "<exact quote from that line, 6 to 20 words>" | <kind> | <deliverable in plain words> | <verification that the text names, or NONE>
```

The kind is one of: behavior, capability, pin, compat, diagnostic, gate, test,
docs, deferred.

The quote must be an exact substring of that one line. A script checks each
quote. Prefer more lines to fewer lines. After the list, give a summary of five
lines about the largest user-visible capabilities.
