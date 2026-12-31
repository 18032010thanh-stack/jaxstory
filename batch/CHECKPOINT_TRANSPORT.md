# Outbound-only checkpoint transport (no runner secret)

Public-safe source recipes, localized dialogue and rendered review outputs may be published as authorized; avoid publishing raw source video, raw restricted face/rig assets, or packed native checkpoints containing such data. This batch uses an optional one-way public certificate solely to protect exact private job checkpoint bundles leaving GitHub. The owner does not need to create or enter a secret. Runner decrypts nothing: it builds transiently from existing authorized source pins. No private key is present in the repository, workflow, log or artifact.

On the authorized runner, for an exact job tar archive with private native/deps, stream to file then encrypt before upload (prefer bounded chunks):

```sh
openssl cms -encrypt -binary -aes-256-gcm -in private-job.tar -outform DER -out private-job.tar.cms batch/checkpoint-recipient.pem
sha256sum private-job.tar.cms
```
Upload ONLY .cms and separately authorized public-safe receipt/output, never plaintext tar. A root-held private recovery key decrypts after authenticated artifact transport; compare receipt hashes and restore actual job per system. GCM encryption/decryption tested on a synthetic text fixture, no production input. For stage persistence across approval, same GitHub runner may retain transient exact native until scoped Root/QA approval; no need to place key on runner. Never claim decrypted job without actual digest verification.
