# ADR-011: Personal Mode and Privacy

**Status:** Accepted (Phase 8). Proposed by the builder; owner review pending.

## Context

The same engine that builds the public Wikipedia demo should build a private "second brain"
from the user's own Markdown notes or Obsidian vault. Personal data must never reach GitHub.

## Options Considered

### A. Separate repository for personal builds
- **Pro:** complete separation
- **Con:** duplicates the pipeline code; hard to keep in sync

### B. Output to a gitignored `local/` directory (chosen)
- **Pro:** one codebase; personal data never committed; `?data=` parameter loads it in the browser
- **Con:** user must remember not to remove the gitignore entry

### C. Encrypted personal data in the repo
- **Pro:** portable; backed up with the repo
- **Con:** complex key management; still a risk if the key leaks

## Decision

Option B. Personal builds output to `local/<name>/` (gitignored). The `configs/my-brain.yaml`
config (also gitignored) points to the user's vault. The site loads personal data via
`?data=../local/<name>/` or `python -m synapse serve --data local/<name>`.

Privacy rules:
- `local/`, `configs/my-brain.yaml`, and `data/` are in `.gitignore`.
- The pipeline never writes personal data outside `local/` or `data/`.
- The site makes no external requests beyond loading its own static files.
- README and STUDY_GUIDE explain the privacy model.

## Consequences

- **Positive:** zero personal data on GitHub; local-only workflow.
- **Negative:** personal builds are not backed up unless the user has their own backup.
- **Risk:** a misconfigured gitignore could leak personal data. Mitigated by explicit
  entries for `local/`, `data/`, and `configs/my-brain.yaml`.

## When I Would Choose Differently

If the user wanted to share their brain (e.g. a team knowledge base), I would add an export
command that strips personal metadata and produces a shareable data package.
