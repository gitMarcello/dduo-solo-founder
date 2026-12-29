[**EN · English**](README.md) · [IT · Italiano](README.it.md)

# ![dDuo Solo Founder · Beta 7 — A project outlasts a single chat.](docs/assets/solo-founder.en.svg)

**dDuo Solo Founder** gives **Codex and Claude Code** a separate memory for each
project. Start a new chat, pick up unfinished work and trace a decision back to
the conversations where it changed.

> **A real project · What can we discard when someone scans again?**
>
> Only the draft. Saves the user has already confirmed must finish.
> After three months of changes to a mobile app’s camera, Solo Founder supplied
> the updated rule to a new chat.

<details>
<summary>How we verified recall</summary>

We checked **15 revisions** of one memory about the camera against
20 exchanges across 11 conversations from July 23 to October 25, 2026.
On October 28, revision 15 appeared in the context supplied to a new chat.
Verifying that the app follows the rule takes a separate test of the save process.

This anonymized example comes from an internal project and predates Beta 7.

</details>

## Start here

[Beta 7 is open source](https://github.com/gitMarcello/dduo-solo-founder/releases/tag/v0.2.0-beta.7).
You can [install it in your own project](#install-dduo-for-this-project) without an invitation
or [host memory on a VPS](#remote-projects). To [join a shared project](#join-a-shared-project), use the manager’s invitation.

By default, even with local memory, the host needs **a Codex or Claude
subscription** to consolidate memories and **an OpenAI API key** for embeddings.
Embeddings let dDuo search by meaning and are billed by usage.
[Costs and estimates](docs/pricing.md)

<details>
<summary>Requirements and what leaves your computer</summary>

Local memory requires macOS or native Windows, Git, a [supported Node.js version](#requirements),
Docker Desktop and your chosen client. For a new CLI or VS Code installation, install
the matching standalone CLI first. [Check client support](docs/platform-support.md)

Your computer or server stores the project memory. By default, OpenAI receives
search queries and text for indexing. To update memories, dDuo sends conversation
turns, relevant memories and selected excerpts from project materials to Codex or Claude.
[Data handling and off-record mode](docs/privacy.md#what-leaves-the-host)

</details>

### Install dDuo for this project

Open **your project folder** in Codex or Claude Code and paste this message.

```text
Install this plugin in this project and guide me through setup:
https://github.com/gitMarcello/dduo-solo-founder/tree/v0.2.0-beta.7
```

The assistant follows the [installation instructions](docs/installation.md#instructions-for-the-installing-agent)
and [security guide](SECURITY.md). If you need to sign in or grant permissions,
it guides you through Setup. Enter credentials only in the private setup flow.
After installation, [reload your client](docs/installation.md#required-handoff)
and start a new chat in the same project.

<details>
<summary>Install dDuo from the terminal for Codex CLI or Claude Code</summary>

Run these commands from your project folder. `--yes` confirms installation.
For Claude Code, replace `--only codex` with `--only claude`.

**macOS**

```bash
dduo_install_dir="$(mktemp -d)" &&
git clone --depth 1 --branch v0.2.0-beta.7 https://github.com/gitMarcello/dduo-solo-founder.git "$dduo_install_dir" &&
"$dduo_install_dir/install.sh" --only codex --surface cli --project-root "$PWD" --yes
```

**Native Windows · PowerShell**

```powershell
$dduoInstallDir = Join-Path ([IO.Path]::GetTempPath()) ("dduo-" + [guid]::NewGuid())
git clone --depth 1 --branch v0.2.0-beta.7 https://github.com/gitMarcello/dduo-solo-founder.git $dduoInstallDir
if ($LASTEXITCODE -eq 0) {
  node (Join-Path $dduoInstallDir 'bin/install.mjs') --only codex --surface cli --project-root (Get-Location).Path --yes
}
```

</details>

Already using dDuo? See [updates and rollback](docs/update.md) or [uninstalling dDuo](docs/uninstall.md).

## What you get

- **Memories that evolve.** During “sleep,” a process inspired by human memory
  consolidation, dDuo reviews completed exchanges. When a decision changes,
  you can inspect the new rule alongside earlier revisions.
- **Continuity across clients.** Codex and Claude Code can retrieve relevant
  memories from the same project. Each project has its own storage.
- **Organized work.** Plan in chat, group tasks into Epics and schedule Sprints.
  Keep your working agreements in a versioned manual, on your own or with a team.
- **A project dashboard.** Inspect sources, open tasks, context supplied to the
  assistant and usage. Project managers can create encrypted recovery backups.

Try it with a decision you’ve already revised. After consolidation, start a new
chat and ask “Which rule applies now? Show me the source and what changed.”
Compare the answer with the revision history in the dashboard.

## Requirements

| Where you work | What you need |
| --- | --- |
| Computer | macOS or native Windows, Git, Codex or Claude Code and Node.js 22.23.4+, 24.22.1+ or 26.12.1+ within those release lines. The installer sets up `uv`. |
| Local memory | Docker Desktop must also be running. |
| VPS memory | Linux with systemd, Docker Compose, Git, Node.js and a CLI for consolidation. One lightly loaded project needs 1 vCPU, 1 GiB RAM, 2 GiB persistent disk-backed swap and 5 GiB free Docker storage after swap. |

Each additional project needs its own RAM and storage. The Beta supports the Codex and Claude Code CLIs.
For Codex Desktop, follow the [client reload steps](docs/installation.md#required-handoff).
VS Code extensions still need [verification in a graphical chat](docs/platform-support.md).

## Remote projects

### Join a shared project

Use the manager's one-time invitation in place of the local installation prompt
in your authorized Git checkout. You need your own chat client access.
Docker, the embeddings key and the consolidation subscription stay on the
server. Git access is separate. Keep [remote dashboard links](docs/remote-teams.md#invite-a-project-member) private.
Anyone with a link has your permissions until it expires, up to seven days after creation.

<details>
<summary>Create the first memory directly on a VPS</summary>

Follow the [headless VPS guide](docs/platform-support.md#first-installation-directly-on-a-vps) or paste this message in the project chat.

```text
Set up this project's first dDuo memory directly on a VPS and connect this
computer remotely. Preserve any existing memory, check the server requirements
and follow the procedure below. Ask only for missing details and decisions.
https://github.com/gitMarcello/dduo-solo-founder/blob/v0.2.0-beta.7/docs/platform-support.md
```

</details>

<details>
<summary>Move an existing dDuo project to a VPS</summary>

Paste this message in the existing project’s chat. Use private channels for
credentials. Off-record turns remain in the audit log and encrypted backups.

```text
Move this project's existing dDuo memory to a shared VPS. Before handling
infrastructure credentials, enable and verify off-record capture. Verify a
recovery backup, keep credentials private and maintain one writable memory.
Follow this release's transfer and recovery procedures. Ask only for missing
details and necessary decisions.
https://github.com/gitMarcello/dduo-solo-founder/blob/v0.2.0-beta.7/docs/remote-teams.md
https://github.com/gitMarcello/dduo-solo-founder/blob/v0.2.0-beta.7/docs/backup-and-recovery.md
```

</details>

## Verification and documentation

The [Beta 7 test report](https://github.com/gitMarcello/dduo-solo-founder/pull/10)
describes the local macOS checks and simulated clients. The [cross-client test](tests/test_cross_client_e2e.py)
checks memory delivery with simulated search results. Measuring answer quality
on real projects requires a separate evaluation.

- [Complete guide](docs/complete-guide.md) · [Installation](docs/installation.md) · [Troubleshooting](docs/troubleshooting.md)
- [Memory engine](docs/memory-engine.md) · [Architecture](docs/architecture.md) · [Sprints, backlog and history](docs/work.md)
- [Remote projects and teams](docs/remote-teams.md) · [Client binding](docs/client-binding-and-updates.md) · [Backup and recovery](docs/backup-and-recovery.md)
- [Security](SECURITY.md) · [Privacy](docs/privacy.md) · [VS Code acceptance checks](docs/vscode-lifecycle-validation.md)
- [Contributing and running tests](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Apache License 2.0](LICENSE)
