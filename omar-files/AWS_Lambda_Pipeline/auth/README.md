# Authentication service boundary

This directory defines a separate first-party authentication service. It is deliberately
not part of the data-pipeline Lambda package or its CloudFormation stack: the existing
pipeline role must not receive authentication database, KMS signing, or credential
management permissions.

Apply `migrations/001_auth_schema.sql` with a dedicated migration role to PostgreSQL
15+. Use a dedicated runtime role limited to the `auth` schema; never use the RDS admin
or pipeline's read-only role. The migration uses `pgcrypto` only for UUID defaults.

## Token profile

- Access tokens are short-lived JWTs (default 10 minutes), signed with an asymmetric
  KMS/HSM key. Use `RS256` for API Gateway compatibility and expose public keys only at
  `GET /.well-known/jwks.json`.
- Refresh tokens are opaque, random, one-time credentials, never JWTs. Generate a UUID
  selector and a separate CSPRNG 256-bit verifier. Send
  `rt_<base64url(selector-bytes)>.<base64url(verifier)>`; persist the selector as
  `refresh_tokens.id` and only `SHA-256(verifier)` (optionally over a versioned
  KMS-held pepper) as `verifier_hash`.
- Browser refresh tokens belong in a host-only `__Host-` cookie with
  `Secure; HttpOnly; Path=/; SameSite=Lax` (or `Strict`). Keep access tokens only in
  memory: never use localStorage or sessionStorage. Cross-site cookies require
  `SameSite=None; Secure`, exact credentialed CORS origins, Origin/Referer checks, and
  CSRF protection.
- Use `Cache-Control: no-store` on token responses. Never send credentials in URLs or
  log them in telemetry, errors, analytics, or audit metadata.

Access JWTs use `typ: at+jwt` and contain `iss`, UUID `sub`, intended `aud`, `exp`,
`iat`, `nbf`, UUID `jti`, UUID `sid`, `client_id`, `scope`, `authz_version`, and `amr`.
Resource servers pin an algorithm allowlist; validate signature, exact issuer,
audience, type, all time claims, and a maximum token age with <=60 seconds clock skew.
Resolve `kid` only from configured JWKS and reject `none`, duplicate claims, untrusted
`jku`/`x5u`, and oversized tokens. JWTs are readable, so do not include PII or secrets.

## Atomic refresh rotation

Perform the following in one transaction, never as separate read/write operations:

1. Strictly parse the fixed-size token, find the selector, and lock the token and
   session with `SELECT ... FOR UPDATE`.
2. Compare the candidate verifier hash in constant time. A mismatch is an invalid
   credential only; do not revoke a family based merely on a known selector.
3. Check active user, client binding, token/session revocation, token expiry, idle
   expiry, and absolute expiry.
4. For an active token, mark it used, insert one child token, and move the idle expiry
   without exceeding the absolute expiry. Commit before returning new credentials.
5. A correctly authenticated token that was already used or revoked is replay. In that
   transaction call `auth.revoke_session(..., 'refresh_token_reuse')`, audit a
   high-severity event, invalidate the revocation cache, and require login.

The schema's `UNIQUE (parent_token_id)` makes two child tokens impossible under
concurrency. Clients need a single-flight refresh mutex. There is intentionally no
retry grace window: accepting an old token weakens replay detection.

## Revocation and endpoints

`auth.revoke_session` is idempotent and disables a full refresh-token family. Current
logout revokes that family and clears the cookie. Logout-all, password reset, account
disable/deletion, and credential compromise revoke all active families; logout-all also
advances `users.tokens_valid_after`. Permission reductions increment `authz_version`.

Refresh revocation is immediate. Stateless JWT validation can only revoke within the
access-token lifetime. Sensitive APIs must additionally check `sid`,
`tokens_valid_after`, and `authz_version` against a cache backed by PostgreSQL. An SLA
requiring immediate revocation everywhere requires that stateful check everywhere and a
documented fail-closed outage policy.
