#!/usr/bin/env bash
# Skrip pembantu konfigurasi GitHub via `gh` CLI.
# Secara bawaan HANYA MENCETAK perintah. Gunakan `--apply` untuk mengeksekusi.
# Skrip ini TIDAK PERNAH menghapus repositori, branch, atau data apa pun.

set -euo pipefail

OWNER="[GITHUB_OWNER]"
REPO="hipmmast-media"
FULL_REPO="${OWNER}/${REPO}"

run_or_print() {
  if [[ "${1:-}" == "--apply" ]]; then
    shift
    echo "+ $*"
    "$@"
  else
    shift
    printf '%q ' "$@"
    printf '\n'
  fi
}

MODE="${1:-dry-run}"

if [[ "$MODE" != "--apply" && "$MODE" != "dry-run" ]]; then
  echo "Penggunaan: $0 [--apply]"
  exit 1
fi

if [[ "$MODE" == "--apply" && "$OWNER" == "[GITHUB_OWNER]" ]]; then
  echo "Error: Ganti OWNER dari '[GITHUB_OWNER]' terlebih dahulu sebelum menjalankan --apply." >&2
  exit 1
fi

echo "# 1. Atur izin bawaan GitHub Actions menjadi read-only"
run_or_print "$MODE" gh api -X PUT "repos/${FULL_REPO}/actions/permissions/workflow" \
  -f default_workflow_permissions=read \
  -F can_approve_pull_request_reviews=false

echo "# 2. Aktifkan GitHub Pages dengan sumber GitHub Actions"
run_or_print "$MODE" gh api -X POST "repos/${FULL_REPO}/pages" \
  -f build_type=workflow

echo "# 3. Terapkan proteksi branch main (wajib PR, 1 review CODEOWNERS, status check 'validate')"
PROTECTION_JSON='{
  "required_status_checks": {
    "strict": true,
    "contexts": ["validate"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "dismiss_stale_reviews": true,
    "require_code_owner_reviews": true,
    "required_approving_review_count": 1
  },
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}'

if [[ "$MODE" == "--apply" ]]; then
  echo "+ gh api -X PUT repos/${FULL_REPO}/branches/main/protection ..."
  printf '%s\n' "$PROTECTION_JSON" | gh api -X PUT "repos/${FULL_REPO}/branches/main/protection" --input -
else
  echo "cat <<'JSON' | gh api -X PUT repos/${FULL_REPO}/branches/main/protection --input -"
  printf '%s\n' "$PROTECTION_JSON"
  echo "JSON"
fi
