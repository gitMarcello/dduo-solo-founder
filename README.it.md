[EN · English](README.md) · [**IT · Italiano**](README.it.md)

# ![dDuo Solo Founder · Beta 7 — Un progetto dura più di una chat.](docs/assets/solo-founder.it.svg)

**dDuo Solo Founder** dà a **Codex e Claude Code** una memoria per ogni progetto.
Quando apri una nuova chat puoi riprendere le attività in corso, ritrovare le
decisioni già prese e risalire alle conversazioni in cui sono cambiate.

> **Un caso reale · Se ripeto una scansione, cosa posso scartare?**
>
> Solo la bozza. I salvataggi già confermati devono arrivare a termine.
> Dopo tre mesi di modifiche alla fotocamera di un’app, Solo Founder ha fornito
> questa regola aggiornata a una nuova chat.

<details>
<summary>Come abbiamo verificato il recupero</summary>

Abbiamo confrontato le **15 revisioni** del ricordo sulla fotocamera con
20 scambi in 11 conversazioni, dal 23 luglio al 25 ottobre 2026.
Il 28 ottobre la revisione 15 era nel contesto fornito alla nuova chat.
Per verificare che l’app rispetti la regola serve un collaudo del salvataggio.

Questo caso interno, qui riassunto in forma anonima, precede la Beta 7.

</details>

## Inizia qui

La [Beta 7 è open source](https://github.com/gitMarcello/dduo-solo-founder/releases/tag/v0.2.0-beta.7).
Puoi [installarla nel tuo progetto](#installa-dduo-per-questo-progetto) senza invito
o [ospitare la memoria su una VPS](#progetti-remoti). Per [entrare in un progetto condiviso](#entra-in-un-progetto-condiviso) usa l’invito del gestore.

Con le impostazioni predefinite, anche in locale, chi ospita la memoria usa
**un abbonamento Codex o Claude** per consolidare i ricordi e **una chiave API
OpenAI** per gli embedding, che permettono di cercare per significato.
Gli embedding si pagano a consumo. [Costi e stime](docs/pricing.it.md)

<details>
<summary>Cosa serve e quali dati escono dal computer</summary>

Per la memoria locale servono macOS o Windows nativo, Git, una
[versione compatibile di Node.js](#requisiti), Docker Desktop e il client scelto.
Per una nuova installazione da terminale o in VS Code serve prima la CLI
ufficiale dello stesso client. [Verifica la compatibilità](docs/platform-support.it.md)

Il tuo computer o server conserva la memoria. Con le impostazioni predefinite
OpenAI riceve le richieste di ricerca e i testi da indicizzare. Per aggiornare
i ricordi, dDuo invia a Codex o Claude gli scambi da elaborare, i ricordi
pertinenti e gli estratti selezionati dei materiali del progetto.
[Trattamento dei dati e modalità off-record](docs/privacy.it.md#cosa-lascia-lhost)

</details>

### Installa dDuo per questo progetto

Apri in Codex o Claude Code **la cartella del tuo progetto** e incolla questo messaggio.

```text
Installa questo plugin nel progetto e guidami nella configurazione:
https://github.com/gitMarcello/dduo-solo-founder/tree/v0.2.0-beta.7
```

L’assistente segue la [procedura di installazione](docs/installation.it.md#instructions-for-the-installing-agent)
e le [indicazioni di sicurezza](SECURITY.it.md). Se manca qualcosa, ti guida in Setup.
Inserisci le credenziali solo nella schermata privata. Poi [ricarica il client](docs/installation.it.md#required-handoff)
e apri una nuova chat nello stesso progetto.

<details>
<summary>Installa dDuo da terminale per Codex CLI o Claude Code</summary>

Esegui i comandi dalla cartella del progetto. `--yes` conferma l’installazione.
Per usare dDuo in Claude Code sostituisci `--only codex` con `--only claude`.

**macOS**

```bash
dduo_install_dir="$(mktemp -d)" &&
git clone --depth 1 --branch v0.2.0-beta.7 https://github.com/gitMarcello/dduo-solo-founder.git "$dduo_install_dir" &&
"$dduo_install_dir/install.sh" --only codex --surface cli --project-root "$PWD" --yes
```

**Windows nativo · PowerShell**

```powershell
$dduoInstallDir = Join-Path ([IO.Path]::GetTempPath()) ("dduo-" + [guid]::NewGuid())
git clone --depth 1 --branch v0.2.0-beta.7 https://github.com/gitMarcello/dduo-solo-founder.git $dduoInstallDir
if ($LASTEXITCODE -eq 0) {
  node (Join-Path $dduoInstallDir 'bin/install.mjs') --only codex --surface cli --project-root (Get-Location).Path --yes
}
```

</details>

Hai già dDuo? Vedi [aggiornamento e ripristino](docs/update.it.md) o [disinstallazione](docs/uninstall.it.md).

## Cosa ottieni

- **Memoria che si aggiorna.** Durante il «sonno», un processo ispirato al
  consolidamento della memoria umana, dDuo rielabora gli scambi conclusi.
  Quando una scelta cambia, puoi consultare sia la nuova regola sia le revisioni precedenti.
- **Continuità tra client.** Codex e Claude Code possono ritrovare nello stesso
  progetto i ricordi pertinenti alla richiesta. Ogni progetto ha archivi separati.
- **Lavoro organizzato.** Dalla chat puoi preparare un piano, raggruppare le
  attività in Epic e organizzare Sprint. Il manuale operativo conserva le
  procedure che usi da solo o con il team.
- **Una dashboard consultabile.** Controlla fonti, attività aperte, contesto
  fornito e consumi. Chi gestisce il progetto può creare backup cifrati.

Per provarlo, scegli una decisione che hai già rivisto. Dopo il consolidamento,
apri una nuova chat e chiedi «Quale regola vale adesso? Mostrami la fonte e
cosa è cambiato». Confronta la risposta con la cronologia nella dashboard.

## Requisiti

| Dove lavori | Cosa serve |
| --- | --- |
| Computer | macOS o Windows nativo, Git, Codex o Claude Code e Node.js 22.23.4+, 24.22.1+ o 26.12.1+ nelle rispettive serie. L’installer prepara `uv`. |
| Memoria locale | Anche Docker Desktop in esecuzione. |
| Memoria su VPS | Linux con systemd, Docker Compose, Git, Node.js e una CLI per il consolidamento. Per un progetto leggero occorrono 1 vCPU, 1 GiB di RAM, 2 GiB di swap persistente su disco e 5 GiB liberi per Docker dopo lo swap. |

Ogni progetto aggiuntivo richiede RAM e spazio propri. La Beta supporta le CLI di Codex e Claude Code.
Per Codex Desktop vedi [come ricaricare il client](docs/installation.it.md#required-handoff).
Le estensioni VS Code richiedono ancora un [collaudo nella chat grafica](docs/platform-support.it.md).

## Progetti remoti

### Entra in un progetto condiviso

Nel checkout Git autorizzato usa l'invito al posto del prompt di installazione locale.
Il codice monouso ti collega alla memoria esistente. Ti servono accessi separati
a Git e al tuo client. Docker e le credenziali per elaborare i ricordi restano sul server.
Tieni privati i [link alla dashboard remota](docs/remote-teams.it.md#invite-a-project-member).
Chi li riceve ha i tuoi permessi fino alla scadenza, al massimo sette giorni dopo la creazione.

<details>
<summary>Crea la prima memoria direttamente su una VPS</summary>

Segui la [procedura VPS senza browser](docs/platform-support.it.md#first-installation-directly-on-a-vps) o incolla questo messaggio nella chat del progetto.

```text
Crea la prima memoria dDuo di questo progetto direttamente su VPS e collega
questo computer da remoto. Preserva eventuali memorie esistenti, verifica i
requisiti del server e segui la procedura indicata. Chiedimi solo dati e decisioni mancanti.
https://github.com/gitMarcello/dduo-solo-founder/blob/v0.2.0-beta.7/docs/platform-support.it.md
```

</details>

<details>
<summary>Sposta un progetto dDuo esistente su una VPS</summary>

Incolla il messaggio nella chat del progetto. Tieni le credenziali fuori dalla chat.
Anche in modalità off-record gli scambi restano nel registro e nei backup cifrati.

```text
Sposta su una VPS condivisa la memoria dDuo esistente di questo progetto.
Prima di trattare credenziali infrastrutturali, attiva e verifica la modalità off-record.
Verifica un backup di recupero, tieni private le credenziali e mantieni
una sola memoria scrivibile. Segui le procedure di trasferimento e recupero
della release. Chiedimi solo dati mancanti e decisioni necessarie.
https://github.com/gitMarcello/dduo-solo-founder/blob/v0.2.0-beta.7/docs/remote-teams.it.md
https://github.com/gitMarcello/dduo-solo-founder/blob/v0.2.0-beta.7/docs/backup-and-recovery.it.md
```

</details>

## Verifiche e documentazione

La [verifica locale della Beta 7](https://github.com/gitMarcello/dduo-solo-founder/pull/10)
descrive le prove su macOS e i client simulati. Il [test tra client diversi](tests/test_cross_client_e2e.py)
controlla la consegna del ricordo con risultati di ricerca simulati.
La qualità delle risposte su progetti reali richiede una valutazione separata.

- [Guida completa](docs/guida-completa-dduo-solo-founder.md) · [Installazione](docs/installation.it.md) · [Risoluzione dei problemi](docs/troubleshooting.it.md)
- [Motore della memoria](docs/memory-engine.it.md) · [Architettura](docs/architecture.it.md) · [Sprint, backlog e storico](docs/work.it.md)
- [Progetti remoti e team](docs/remote-teams.it.md) · [Collegamento dei client](docs/client-binding-and-updates.it.md) · [Backup e recupero](docs/backup-and-recovery.it.md)
- [Sicurezza](SECURITY.it.md) · [Privacy](docs/privacy.it.md) · [Collaudo VS Code](docs/vscode-lifecycle-validation.it.md)
- [Contribuire ed eseguire i test](CONTRIBUTING.it.md) · [Novità](CHANGELOG.md) · [Licenza Apache 2.0](LICENSE)
