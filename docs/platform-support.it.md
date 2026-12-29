[EN · English](platform-support.md) · [**IT · Italiano**](platform-support.it.md)

# Piattaforme e prima installazione su VPS

La release `0.2.0-beta.7` supporta le **CLI** di Codex e Claude Code su macOS e
Windows nativi, con memoria locale o su VPS Linux. Sul computer servono Node.js
22.23.4+, 24.22.1+ o 26.12.1+, Git e il client selezionato; Docker Desktop serve solo per la memoria
locale. Sul server servono Docker/Compose, Git, Node.js 22.23.4+, 24.22.1+ o 26.12.1+ e almeno un client
per il sonno: Codex CLI 0.150.0+ oppure Claude Code.

Su macOS con memoria locale, l'agente host condiviso usa un LaunchAgent
dell'utente. Parte al successivo login e launchd lo riavvia se il processo
termina. Dopo l'aggiornamento, l'installer migra il vecchio processo quando
riavvia i progetti locali. Token e porta vengono letti dai file privati
all'avvio e non compaiono nella configurazione del LaunchAgent. Anche Docker
Desktop deve essere attivo per far funzionare gli stack locali.

## Quale client usi?

| Client su macOS o Windows | Opzione di installazione | Dopo l’installazione o l’aggiornamento |
| --- | --- | --- |
| CLI di Codex o Claude Code | `--surface cli` | Avvia una nuova sessione da terminale nel progetto. |
| Codex Desktop | `--surface desktop` | Chiudi e riapri l’app, verifica i permessi degli hook e apri una nuova chat nel progetto. |
| Estensione Codex o Claude Code per VS Code | `--surface vscode` | Ricarica la finestra e prova una nuova chat grafica. Il collaudo resta necessario. |

Il [resoconto della Beta 7](https://github.com/gitMarcello/dduo-solo-founder/pull/10)
descrive le prove locali su macOS con client simulati. Per verificare un client
reale, controlla il contesto fornito alla nuova chat e accertati che lo scambio
concluso compaia nel progetto corretto.

Per VS Code ripeti la prova di due scambi descritta qui sotto per ogni versione
dell’estensione e sistema operativo in uso. Il controllo da terminale lascia
la chat grafica da verificare. La procedura copre una copia locale del progetto,
anche se collegata a una VPS. Sono esclusi WSL, Remote SSH e Dev Containers.
dDuo usa la configurazione del client. Non offre una configurazione MCP separata
per VS Code o meccanismi alternativi in assenza degli hook.

## Verificare un’integrazione ufficiale VS Code

Usare un repository vuoto e artificiale con un binding dDuo dedicato. Non usare
mai un progetto o una memoria reali. Annotare versioni di VS Code, estensione e
client, mai account, percorsi personali o testo della chat.

Installare un solo adapter scelto nella configurazione effettiva del client:

```bash
node bin/install.mjs --only codex --surface vscode --project-root <REPOSITORY-TEST> --yes
# Oppure: --only claude --surface vscode
```

`--surface vscode` cambia solo istruzioni e diagnostica: non dimostra che l’IDE
abbia invocato gli hook. Ricaricare la finestra VS Code, completare l’eventuale
approvazione nativa e aprire una **nuova conversazione grafica**. Inserire nella
memoria di test una frase artificiale unica e chiedere una risposta possibile
solo se quella frase è stata iniettata. Completare due turni e verificare che
ognuno venga salvato una sola volta, con evidenze SessionStart,
UserPromptSubmit e Stop della stessa sessione nativa. Eseguire anche un’operazione
MCP e un consolidamento sull’host della memoria. Il template e le regole di esito
sono in [validazione lifecycle VS Code](vscode-lifecycle-validation.it.md).

## Windows

Da PowerShell si può invocare direttamente lo stesso installer:

```powershell
node "<CARTELLA-RELEASE-DDUO>/bin/install.mjs" --only codex --project-root "<CARTELLA-PROGETTO>" --yes
```

Usare `--only claude` per Claude Code. Per un computer da collegare alla VPS
aggiungere `--no-setup`, poi collegare il progetto o accettare l'invito.
`install.ps1` delega a questo installer. Il runtime usa la cartella nativa
`Scripts`, gli eseguibili `.exe` e i wrapper `.cmd`; gli hook Codex usano Node
e non richiedono `/bin/sh`. WSL è un ambiente Linux separato.

Su Windows nativo verifica installazione, aggiornamento, ripristino, MCP e
hook. Registra le versioni di Windows e del client provate. Setup controlla
l’accesso, i permessi degli hook e Docker o il server remoto. Con account
simulati restano da verificare l’abbonamento e i consensi nell’app.

<a id="first-installation-directly-on-a-vps"></a>
## Prima installazione direttamente su VPS

Questo percorso crea la prima memoria del progetto sulla VPS. Controllare prima
i checkout autorizzati sul computer e sul server per individuare binding e
memoria esistenti. Una memoria esistente va preservata: usare il suo invito o
il [trasferimento dell'autorità](remote-teams.it.md#move-the-authoritative-memory).
Un repository da solo non implica che esista già una memoria; copiare un
descrittore configurato non equivale a inizializzare un progetto nuovo.

L'agente esegue i passaggi con l'autorizzazione del gestore all'installazione e
all'accesso al server. I membri ordinari non amministrano la VPS. Il
[prompt nel README](../README.it.md) è la richiesta breve da incollare in chat.

## 1. Preparare il server

Usare un account Linux persistente con servizi utente systemd, accesso a
Docker/Compose, Git, Node.js 22.23.4+, 24.22.1+ o 26.12.1+ e Codex CLI 0.150.0+ oppure Claude Code.
L'installer dDuo installa `uv`; non installa Docker, Node.js, Git né i client
per il sonno.

Qualsiasi provider VPS è accettabile. Per un progetto poco carico servono
1 vCPU, 1 GiB di RAM fisica, 2 GiB di swap persistente su disco e 5 GiB liberi
nello storage Docker dopo lo swap. Root e Docker devono condividere il
filesystem. Senza swap servono 7 GiB liberi prima di crearne 2 GiB. L'agente
configura lo swap mancante e ne verifica attivazione e persistenza. Ogni
progetto aggiuntivo richiede risorse per un altro stack completo.

Se manca, abilitare linger per l'account di servizio tramite l'operazione
amministrativa `loginctl enable-linger <UTENTE-VPS>`, poi verificare
`systemctl --user status` da quell'account. Conservare l'accesso SSH durante la
configurazione del firewall. Esporre soltanto SSH e le porte HTTPS necessarie,
non PostgreSQL, Qdrant, API interna o bridge host.

## 2. Installare soltanto il runtime server

Eseguire dal checkout autorizzato del progetto sulla VPS:

```bash
dduo_install_dir="$(mktemp -d)"
git clone --depth 1 --branch v0.2.0-beta.7 https://github.com/gitMarcello/dduo-solo-founder.git "$dduo_install_dir"
node "$dduo_install_dir/bin/install.mjs" --headless --project-root "$PWD" --yes
```

`--headless` o `--only core` installa il runtime senza adapter né browser.
Se serve, aggiungere al PATH la directory eseguibili indicata. Tenere il
checkout temporaneo della release separato dal progetto.

Eseguire il controllo dei prerequisiti:

```bash
dduo-solo-founder remote-preflight
```

Verifica Linux/systemd, linger, Docker, RAM, CPU, swap attivo su disco e spazio
Docker. Non crea un progetto e non configura lo swap. Risolvere ogni errore
prima di inizializzare; il successo non certifica ancora progetto o HTTPS.

## 3. Creare l'identità e configurare privatamente le credenziali

Nel checkout del progetto sulla VPS:

```bash
dduo-solo-founder init --headless --yes --project-root .
```

Se manca la chiave embeddings, il comando crea identità e archivio privato dei
segreti, restituisce `setup_required` con l'ID progetto e termina con codice
`5`. È uno stato intermedio previsto: non apre un browser e non ha completato
l'inizializzazione del database. Non nascondere errori diversi né dichiarare
pronto il progetto.

Proseguire con input privato e un login ufficiale in abbonamento:

```bash
dduo-solo-founder configure-openai --project-root .
dduo-solo-founder login-codex --device-auth --project-root .
# Oppure, se il progetto userà Claude per il sonno:
# dduo-solo-founder login-claude --project-root .
dduo-solo-founder init --headless --yes --project-root .
```

Il primo comando chiede la chiave senza mostrarla e la salva fuori da Git.
Scegliere uno dei due login: Codex si autentica nella directory privata del
progetto, Claude nella propria configurazione privata; il gestore completa
l'autorizzazione ufficiale indicata da quel processo. La prima chat supportata
del progetto registra il provider preferito per il sonno; ogni passaggio
verifica il login sulla VPS e può usare l'altro abbonamento già verificato
solo se il preferito non è disponibile prima dell'output del modello. Chiave, codici
di login e output di autenticazione restano fuori dalla chat e dai log
condivisi. Un progetto nuovo non ha una sessione dDuo da rendere off-record:
usare input privato senza inventare un ID. Per sessioni già inizializzate che
trattano credenziali infrastrutturali vale la procedura off-record verificata
in [Progetti remoti e team](remote-teams.it.md#host-a-project-on-a-vps).

L'ultimo `init` verifica le credenziali, costruisce lo stack VPS isolato e crea
la riga Project. “Servizi locali” significa locali alla VPS, non al computer.
`start` riprende uno stack ma non sostituisce l'inizializzazione.

## 4. Attivare e verificare HTTPS

Acquisire privatamente l'output seguente: il primo avvio stampa il token iniziale
del gestore.

```bash
dduo-solo-founder remote-host --project-root . --public-ip <IP-PUBBLICO> --owner-name "<NOME-VISIBILE>"
```

È facoltativo `--acme-email <EMAIL>`. Il comando ripete i controlli dei
prerequisiti e del login supportato per il sonno, installa e verifica l'agente utente persistente,
protegge database e servizi, assegna l'autorità al nodo e crea il primo gestore.
Seguire le istruzioni firewall stampate: TCP 443 resta aperta per emissione e
rinnovo dei certificati, insieme alla porta HTTPS assegnata al progetto se
diversa. I progetti successivi usano normalmente una porta stabile fra 24443
e 25442.

Verificare HTTPS pubblico e accesso autenticato alla dashboard. Il risultato di
`remote-host` da solo non verifica firewall esterni, emissione del certificato
e instradamento. Controllare la persistenza dopo un riavvio controllato quando
autorizzato. Configurare, creare e verificare un
[Full Recovery Bundle](backup-and-recovery.it.md), con chiave recuperabile
separatamente. Un progetto nuovo sulla VPS non richiede ricevute di trasferimento
o dismissione di una vecchia autorità.

## 5. Collegare il computer

Installare la stessa release da un checkout temporaneo separato su macOS o
Windows, con `--only codex --no-setup` oppure `--only claude --no-setup` e la
radice effettiva del progetto sul computer. Poi eseguire:

```bash
dduo-solo-founder remote-bind --project-root . --project-id <ID-PROGETTO> --name "<NOME-PROGETTO>" --api-url <URL-API-HTTPS> --dashboard-url <URL-DASHBOARD-HTTPS>
dduo-solo-founder dashboard --tab tasks --project-root .
```

Fornire il token iniziale nel prompt privato, mai come argomento, messaggio di
chat o file Git. Un primo binding non richiede `--replace-existing` né
`remote-rebind`. I binding esistenti vanno preservati usando il percorso di
invito o trasferimento corretto.

Verificare identità, stato autenticato della memoria, Work, dashboard e backup.
Il computer remoto non richiede Docker locale né il login Codex del server.
Con la CLI avviare una nuova sessione. In VS Code ricaricare la finestra e
aprire una nuova chat grafica; l’installazione Codex Desktop mantiene invece le
proprie istruzioni. Verificare gli eventuali consensi nativi ancora richiesti. Gli inviti
si creano con il [flusso Team](remote-teams.it.md#invite-a-project-member).
