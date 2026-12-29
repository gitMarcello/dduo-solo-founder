[**EN · English**](update.md) · [IT · Italiano](update.it.md)

# Update and rollback

Updates are explicit. The user chooses a reviewed repository revision and asks
Codex or Claude to install that version for the current project. dDuo never
downloads or activates a release in response to a project server, dashboard or
hook message.

After one confirmation, the installer verifies the package, protects projects,
prepares the runtime side by side and updates the selected adapter transactionally.
It opens Setup unless `--no-setup` or `--headless` is selected. Follow the
[reload steps for your client](installation.md#required-handoff).

## Node.js security prerequisite

For CVE-2026-111497, use a stable Node.js release in one of these lines:
22.23.4 or newer in 22.x, 24.22.1 or newer in 24.x, or 26.12.1 or newer in 26.x.
Older and unlisted release lines, including 18.x and 20.x, are rejected by the
installer before it changes local state. Uninstall and explicit snapshot
recovery remain available even with an old Node runtime.

First update Node on each workstation and memory host, then run the explicitly
selected dDuo installer **using that patched executable**. Updating a PATH alias
alone does not repair existing hooks: their commands contain the absolute Node
path selected during installation. The dDuo update regenerates those commands
and rebuilds local project images. Verify the installed adapter, reload the client
and verify the active dashboard image contains
Brotli 1.2.1 or newer. A VPS must be updated on that host as well. This change
does not automatically install Node or alter a third-party client's runtime.

The Python memory API does not install a Brotli decoder. The JavaScript hook
wrappers do not decompress input; requiring a patched runtime prevents retaining
the vulnerable dependency even on those paths. See the
[Node.js advisory](https://nodejs.org/en/blog/vulnerability/october-2026-security-releases)
and [Brotli fix](https://github.com/google/brotli/releases/tag/v1.2.1).

## Agent Plugins update boundary

The revision contains the portable package and native Codex/Claude adapters
under `it.dduo.client-support/`. `PLUGIN_ROOT` follows the installed package;
client-scoped `PLUGIN_DATA` is never project memory, Work, credentials or backup
authority. Updating the standard package does not enable unsupported clients.

## Data safety

The Beta migration is additive for authoritative project data. It preserves
project identity, profile revisions, Plans, Tasks, artifacts, raw turns,
segments, consolidated memories, memory revisions, sleep jobs, observability,
team state, outbox events and backup records. Version 0.2 adds Sprint records,
membership and versioned closure history without assigning existing tasks to
invented sprints. Unfinished tasks without a sprint remain in Backlog;
`done`/`cancelled` tasks without a sprint remain in legacy History. Epics remain
project-wide and completed Plans remain available in history. Existing memory
text is not rewritten.

The semantic task and memory collections remain derived data, separately
versioned from PostgreSQL. Startup and restore reconcile them with authoritative
rows. Missing, stale or orphaned points are repaired; exact task reads and
bounded PostgreSQL fallback remain available while reconciliation is pending.

Before replacing a runtime, the installer runs every configured verified
encrypted project backup with trigger `update`. It also stops each registered
local project briefly and creates a private checksummed PostgreSQL/Qdrant volume
snapshot under `~/.config/dduo-solo-founder/upgrade-snapshots/`. This snapshot
is a local rollback safety net, not a substitute for an off-device encrypted
backup.

Snapshot archives are created by the installing OS user with mode `0600`.
Docker reads the stopped source volume read-only and streams the archive to
that file; it never creates a root-owned file in the host snapshot directory.
Tar validation and checksums remain mandatory. If a snapshot fails, recovery
attempts to restart every affected project even if temporary cleanup fails.
An unsuccessful stop blocks snapshotting, including with `--force`.

Project secrets stay under
`~/.config/dduo-solo-founder/project-secrets/<project-id>/`. Compatibility
migrations preserve existing project values and roll back on failure.
Obsolete software registrations and caches are removed only after a successful
installation, never project databases, configuration, backups or Docker volumes.

## Update procedure

1. Commit or otherwise preserve current repository work.
2. Select the exact trusted dDuo repository revision to install.
3. Ask the active Codex or Claude client to update dDuo for this project and
   approve the one aggregate install action.
4. Complete only the actions still shown by Setup.
5. Let the agent run `check_setup`; do not accept a success claim without that
   result.
6. Quit and reopen Codex Desktop, start a new CLI session or reload the
   VS Code window. Open a new chat in the same folder.
7. Verify memory status and Work before deleting any rollback snapshot.

An API compatibility response can tell the user that the client is too old,
but it cannot perform steps 2–6 or choose a source revision.

For a VPS runtime update use `node bin/install.mjs --headless --yes` from the
selected release with the server's `--project-root`. For a remote workstation
use its selected adapter with `--no-setup`, preserve its existing binding and
verify authenticated remote readiness. Neither path needs local Docker on a
remote workstation. A change to the server endpoint follows `remote-rebind`,
not project initialization.

## Roll back safely

1. Ask the active agent to diagnose the update. It must request explicit
   confirmation before changing local data.
2. Reinstall the intended prior dDuo revision through the same explicit
   installer.
3. If application rollback is insufficient, restore the last verified
   `.dduobackup` archive using its separate recovery key.
4. For an immediate local volume rollback, use the verified upgrade snapshot:

   ```bash
   node bin/install.mjs --restore-upgrade-snapshot <snapshot-directory> \
     --project-root <project-directory> --yes
   ```

5. If you reinstalled the client, follow the
   [reload steps](installation.md#required-handoff). Open a fresh project chat.

The snapshot command verifies its manifest and archive checksums before
replacing only the named project's PostgreSQL and Qdrant volumes. Use the
encrypted Full Recovery Bundle when the host itself is uncertain or the
project must be recreated on another computer or VPS.

Full Recovery Bundle v2 includes allowlisted project secrets, a project-scoped
file-backed Codex credential when available, a remote device token when
explicitly applicable, and pending project hook/MCP state. It excludes the
installed plugin package, client registrations, `~/.ssh`, arbitrary home files,
OS keychains and its own recovery key. Restoring one project therefore cannot
change the plugin installation used by another project.

<a id="why-codex-restart-and-a-fresh-session-are-mandatory"></a>
## How the client loads an update

Codex Desktop caches plugins across chats. Quit and reopen the app before
starting a new chat. Both CLIs load the revision in a new session. In VS Code,
reload the window and start a graphical chat. This keeps the whole conversation
and its saved turns on one release.

See [Client binding and explicit updates](client-binding-and-updates.md) for
package and binding contracts.
