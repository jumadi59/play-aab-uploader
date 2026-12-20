#!/usr/bin/env python3
"""Upload AAB ke Google Play Console via Google Play Developer API (edits API).

Alur: edits.insert -> bundles.upload -> (mapping.txt) -> tracks.update
      -> edits.validate -> edits.commit  (--dry-run berhenti sebelum commit)
"""
import argparse
import json
import os
import sys
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPE = ["https://www.googleapis.com/auth/androidpublisher"]
TRACKS = ["internal", "alpha", "beta", "production"]
STATUSES = ["completed", "draft", "inProgress", "halted"]


def log(msg):
    print(msg, flush=True)


def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def parse_args():
    p = argparse.ArgumentParser(description="Publish AAB ke Google Play Store")
    p.add_argument("--config", help="File JSON berisi default argumen (lihat config.example.json)")
    p.add_argument("--aab", help="Path file .aab")
    p.add_argument("--package", help="Application ID, mis. com.contoh.app")
    p.add_argument("--service-account", help="Path JSON key service account")
    p.add_argument("--track", choices=TRACKS, help="Track tujuan (default: internal)")
    p.add_argument("--status", choices=STATUSES,
                   help="Status release (default: completed; pakai draft jika app belum pernah dirilis)")
    p.add_argument("--user-fraction", type=float,
                   help="Persentase rollout 0-1 (otomatis status inProgress), mis. 0.1 = 10%%")
    p.add_argument("--release-name", help="Nama release (default: versionName otomatis oleh Play)")
    p.add_argument("--notes-dir", help="Folder release notes: <lang>.txt, mis. en-US.txt, id.txt")
    p.add_argument("--notes", help="Release notes singkat (dipakai sebagai bahasa --notes-lang)")
    p.add_argument("--notes-lang", default="id", help="Kode bahasa untuk --notes (default: id)")
    p.add_argument("--mapping", help="Path mapping.txt (R8/ProGuard) untuk deobfuscation")
    p.add_argument("--changes-not-sent-for-review", action="store_true",
                   help="Commit tanpa mengirim ke review (butuh jika Play menolak commit biasa)")
    p.add_argument("--confirm-production", action="store_true",
                   help="Wajib diberikan langsung di CLI untuk commit ke production")
    p.add_argument("--dry-run", action="store_true",
                   help="Upload & validasi saja, tidak commit (edit dibuang)")
    args = p.parse_args()

    if args.config:
        try:
            cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
        except Exception as e:
            die(f"Gagal baca config: {e}")
        for key, val in cfg.items():
            attr = key.replace("-", "_")
            if attr != "confirm_production" and hasattr(args, attr) and getattr(args, attr) in (None, False):
                setattr(args, attr, val)

    args.track = args.track or "internal"
    args.status = args.status or "completed"
    args.service_account = args.service_account or os.environ.get("PLAY_SERVICE_ACCOUNT")
    for req in ("aab", "package", "service_account"):
        if not getattr(args, req):
            die(f"--{req.replace('_', '-')} wajib diisi (CLI/config/env PLAY_SERVICE_ACCOUNT)")
    for f in ("aab", "service_account", "mapping"):
        v = getattr(args, f)
        if v and not Path(v).is_file():
            die(f"File tidak ditemukan: {v}")
    if args.notes_dir and not Path(args.notes_dir).is_dir():
        die(f"Folder notes tidak ditemukan: {args.notes_dir}")
    if not args.aab.lower().endswith(".aab"):
        die("File harus berekstensi .aab")
    if args.track not in TRACKS or args.status not in STATUSES:
        die("Track atau status tidak valid")
    if args.track == "production" and not args.dry_run and not args.confirm_production:
        die("Commit ke production memerlukan --confirm-production di command line")
    if args.user_fraction is not None:
        if args.status in ("draft", "halted"):
            die("--user-fraction tidak dapat digabungkan dengan status draft atau halted")
        if not 0 < args.user_fraction < 1:
            die("--user-fraction harus di antara 0 dan 1 (eksklusif)")
        args.status = "inProgress"
    if args.status == "inProgress" and args.user_fraction is None:
        die("status inProgress butuh --user-fraction")
    return args


def load_notes(args):
    notes = []
    if args.notes_dir:
        for f in sorted(Path(args.notes_dir).glob("*.txt")):
            notes.append({"language": f.stem, "text": f.read_text(encoding="utf-8").strip()})
    if args.notes:
        notes = [n for n in notes if n["language"] != args.notes_lang]
        notes.append({"language": args.notes_lang, "text": args.notes.strip()})
    for n in notes:
        if len(n["text"]) > 500:
            die(f"Release notes '{n['language']}' {len(n['text'])} karakter (maks 500)")
    return notes


def upload(request, label):
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"\r  {label}: {int(status.progress() * 100)}%", end="", flush=True)
    print(f"\r  {label}: 100%")
    return response


def main():
    args = parse_args()
    notes = load_notes(args)

    creds = service_account.Credentials.from_service_account_file(args.service_account, scopes=SCOPE)
    service = build("androidpublisher", "v3", credentials=creds, cache_discovery=False)
    edits = service.edits()
    pkg = args.package
    edit_id = None
    commit_started = False

    try:
        edit_id = edits.insert(packageName=pkg, body={}).execute()["id"]
        log(f"[1/5] Edit dibuat: {edit_id}")

        log(f"[2/5] Upload AAB ({Path(args.aab).stat().st_size / 1e6:.1f} MB)")
        media = MediaFileUpload(args.aab, mimetype="application/octet-stream",
                                chunksize=8 * 1024 * 1024, resumable=True)
        bundle = upload(edits.bundles().upload(packageName=pkg, editId=edit_id, media_body=media),
                        "bundle")
        version_code = bundle["versionCode"]
        log(f"  versionCode: {version_code}")

        if args.mapping:
            log("[3/5] Upload mapping.txt")
            m = MediaFileUpload(args.mapping, mimetype="application/octet-stream", resumable=True)
            upload(edits.deobfuscationfiles().upload(
                packageName=pkg, editId=edit_id, apkVersionCode=version_code,
                deobfuscationFileType="proguard", media_body=m), "mapping")
        else:
            log("[3/5] Lewati mapping.txt (tidak diberikan)")

        release = {"versionCodes": [str(version_code)], "status": args.status}
        if args.release_name:
            release["name"] = args.release_name
        if args.user_fraction is not None:
            release["userFraction"] = args.user_fraction
        if notes:
            release["releaseNotes"] = notes
        log(f"[4/5] Assign ke track '{args.track}' (status={args.status})")
        edits.tracks().update(packageName=pkg, editId=edit_id, track=args.track,
                              body={"track": args.track, "releases": [release]}).execute()

        log("[5/5] Validasi edit")
        edits.validate(packageName=pkg, editId=edit_id).execute()

        if args.dry_run:
            edits.delete(packageName=pkg, editId=edit_id).execute()
            edit_id = None
            log("DRY-RUN: validasi lolos, edit dibuang (tidak dipublikasikan).")
            return

        commit_started = True
        commit = edits.commit(packageName=pkg, editId=edit_id,
                              changesNotSentForReview=args.changes_not_sent_for_review).execute()
        log(f"SUKSES: edit {commit['id']} di-commit. versionCode {version_code} -> {args.track}.")
    except HttpError as e:
        try:
            detail = json.loads(e.content.decode())["error"]["message"]
        except Exception:
            detail = str(e)
        die(f"Google Play API ({e.resp.status}): {detail}")
    finally:
        if edit_id and not commit_started:
            try:
                edits.delete(packageName=pkg, editId=edit_id).execute()
            except Exception:
                print("Edit tidak berhasil dibuang; periksa Play Console.", file=sys.stderr)
        elif edit_id and commit_started and sys.exc_info()[0] is not None:
            print("Hasil commit belum terverifikasi. Periksa Play Console sebelum mengulang.",
                  file=sys.stderr)


if __name__ == "__main__":
    main()
