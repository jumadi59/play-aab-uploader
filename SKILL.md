# Play Publish Skill

---
name: play-publish
description: Publikasikan hasil build release .aab ke Google Play Store (internal/alpha/beta/production) lewat Play Developer API. Gunakan saat user minta upload/publish/rilis AAB ke Play Store atau Play Console.
argument-hint: "[track] [path/ke/app.aab] [--dry-run]"
disable-model-invocation: true
allowed-tools: Bash, Read, Glob
---

# Play Publish

Script: `C:\Users\jumad\.claude\skills\play-publish\publish.py` (dependensi: `requirements.txt` di folder yang sama).
Argumen user: `$ARGUMENTS`

## Langkah

1. **Dependensi**: jalankan `python -c "import googleapiclient, google.auth"`. Jika gagal, `pip install -r C:\Users\jumad\.claude\skills\play-publish\requirements.txt`.
2. **Kumpulkan parameter** (jangan menebak yang krusial; tanya user jika tidak ada):
   - `--aab`: dari argumen, atau cari `**/build/outputs/bundle/release/*.aab` di proyek saat ini. Jika lebih dari satu/tidak ada, tanya.
   - `--package`: cari `applicationId` di `app/build.gradle(.kts)`.
   - `--service-account`: path JSON key; cek env `PLAY_SERVICE_ACCOUNT`, atau `play-publish.json`/`config.json` di proyek (lihat `config.example.json`). Jangan pernah membaca/mencetak isi file key.
   - `--track` (default `internal`), `--mapping` (`app/build/outputs/mapping/release/mapping.txt` bila ada), release notes (`--notes` / `--notes-dir`).
3. **Selalu dry-run dulu**: jalankan dengan `--dry-run`, laporkan hasil (versionCode, validasi).
4. **Konfirmasi sebelum publish sungguhan**, terutama track `production`/`beta`/`alpha`: ini tindakan keluar yang tidak mudah dibatalkan. Sebutkan package, versionCode, track, dan status/rollout. Baru jalankan tanpa `--dry-run` setelah user setuju (kecuali user sudah eksplisit bilang langsung publish).
5. Laporkan hasil apa adanya, termasuk pesan error dari Play API.

## Catatan error umum

- `versionCode has already been used`: naikkan versionCode lalu build ulang.
- `Package not found` / 403/404: service account belum diundang di Play Console atau izin belum aktif; atau aplikasi belum punya rilis pertama manual.
- `Only releases with status draft may be created on draft app`: pakai `--status draft`.
- Commit ditolak soal review: coba `--changes-not-sent-for-review`.

Detail setup (Google Cloud, service account, izin) ada di `README.md` folder skill.
