# traces-quality-gate-before-finish
paths: src/**, tests/**
forbid: /\bfinish(ed|ing)?\b/i
Run `mise run quality:diff` before you report a dev task in src or tests as done. Run `mise run impact` too when the change is risky. See AGENTS.md "Quality tools".

# traces-quality-exclusion-needs-reason
paths: src/**, tests/**, .mise/**
forbid: /(antislop|debtmap):ignore/
A quality-tool exclusion carries a code comment that gives the reason. See AGENTS.md "Quality tools".
