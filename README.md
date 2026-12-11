# AutoUploadStore

CLI untuk mengunggah hasil build `.aab` ke Google Play Console.

## Setup satu kali

1. **Google Cloud**: buat/pilih project → aktifkan **Google Play Android Developer API**.
2. Buat **Service Account** → buat key **JSON** → simpan (jangan di-commit!), mis. `secrets/play-service-account.json`.
3. **Play Console → Users and permissions → Invite new users**: masukkan email service account, beri akses ke app
   dengan izin *Release to production / testing tracks* (minimal "Release apps to testing tracks").
   (Perubahan izin bisa butuh beberapa menit–jam.)
4. **Aplikasi harus sudah dibuat di Play Console** dan **upload AAB pertama kali wajib manual** (API tidak bisa untuk rilis pertama; lalu aktifkan Play App Signing).
5. Install dependensi:
   ```
   pip install -r requirements.txt
   ```

## Pemakaian

```
# Cek dulu tanpa publish (upload + validasi, lalu edit dibuang)
python publish.py --config config.json --dry-run

# Internal testing
python publish.py --package com.contoh.app --aab app-release.aab \
  --service-account secrets/play-service-account.json --track internal

# Production, staged rollout 10% + release notes + mapping
python publish.py --config config.json --track production --user-fraction 0.1 \
  --notes "Perbaikan bug dan peningkatan performa" --mapping mapping.txt
```

Release notes multi-bahasa: buat folder `release-notes/` berisi `en-US.txt`, `id.txt`, dst (maks 500 karakter).

Opsi penting: `--status draft` (app belum pernah rilis / hanya draft), `--release-name`,
`--changes-not-sent-for-review`. CLI menolak jika argumen tidak valid, dan edit otomatis dibuang saat gagal.

Path service account juga bisa lewat env `PLAY_SERVICE_ACCOUNT`.

## Aturan penting Play

- `versionCode` harus lebih tinggi dari yang pernah diunggah (naikkan di `build.gradle`).
- AAB harus ditandatangani dengan upload key yang terdaftar.
- Akun personal baru wajib closed testing dulu sebelum production.

## Contoh pipeline

```
./gradlew bundleRelease
python publish.py --config config.json
```
