---
name: play-publish
description: Validate or upload a signed Android App Bundle (.aab) for an existing app on Google Play using AutoUploadStore. Use when the user requests Google Play validation, internal testing, or a specifically authorized release. Not for building or signing apps, App Store, or Microsoft Store.
license: MIT
---

# Play Publish

1. Find the Play AAB Uploader checkout containing `publish.py`, `requirements.txt` and `README.md`. For a skill loaded from `.agents/skills/`, `.claude/skills/` or `.github/skills/`, first look in the repository that owns that skill directory. If installed outside the uploader checkout, ask for the local checkout path rather than downloading or running code automatically. Do not assume a machine-specific path.
2. Verify the app's package name, exact signed AAB, target track and status; use internal testing as the proposed default, not as permission. If there is more than one plausible artifact or app, ask before proceeding. Only use a service-account path supplied by the user, a local config, or `PLAY_SERVICE_ACCOUNT`. Never read, print, transmit or commit credential contents.
3. Follow the README to set up a local virtual environment and dependencies. Use `--help` for CLI flags. State the package, artifact and track before requesting approval for any Play API write. `--dry-run` still uploads the artifact and creates a temporary Play edit; it is not an offline check. Run it only when that upload is authorized, then report the validation and whether the edit was deleted.
4. Before committing an edit, ensure the user has authorized that exact package, build, track, status and rollout. Never infer production from generic approval or from config; `--confirm-production` must be passed explicitly and only with specific production authorization. Don't silently change review settings or tracks to get past an error.
5. Report what the API actually confirms. A successful edit commit is not proof of review approval or availability to users. If a commit's result is uncertain, verify in Play Console before retrying.
