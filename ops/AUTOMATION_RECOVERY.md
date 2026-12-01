# SolePick Recipes automation backup and recovery

## Purpose
This repository is the source of truth for the SolePick Recipes publisher. Shopify theme edits, theme duplication, theme publishing, navigation edits, and work on other Shopify stores do not control this GitHub Actions automation.

## Destination and migration-ready configuration
See `ops/automation-lock.json`. The current production store is `0mxbjk-cz.myshopify.com`, with the destination selected through the repository variable `SHOPIFY_STORE_DOMAIN` (this current store remains the fallback). The public domain is `solepick.site`. The destination must contain exactly one dedicated blog with handle `recipes`.

The workflow authenticates to the configured domain and verifies the shop identity and Recipes blog before running the publisher. It must not use the legacy News blog or the VALUTED NEWS store.

## Future Shopify store migration
1. Pause the publisher.
2. Set this repository's Actions variable `SHOPIFY_STORE_DOMAIN` to the new store's exact `name.myshopify.com` domain.
3. Replace repository secrets `SHOPIFY_CLIENT_ID` and `SHOPIFY_CLIENT_SECRET` with the destination store's app credentials.
4. Ensure the destination store has exactly one blog with handle `recipes`.
5. Run `workflow_dispatch` and require the preflight to pass before resuming scheduled publishing.

No workflow source edit is needed for the main publisher. Client ID and secret alone are insufficient without the destination shop domain. Supporting maintenance workflows may have their own store-specific configuration and must be migrated separately if they are used.

## Backup contents
- Main schedule/publisher: `.github/workflows/daily-recipes.yml`
- Recipe worker and quality checks: `recipe_worker.py`, `tests/`, media/video helpers
- Reviewed recipe catalogue and persisted trend additions: `recipes.json`
- Operational recovery notes: `PUBLISHING_RUNBOOK.md`
- Locked store identity and schedule: `ops/automation-lock.json`

Git history is the versioned backup. Restore deleted or damaged files from Git history; do not recreate the recipe catalogue from memory.

## Credentials are deliberately not backed up here
Keep Shopify app credentials only in GitHub Actions repository secrets. Never commit access tokens, client secrets, or private keys. Required secret names and current store details are listed in the repository README and lock file.

## Recovery after a theme/store change
1. If only a theme was changed, do not change this repository, workflow schedule, or Shopify secrets. The publisher is theme-independent.
2. If the Shopify store itself is intentionally migrated, pause publishing first.
3. Update the lock file and the relevant GitHub Actions secrets/workflow store pin in one reviewed change. Update supporting workflows that access Shopify as well.
4. Run the Shopify authentication check and a safe dry-run/test before restoring the schedule.
5. Verify the live blog handle is `recipes` and verify Shopify's saved article body before declaring recovery complete.

## Preserve publishing history
Do not delete or reset `recipes.json`, published-article handles, Shopify's Cairo-day idempotency guard, or image/video uniqueness checks during recovery. A new theme does not require any of these to be reset.

## Never
- Point SolePick workflows at `5xd8ae-md.myshopify.com` or VALUTED NEWS.
- Change the store pin merely because a theme was changed.
- Bypass recipe, image, video, duplicate, or Shopify read-after-write checks.
- Claim publication unless Shopify confirms it.
