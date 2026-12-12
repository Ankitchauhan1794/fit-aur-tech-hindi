# Cloudflare + GitHub dono deploy — setup steps

Project verified 2026-12-12: Direct Upload (source null), production branch main, https://fit-aur-tech-hindi.pages.dev/
Workflow local file updated: .github/workflows/publish.yml mein Wrangler step added (same `site` folder, project fit-aur-tech-hindi, branch main, secrets CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID).
Connector push workflow = 403, isliye workflow file GitHub web editor (signed-in browser) se update karni hai.

## Ankit ke steps (token chat mein mat bhejo)
1. Cloudflare token: https://dash.cloudflare.com/profile/api-tokens -> Create Token -> "Edit Cloudflare Workers" template ya Custom token with Account > Cloudflare Pages > Edit. Token copy karo.
2. Account ID: Cloudflare dashboard -> Workers & Pages -> right side Account ID copy karo.
3. GitHub secrets: https://github.com/Ankitchauhan1794/fit-aur-tech-hindi/settings/secrets/actions -> New repository secret
   - Name: CLOUDFLARE_API_TOKEN, value: token
   - Name: CLOUDFLARE_ACCOUNT_ID, value: account id
4. Workflow update browser se (Muse karega signed-in GitHub mein): https://github.com/Ankitchauhan1794/fit-aur-tech-hindi/edit/main/.github/workflows/publish.yml — local file ka content paste/commit.
5. Manual test: Actions -> Publish daily Web Story -> Run workflow -> date = 2026-12-11 (already published, queue kharch nahi hogi) -> dono sites check.
6. Scheduled test: aaj 2026-12-12 19:00 IST RAM story dono par verify.

Guide: https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/
