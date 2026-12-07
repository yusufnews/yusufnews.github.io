# Bootstrap after approval (NOT executed; waiting for Yusuf's explicit go-ahead)

Target: account `yusufnews`, repo `yusufnews.github.io`, URL https://yusufnews.github.io/

## Steps done by Yusuf himself (his account, his email, no secrets shared)
1. Create the GitHub account `yusufnews` (email verification, 2FA recommended).
2. Create an empty PUBLIC repo `yusufnews.github.io` (no README, no license yet).
3. Tell us "account ready".

## Steps we run only after his explicit go-ahead
4. Push main and tags, then create the `data` branch (empty orphan commit).
5. Repo Settings > Pages > Source = "GitHub Actions" (needs repo admin; Yusuf does it, or a token with Pages admin).
6. Settings > Actions > General > Workflow permissions: read-only default is fine (the workflow asks per job).
7. Run the workflow once with workflow_dispatch. Check: log, data branch commit, main unchanged, Pages deployed, https://yusufnews.github.io/ loads data.
8. Run the verification list in docs/VERIFICATION.md (phone, PWA, WhatsApp share).
9. Only then enable the schedule and watch 3 days.

## Token (only if pushing from here is needed)
The workflow itself needs NO token: it uses the built-in GITHUB_TOKEN.
To push the first commit from the sandbox, the simplest zero-token path is for Yusuf to upload/push himself. If he prefers that we push:
- Type: fine-grained personal access token, owner `yusufnews`.
- Repository access: ONLY `yusufnews.github.io`.
- Permissions: Contents = Read and write; Workflows = Read and write (needed to push files under .github/workflows). Metadata read is automatic. Add Pages = Read and write only if we are to set the Pages source via API; otherwise he sets it in the UI.
- Expiry: 7 days. Revoke right after the first push; confirm revocation.
- Entry: vault link only, never in chat. Why GITHUB_TOKEN is not enough: it does not exist until the repo exists and the first workflow is pushed.
- Not verified: whether a fine-grained token can create the repo itself; we do not need that because he creates the repo.
- Never reuse the old deploy-yusufstock-v2 token.
