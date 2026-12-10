# agentes.chat

A Slack/Teams-style workspace where people and AI agents work together. A Bun + Hono + Drizzle server on PostgreSQL,
a Vite + React web app, an Expo phone app and a Tauri desktop app, all AGPL-3.0-only (`LICENSE`, `CONTRIBUTING.md`).

This file is for every coding agent and contributor. Claude Code reads `CLAUDE.md`, which imports this file.

## Commands

`bun run ci:local` (most of CI's checks, on this machine) · `bun test <file>` · `bun run typecheck` · `bun run lint` ·
`bun run format` · `bun run check:boundaries` · `bun run check:licenses` · `bun run db:generate <name>` ·
`bun run docs:env` · `bun run dev`

Run lint, typecheck, the tests you touched and boundaries before calling work done. Tests run on in-memory PGlite and
fakes: no Docker, no local Postgres, no `.env`, no network. Run one test file at a time (`bun test path/to/x.test.ts`);
CI runs the whole suite and is the verdict.

## Where the rest is

- The non-negotiables (one required dependency, the edition boundary, `org_id` everywhere, the Model Gateway, env vars,
  immutable migrations) and the map of where every backend piece lives: `CLAUDE.md`, sections "Non-negotiables" and
  "Map". Read them before changing the server, the engine or a package.
- Architecture decisions: `docs/adr/`. A new decision, or a change to one, gets an ADR.
- Every file is public: no internal planning ids or private docs (`bun run check:boundaries`), and no real people's
  data. Fixtures use made-up names and `example.com` addresses.

## Changing the UI

The product has its own design system: build from its kit, never from generic components. Each folder's rules name the
check that enforces them:

- `packages/ui/AGENTS.md`: the kit, its tokens and its own checks.
- `apps/web/AGENTS.md`: screens, the counters CI holds, the layout checks, states, text, stories, and
  `scripts/ui-check.ts` (what a change adds against the rules).
- `apps/mobile/AGENTS.md`: the phone app and its own kit (`apps/mobile/src/ui`).
- `apps/desktop/AGENTS.md`: the desktop app's windows and the engines they render on.
- `tools/catalog/README.md`: the catalog of every kit part in each of its states, the pictures CI takes of it, and how
  a pull request says which pictures it means to change.

A web change has a phone twin and the other way round: change both, or say why in the pull request
(`.github/PULL_REQUEST_TEMPLATE.md`).

## Commits and pull requests

Conventional Commits with a scope (`feat(web): …`, `fix(engine): …`). Keep pull requests focused, with tests where
behaviour changes. Outside contributions come in under the CLA (`CLA.md`).

## Blezz fork

Respond to Klaus in Brazilian Portuguese. Write technical documentation, commands and identifiers in English.

This is the Blezz fork of `agentes-chat/agentes-chat`. The canonical public source is
`blezzbr/blezz-agentes-chat`, the default working branch is `main`, and the local Git remotes
are `origin` (Blezz) and `upstream` (Agentes.chat). Upstream issues and pull requests remain
upstream. Infrastructure records and private operating details live in the separate
`agentes-chat-gerenciamento` workspace. Read its `AGENTS.md` and runbook before deployment.

### Upstream changes

- Run the [manual upstream sync workflow](.github/workflows/blezz-sync-upstream.yml) on `main`.
  Open the PR from the run summary if organization policy blocks automatic creation.
  Resolve conflicts in the PR branch and use a merge commit. Run the separate
  release workflow after merging. See the [sync runbook](ops/blezz/README.md).

- Base releases on an explicit upstream stable server tag. Read the upstream release notes for
  intermediate versions too when advancing several releases at once. Use that tag's Dockerfile
  and Compose and keep the product diff focused on the changes Klaus requested.
- Check whether each upstream PR is already in the chosen tag before backporting it. Keep local
  backports traceable to their upstream PR and commit and retire duplicate patches when adopting
  a stable version that includes them.
- Update [upstream.json](ops/blezz/upstream.json) with the base revision, server version,
  backports and relevant fixes shipped in the base. The first Blezz release uses upstream
  `v0.1.18`, which includes the Antigravity 1.5.x Lodi fix (#1132 via #1535) and plan connection
  for administrators who manage an agent (#1517). Verify both login and execution when working
  on provider changes.

### Build and delivery

- Run [Publicar imagem Blezz](.github/workflows/blezz-release.yml) on `main`.
  The workflow determines the next `blezz-v<upstream-version>-r<N>` tag,
  starting at `r1` on a new base and incrementing the published revision on the
  same base. Preserve published tags. The server reports the upstream version.
- Review the release preview. Blezz notes come from PRs merged since the previous release,
  excluding upstream sync PRs. Use the optional notes field to replace the automatic list.
  The release includes the full official notes for every published server version adopted
  since the prior base.
- Keep [CI](.github/workflows/blezz-ci.yml) selective by changed area. Documentation-only edits
  should skip the builds. The manual release runs on standard cloud GitHub Actions runners
  for Linux amd64 and arm64.
- Publish tested images to `docker.io/klausgibin/blezz-agentes-chat` using the repository
  secret `DOCKERHUB_TOKEN`. Keep the public image associated with its corresponding source,
  attribution and AGPL license. Never print credentials, copy user data into the fork or image,
  or use a mutable `latest` or `edge` tag for a deployment.
- Verify the published manifest, both architectures, build checks and upstream provenance.
  The GitHub release provides the matching Compose, runner, metadata, image digest and checksums.
  Use [the release and staging runbook](ops/blezz/README.md) for the exact flow.

### Deployment

Validate the release in the separate staging Compose project. Preserve the database and files,
check backup restoration, boot migrations, health and the bundled runner. Real provider sign-in
needs a staging account and a system-mode runner on a separate host or VM because isolation
rules are host-wide. Use manual production promotion with the verified migration and recovery
plan from the management workspace.
