# 02: Add the Verus verification gate

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Run inline Verus proofs with the pinned toolchain in Mise and
CI.

**Blocked by:** None

## Acceptance criteria

- [ ] Plain builds and tests still pass. A deliberate proof failure fails the
      task. An empty proof selection also fails it.
- [ ] Pin the matched Verus toolchain in Mise and CI.
- [ ] Document every trusted boundary. Do not hide proof failures.
