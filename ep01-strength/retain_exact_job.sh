#!/usr/bin/env bash
# Authorized outbound-only encryption of protected job exact bytes.
# Do not send a private key to the runner. Never encrypt or conceal ordinary output.
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "${GITHUB_REPOSITORY:-}" = 18032010thanh-stack/jaxstory
test "${RUNNER_ENVIRONMENT:-}" = github-hosted
[[ "${GITHUB_RUN_ID:-}" =~ ^[0-9]+$ ]]
test "$#" -eq 2
job="$(realpath "$1")"
dest="$(realpath -m "$2")"
test -d "$job"
test -f "$job/job.json"
test -f "$job/spec.json"
test -d "$job/deps"
case "$dest" in "$job/"*) exit 2;; esac
case "$dest" in *.cms) ;; *) exit 2;; esac
test ! -e "$dest"
tmp="$(mktemp -d "$RUNNER_TEMP/pinned-public-checkpoint-cert.XXXXXXXX")"
partial="$dest.partial"
trap 'rm -rf -- "$tmp"; rm -f -- "$partial"' EXIT
cert="$tmp/checkpoint-recipient.pem"
curl --fail --silent --show-error --max-time 30 --location \
  'https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/9a50ada79f1e160026cb8c22a9b9cabe0152b90c/batch/checkpoint-recipient.pem' \
  --output "$cert"
printf '%s  %s\n' '4247bf146763a0f731502bfc5085320522a3ddd5311fd1185fb9df6d79d2c52a' "$cert" | sha256sum --check --status
openssl x509 -in "$cert" -noout >/dev/null
mkdir -p "$(dirname "$dest")"
# No plain archive on shared paths, logs, cache, or upload. The compressed bytes
# stream directly to CMS GCM for the pinned authorized recipient.
tar --exclude='./.run.lock' -C "$job" -cf - . | zstd -q -2 -T2 | \
  openssl cms -encrypt -aes-256-gcm -binary -stream -outform DER -out "$partial" "$cert"
test -s "$partial"
mv -- "$partial" "$dest"
sha256sum -- "$dest" | awk '{print "Native-only CMS digest:", $1}'
