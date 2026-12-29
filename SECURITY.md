# Security Policy

## Supported Versions

Security fixes are applied to the active development branch and `main`.

| Version / Branch | Supported |
|---|---|
| `main` / active release | Yes |
| Older snapshots | No |

---

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a security issue (such as authentication/authorization bypass, cross-tenant data exposure, path traversal, secret leakage, or dependency vulnerability):

1. Use **GitHub Private Vulnerability Reporting** ("Security" tab -> "Report a vulnerability") if enabled on the repository, **or**
2. Contact the maintainer directly via the contact links in [README.md](README.md) with the subject `[SECURITY] PaperMindAI`.

Please include:
- A clear description of the vulnerability and affected files/endpoints.
- Steps to reproduce or a minimal proof of concept.
- Potential impact and any suggested remediation.

You can expect an acknowledgment within **72 hours** and a remediation plan once verified.

---

## Security Design & Maintainer Checklist

PaperMindAI enforces the following controls:

- **Secrets Management:** API keys (`SARVAM_API_KEY`) and `JWT_SECRET` are loaded strictly from environment variables. Production and staging environments refuse startup if `JWT_SECRET` uses the insecure development default or is shorter than 32 characters.
- **Upload Safety:** PDF uploads are streamed to bounded temporary files (`MAX_DOCUMENT_SIZE_MB`), verified by extension, MIME type, `%PDF-` magic header, and page count (`MAX_PDF_PAGES`).
- **Path Traversal Prevention:** `LocalStorageService.resolve_path()` normalizes paths and verifies `target.is_relative_to(base)`.
- **Tenant / Visitor Isolation:** Every database query and FAISS vector index is partitioned by `user_id`, and `X-Visitor-Id` headers are validated against the signed JWT claims.
- **Rate Limiting:** Auth, upload, reprocessing, RAG chat, analysis, translation, TTS, and index rebuild endpoints are protected by sliding-window rate limiting.
