# Studio automation

Use [the Python and GitHub Actions workflow](PIPELINE.md) for production. No persistent service is required.

## Optional n8n build check

The studio works without a separate service. Use this [inactive, manual workflow](n8n-readonly.json) only if an internal [self-hosted Community Edition](https://docs.n8n.io/deploy/host-n8n/community-edition-features/) instance is already available at no extra cost. Check the [license](https://github.com/n8n-io/n8n/blob/master/LICENSE.md) for your use. Hosting, uptime and updates are the operator's responsibility.

Import the JSON from a file and select **Execute workflow**. Inspect the last node. It reads the ten latest public runs on render/studio, keeps the newest matching scenes.yml run and shows its commit, status, elapsed seconds and report link. The time spans creation to last update, including queue time. A missing match, API error or anonymous rate limit needs manual checking in Actions. The workflow has no credentials, polling, webhook, media transfer, dispatch, retry, notification or publish step. A successful run can be a preview. Open the linked summary and check the requested scope, visual contacts, mix and delivery digest separately.

Run `node studio/automation/check-monitor.cjs` to validate the request and the Code node against fixture responses. Pass a saved public GitHub runs response as the last argument to test a real result. The public response for [EP04 V3.1](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51398704207) returned 217 seconds. The logic was checked outside n8n. Import and execution on an n8n server remain untested.

## What saves time

EP04 V3.1 needed [186.11 seconds of picture work](../history/ep04_v31/timing.json) within a 217-second workflow. An additional orchestrator cannot shorten that work. Keep the [selective builder](../SCENES.md) on free GitHub Actions. In the [EP03 benchmark](../history/EP03_BENCHMARK.md), a warm 80-frame edit finished in 48 seconds and an audio edit in 39 seconds, versus 232 seconds for a full build. The numbers depend on the cache and runner.

If a team later needs cross-service notifications, evaluate the [GitHub Trigger](https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.githubtrigger/) with a separately authorized webhook. [GitHub workflow dispatch](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.github/) needs an enabled dispatch event. The current render workflow uses a branch push. Leave dispatch and public releases off for status monitoring.
