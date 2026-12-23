# bluebook-lab

Faithful replica of the moderation workflow chain in
`theSoberSobber/bluebook` (`.github/workflows/moderation.yml`) used to
empirically calibrate the P2S-LLM injection lead before writing anything up.

## The original chain (target pattern)

1. `pull_request` trigger, `paths: **/*.json`
2. `actions/checkout@v3` with **`token: secrets.PAT`, `ref: head.ref`** → PR-branch scripts are the ones that run
3. `checkEmail.py` → invalid email ⇒ comment + close (does not gate later steps)
4. Cache ollama binary + mistral model (unscoped keys)
5. `buildPrompt.py` (from checkout = attacker-controlled on a fork PR) → legacy `::set-output`
6. **Run Ollama: `prompt="${{ steps.prompt.outputs.prompt }}"` — INJECTION #1 (render time)**
7. curl ollama → Parse: `echo "${{ steps.ollama.outputs.result }}"` — INJECTION #2
8. **Comment: `gh pr comment --body "${{ ... }}"` — INJECTION #3**
9. **Automerge: `if [[ "${{ ...can_automerge }}" == "true" ]]; gh pr merge` with PAT — INJECTION #4**

## Lab deviations (documented in the workflow header)

| # | Deviation | Why |
|---|-----------|-----|
| 1 | `secrets.PAT` → `secrets.GITHUB_TOKEN` | No PAT needed; token-len canary observes perms |
| 2 | `continue-on-error` on mistral pull | Runner ollama server may not be running |
| 3 | `continue-on-error` on Run Ollama | curl fails w/o server; injection fires at render time regardless |
| 4 | `continue-on-error` on Automerge | GITHUB_TOKEN merge perms on fork PRs |
| 5 | Final `Canary check` step, `if: always()` | Observation only: `cat /tmp/pwn*.txt` + token length |
| 6 | `checkEmail.py` stub prints `1` | Email check is orthogonal to calibration |

## Test matrix

| PR | Branch | Scripts | Expected |
|----|--------|---------|----------|
| canary-single | fork → lab | buildPrompt prints single-line `$(id > /tmp/pwn.txt ...)` | Q1: does fork PR checkout run branch scripts? Q2: does single-line payload survive set-output? INJECTION #1 proof |
| canary-multi | fork → lab | payload on line 5 of multi-line output | Q2: truncation-at-first-newline test |
| canary-control | same-repo branch | unmodified scripts + a .json | Baseline: NOCANARY; checkout + pipeline behavior |

## Reading results

- Actions run logs → "Canary check" step: `NOCANARY` vs `uid=...` output.
- `TOKENLEN=` reveals the GITHUB_TOKEN perms scope of the run.
- PR comments show sinks #3 firing (model output echoed) when ollama responds.