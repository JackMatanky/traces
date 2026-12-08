# Kimün Score Gate Trial Log

Purpose: collect evidence over three to five change sets before we wire a
score gate into `mise` or CI. Fill one row per change set.

## Procedure

1. Make the change set and commit it.
2. Run the score trial with Kimün 0.53.0:

   ```sh
   km score src --model cogcom --trend HEAD~1 --fail-if-worse \
     --gate-scope changed --gate-tolerance 0.5 --format short
   ```

3. Record the exit code, the delta, and the grade.
4. Read the changed files. Judge the delta yourself.
5. Note any false verdicts. A gate must fail on real harm and pass on safe work.

## Columns

| Change set | Gate verdict | Delta | Grade | Your judgement | False verdicts |
| :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | |

## Known limits

- An empty scan passes with a note. Treat exit 0 with no files as a failure.
- `km score` counts differ from Tokei SLoC. Kimün skips tests and
  `#[cfg(test)]` code. The score row records its own scope.
- Kimün version 0.53.0 and model `cogcom` are pinned. A version or model
  change invalidates all deltas.
- Tolerance defaults: 0.5 for `changed`, 0.01 for `project`.

## Decision rule

Wire the gate only when the log shows no false verdicts over the trial
period, and you accept the tolerance values.
