# 16: Extract periodic filenames and expose file.date

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Extract day, month, ISO week, quarter, and opt-in year
outside the lexer.

**Blocked by:**
[Pin frozen behavior and check the ledger](01-pin-frozen-behavior-and-check-the-ledger.md),
[Unify date format parsing](14-unify-date-format-parsing.md),
[Parse natural-language dates and periods](15-parse-natural-language-dates-and-periods.md)

## Acceptance criteria

- [ ] BDD covers off, basename, prefix, prefix boundaries, opt-in bare years,
      missing dates, and no creation-time fallback.
- [ ] Record the file.day migration. Check no stored date facet.
- [ ] Compare store and fresh extraction.
