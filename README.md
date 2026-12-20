# Play AAB Uploader

> **v0.1.0-beta.1:** Local tests used a mocked Google Play API. Live uploads have not yet been verified. Start with a test app and the internal track, not production.

Previously named AutoUploadStore.

A lightweight Python CLI to upload signed Android App Bundles to Google Play from your terminal or CI. It accepts an existing signed `.aab`; it does not build/sign apps or support other stores.

## Quick start

1. Create a Python virtual environment, activate it, then run `python -m pip install -r requirements.txt`.
2. Enable the Google Play Android Developer API and grant your service account access **only to the target app and required track permissions**. Keep the credential JSON outside the repository. Set `PLAY_SERVICE_ACCOUNT` to its path, or use `--service-account`.
3. Create the app and complete its first manual upload in Play Console. Use a signed AAB with a new version code for automated release updates.

```sh
# Inspect options without contacting Google Play.
python publish.py --help

# Upload into a temporary edit, validate, then discard it without committing.
python publish.py --package com.example.app --aab app-release.aab --track internal --dry-run

# Commit to internal testing only after validating the package and track.
python publish.py --package com.example.app --aab app-release.aab --track internal
```

`--dry-run` uses the Google Play API and uploads the file; it is not offline. An edit commit does not guarantee store approval or availability.

Use `config.example.json` as a template. Remove optional paths you do not use. Release notes support files named by locale (for example, `id.txt` and `en-US.txt`, max 500 characters each). `--mapping` accepts an optional R8/ProGuard mapping file. The CLI defaults to the internal track; a production commit requires `--confirm-production` on the command line. Use production only after testing track and rollout behavior with your app.

## Agent skill: play-publish

Open this checkout as your workspace. The same MIT-licensed skill is available under the project directory each agent expects:

| Agent | Skill path |
| --- | --- |
| Codex / Gemini CLI | [`.agents/skills/play-publish/SKILL.md`](.agents/skills/play-publish/SKILL.md) |
| Claude Code | [`.claude/skills/play-publish/SKILL.md`](.claude/skills/play-publish/SKILL.md) |
| GitHub Copilot / VS Code | [`.github/skills/play-publish/SKILL.md`](.github/skills/play-publish/SKILL.md) |

For another project, copy **only one** `play-publish` folder into that agent’s supported skills directory. Keep a local checkout of this uploader; the skill needs `publish.py`, Python dependencies and a shell. Hosted chat agents without access to those tools can read the instructions but cannot run the uploader.

Try this first: **“Use play-publish to check my Play AAB Uploader setup. Do not upload anything or contact Google Play.”**

The skill does not grant permission to run shell commands or call Google Play. `--dry-run` still uploads to a temporary Play edit and requires authorization. Start with an internal test app, not production.

Discovery docs: [Claude Code](https://code.claude.com/docs/en/skills), [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md), [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills).

## Panduan singkat (Indonesia)

Play AAB Uploader mengunggah AAB bertanda tangan ke Google Play. Aplikasi perlu sudah dibuat dan sudah melakukan unggahan pertama secara manual. Aktifkan Google Play Android Developer API, lalu beri service account izin minimum untuk aplikasi dan track tujuan. Simpan JSON key di luar repo; atur `PLAY_SERVICE_ACCOUNT` ke lokasi file.

Gunakan contoh di atas: mulai dari `--help`, lanjut `--dry-run` untuk unggah dan validasi tanpa commit, lalu commit ke `internal` setelah memeriksa aplikasi dan track. Jangan commit ke produksi tanpa izin spesifik; opsi `--confirm-production` wajib ditulis langsung di command line.

Skill agent: buka repo ini dan gunakan `play-publish` di Codex, Claude Code, Gemini CLI, atau GitHub Copilot. Jika dipakai dari proyek lain, salin satu folder skill sesuai tabel di atas dan arahkan agent ke checkout uploader yang sudah ada. CLI dan skill hanya mendukung Google Play.

## Development

Run `python -m unittest discover -s tests` after installing dependencies. Tests use a fake Play API and do not upload anything.
