# Deployment (NOT deployed. Nothing is published without Yusuf's explicit approval)
One-time bootstrap (needs Yusuf's approval, GitHub access and a repo owner decision):
1. Create public repo yusufnews.github.io under the approved account. Push main.
2. Create orphan branch `data` (empty commit), push it.
3. Settings > Pages > Source: GitHub Actions. Settings > Actions > Workflow permissions: read and write.
4. Run workflow "ingest-and-deploy" manually (workflow_dispatch). Check: run is green, site loads, data/manifest.json fresh.
5. Wait for 2 scheduled runs (cron may be delayed) before calling it automatic.
Rollback: `git revert` the bad commit on branch data (or reset data to a good commit) and re-run the workflow. Daily backup artifacts kept 30 days.
No secrets are used. The built-in GITHUB_TOKEN is enough. Repo and data are public.
Maintenance: Actions schedules in public repos are disabled after 60 days without repo activity; re-enable manually if updates stop.
