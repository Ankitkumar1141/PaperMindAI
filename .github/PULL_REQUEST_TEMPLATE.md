## Summary

<!-- Briefly describe what this PR changes and why. -->

Fixes #<!-- issue number if applicable -->

## Type of Change

- [ ] Bug fix (`fix`)
- [ ] New feature (`feat`)
- [ ] AI / RAG pipeline improvement
- [ ] Refactor / code quality (`refactor`)
- [ ] Tests (`test`)
- [ ] Documentation (`docs`)
- [ ] CI / Deployment (`ci`)

## Verification Checklist

- [ ] Backend lint passes (`cd backend && ruff check app tests scripts`)
- [ ] Backend tests pass (`cd backend && pytest -v`)
- [ ] Frontend typecheck passes (`cd frontend && npm run typecheck`)
- [ ] Frontend tests pass (`cd frontend && npm test`)
- [ ] Frontend production build succeeds (`cd frontend && npm run build`)
- [ ] No API keys, `.env` files, `.db` files, or generated uploads are included
- [ ] Heavy ML dependencies are NOT eager-loaded at FastAPI startup

## Screenshots / Notes (if applicable)

<!-- Add UI screenshots or API output snippets here. -->
