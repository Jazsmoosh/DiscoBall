# Security hardening baseline

This document describes the opt-in protections introduced in this branch.
This is not yet a production deployment specification.

## UI authentication

The dashboard previously had no authentication. Set `UI_AUTH_TOKEN` to a
long, random secret to require HTTP Basic authentication for the dashboard
and `/api/status`. Username is `discoball`; password is the value of
`UI_AUTH_TOKEN`.

The liveness endpoints `/healthz` and `/api/health` remain unauthenticated
to support health checks. When no `UI_AUTH_TOKEN` is provided, existing
behavior is retained for compatibility, **not** because public exposure is
safe.

**Important:** Basic authentication does not encrypt traffic. Do not expose
this directly to the Internet. Prefer a private LAN or a VPN and, for remote
access, an HTTPS reverse proxy with its own authentication and access controls.

Generate a long secret using your operating system's secure random source.
Provide it through a protected environment file or Docker secret management;
avoid putting it in shell history or source control. Access to Docker
configuration generally permits reading environment secrets.

## File integrity

`FILE_ACTION=hardlink` now preserves the source file. If linking fails
(e.g., source and destination on different filesystems), processing records
an error instead of silently moving the source. Filesystem symlink inputs
are refused in hardlink mode.

The existing `move` and `copy` transfer modes are unchanged in this
first pass. Avoid `CONFLICT_POLICY=overwrite` until transactional writes,
symlink/escape defenses, and crash recovery are tested.

## More work before production security signoff

- Add bounded watcher queue and retry journal
- Prevent destination path escapes, symlink abuse, and time-of-check/time-of-use races
- Add atomic, cross-filesystem-safe transfer semantics with rollback
- Pin container base images, dependency ranges and image digests
- Build dedicated non-root image with least-privilege mounts
- Review the earlier ZimaOS docs installer branch and make Compose ownership explicit
- Add full media pipeline integration tests, including runtime comparison via ffprobe
- Replace accidental labels that still say 'MakeMKV output' when the
  deployed watcher actually watches HandBrake's finished output
