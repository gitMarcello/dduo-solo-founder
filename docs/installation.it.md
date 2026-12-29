[EN · English](installation.md) · [**IT · Italiano**](installation.it.md)

# Installazione

Per un nuovo progetto locale, apri la cartella in Codex o Claude Code e
incolla il [prompt di installazione](../README.it.md#installa-dduo-per-questo-progetto).
Se hai ricevuto un [invito](remote-teams.it.md#invite-a-project-member), segui
le istruzioni nella copia autorizzata del progetto. L’agente ti chiede una
conferma per installare dDuo. Setup mostra i passaggi ancora necessari.
Tieni le credenziali fuori dalla chat.

## Prima di iniziare

- **Sul computer** servono macOS o Windows nativo, Git, il client scelto e
  Node.js 22.23.4+, 24.22.1+ o 26.12.1+ nelle rispettive serie.
  Per una nuova installazione da terminale o in VS Code installa prima la CLI
  ufficiale dello stesso client. La sola estensione non basta. Chi usa già
  Codex Desktop può mantenere il runtime scelto.
- **Per la memoria locale** avvia Docker Desktop. Con le impostazioni predefinite
  servono una chiave API OpenAI per gli embedding e un abbonamento Codex o Claude
  per il consolidamento. Consulta [costi](pricing.it.md) e [trattamento dei dati](privacy.it.md).
- **Per un progetto condiviso** Docker e le credenziali che servono a elaborare
  i ricordi sono sul server. Ti serve l’accesso al tuo client di chat.
- **Per una nuova VPS Linux** prevedi almeno 1 vCPU, 1 GiB di RAM fisica,
  2 GiB di swap persistente su disco e 5 GiB liberi per Docker dopo lo swap.
  La radice del sistema e Docker devono condividere il filesystem. Se manca
  lo swap servono 7 GiB liberi prima di iniziare. Segui la [procedura VPS](platform-support.it.md#first-installation-directly-on-a-vps)
  prima di cambiare il server che gestisce le scritture.

Dopo l’installazione segui i [passaggi per il tuo client](#required-handoff).
In VS Code è necessaria una [verifica nella chat grafica](vscode-lifecycle-validation.it.md).

<a id="select-the-path-from-the-request"></a>
## Scegliere il percorso dalla richiesta

Non c'è un wizard aggiuntivo né una preferenza locale/remoto globale:

- **Nuovo progetto locale:** usare il [prompt del README](../README.it.md#installa-dduo-per-questo-progetto)
  e completare Setup.
- **Nuovo progetto direttamente su VPS:** creare lì la prima memoria, poi
  collegare il computer. Seguire la [sequenza headless](platform-support.it.md#first-installation-directly-on-a-vps).
- **Progetto remoto esistente:** usare l'invito del gestore nel checkout Git
  autorizzato, senza attivare memoria locale.
- **Progetto esistente da spostare su VPS:** seguire il
  [trasferimento in due fasi](remote-teams.it.md#move-the-authoritative-memory).
  Il primo locale→VPS usa `remote-bind` con il nuovo token gestore; i computer
  già remoti usano `remote-rebind` con i token dispositivo esistenti.

<a id="start-with-the-canonical-prompt"></a>
## Partire dal prompt canonico

I prompt fissati alla release in [README.it.md](../README.it.md) e
[README.md](../README.md) sono la fonte unica da copiare.

Node.js 22.23.4+, 24.22.1+ o 26.12.1+ e Git servono anche ai collaboratori remoti. L'installer prepara
`uv`, verifica il pacchetto e installa l'adapter scelto. Sulla VPS usare
`node bin/install.mjs --headless --project-root <CHECKOUT-SERVER> --yes` per
il runtime senza adapter o browser. Sul computer remoto usare
`--only codex --surface cli --no-setup` o l'equivalente Claude, poi `remote-bind`
o `remote-join`. Usare `--surface vscode` per l'estensione ufficiale IDE oppure
`--surface desktop` per Codex Desktop. Al collaboratore remoto serve il client
di chat, non un login locale per il sonno. L'installer non installa Docker né
le CLI standalone.

<a id="instructions-for-the-installing-agent"></a>
## Istruzioni per l'agente che installa

Il pacchetto Agent Plugins 1.0 condivide `plugin.json`, `skills/` e `mcp.json`.
L’installer aggiunge l’adapter scelto da `it.dduo.client-support/`.
Solo Codex e Claude Code dispongono di adapter. Installare l’eventuale CLI
mancante solo con l’autorizzazione dell’utente.

Leggere questa guida e [SECURITY.it.md](../SECURITY.it.md). Spiegare brevemente
cosa aggiunge dDuo e quali prerequisiti mancano, quindi raccogliere una conferma.
Usare un checkout temporaneo della release esterno al progetto dell'utente;
installare soltanto il client supportato in uso con la radice effettiva del
progetto. Preservare memorie e binding esistenti e scegliere il percorso dalla
richiesta. Identificare famiglia client e superficie effettiva; se la richiesta
non le chiarisce, fare una sola domanda concisa prima di procedere. Un terminale
VS Code non dimostra che la chat usi l'estensione. Passare `--only` e `--surface`
coerenti con la scelta.

Negli aggiornamenti riusare profilo client ed eseguibile gestiti. Per un profilo
personalizzato scelto esplicitamente usare `--client-config-dir <PERCORSO-ASSOLUTO>`
e, se serve, `--client-executable <PERCORSO-ASSOLUTO>`. Lo scope deve coincidere
con `CODEX_HOME` o `CLAUDE_CONFIG_DIR` del client attivo: non registrare un altro
profilo in silenzio. `--client-probe-executable` è solo diagnostico, mai il runtime
del sonno o una prova della chat grafica.

Per il setup locale riusare i componenti già pronti. Se esiste una chiave OpenAI
locale, chiedere in chat se usare la stessa o inserirne un'altra: solo dopo la
scelta copiarla nelle impostazioni private del nuovo progetto, senza condividerne
memorie o database. Se è tutto pronto, attivare senza aprire pagine; altrimenti
aprire dDuo Setup solo per le azioni mancanti, incluse nuove credenziali private
e approvazione nativa degli hook. Non chiedere
segreti o lavoro da terminale in chat. Non aggirare consensi nativi. Applicare il
[passaggio specifico per superficie](#required-handoff). Verificare la readiness e
indicare solo la prossima azione necessaria se manca qualcosa. Rispondere
sinteticamente nella lingua dell'utente.

<a id="what-setup-does"></a>
## Cosa fa Setup

La pagina locale appartiene all'agente host persistente dDuo. Richiede solo
le azioni mancanti:

1. Avviare Docker Desktop per la memoria locale.
2. Salvare la chiave OpenAI embeddings nella directory privata del progetto
   sotto `~/.config/dduo-solo-founder/project-secrets/` (permessi directory
   `0700`, file `0600` sui sistemi POSIX).
3. Completare il login ufficiale Codex **oppure** Claude per il consolidamento
   sull'host. Ne basta uno; la prima chat supportata del progetto stabilisce la
   preferenza. La fiducia degli hook Codex resta una decisione separata del
   client quando Codex è installato.
4. Installare facoltativamente la telemetria Claude.
5. Attivare la cartella e aprire Work.

Le credenziali inserite tramite Setup privato restano fuori da Git e dai
contenuti condivisi. Questo non maschera segreti incollati in chat o Work:
vedere [Privacy](privacy.it.md).
La telemetria Claude preserva la status line precedente e la richiama con il
payload originale. Registra numeri attribuibili, non trascrizioni; non blocca
prompt né modifica il lifecycle.

<a id="join-an-existing-remote-project"></a>
## Entrare in un progetto remoto esistente

Il gestore crea un invito da **Team** o con
`dduo-solo-founder team-invite --display-name "<NOME>" --language it`.
La dashboard usa la lingua EN/IT selezionata. Il prompt indica release, un
progetto, endpoint HTTPS e codice monouso, mai credenziali VPS o provider.
Il descrittore codificato mantiene nomi ed endpoint come dati, non sintassi shell.

L'agente lo usa nel checkout Git autorizzato. `remote-join` crea token privato
e binding remoto senza Docker. Sostituisce un descrittore locale soltanto per
lo stesso identico progetto; altri progetti ed endpoint remoti restano intatti.
L'accesso Git va concesso separatamente.

Il manuale autenticato viene precaricato per i guasti; un errore cache avvisa
senza annullare l'accesso. L'agente apre la dashboard con
`dduo-solo-founder dashboard --tab tasks --project-root .`, usando un link
browser riutilizzabile per sette giorni, mai il bearer permanente nell'URL.
I link restituiti in chat danno lo stesso accesso diretto. Vedere [Progetti remoti e team](remote-teams.it.md)
per comandi di hosting, invito e trasferimento.

L'installazione usa le dipendenze bloccate della distribuzione verificata.
Runtime e registrazioni client tornano insieme allo stato precedente in caso
di errore; le migrazioni database no. Gli stack locali registrati ricevono
snapshot pre-upgrade; tornare al vecchio software può richiedere un ripristino
dati verificato. Vedere [Aggiornamento](update.it.md).

Gli aggiornamenti richiedono richiesta esplicita e revisione scelta. Il server
non può scaricare o attivare codice client. Memoria, Work e credenziali restano
separati dal pacchetto e da `PLUGIN_DATA`, che appartiene al singolo client.

<a id="required-handoff"></a>
## Passaggio alla nuova sessione

Dopo installazione o aggiornamento completare soltanto i consensi nativi
effettivamente offerti dal client attivo, quindi seguire il passaggio pertinente:

- **Codex Desktop:** chiudere completamente e riaprire l'app, poi aprire una nuova
  chat del progetto. La sola nuova chat non ricarica il pacchetto.
- **CLI Codex o Claude Code:** avviare una nuova sessione CLI nello stesso progetto.
- **Estensione ufficiale Codex o Claude Code per VS Code:** ricaricare la finestra
  VS Code, poi aprire una nuova conversazione grafica nello stesso progetto.
  Una sessione CLI nel terminale non verifica la chat grafica.

In Codex Desktop il percorso di consenso verificato è **Settings > Hooks > dDuo
Solo Founder > Review > Trust all**. Nella CLI Codex usare `/hooks` se la versione
offre la revisione nativa. Il percorso di consenso Codex IDE non è verificato:
usare solo l'interfaccia effettivamente offerta dall'estensione. Se manca,
dichiarare il limite e fermare l'accettazione IDE; non inventare menu o approvare
da un'altra superficie. La readiness del runtime non certifica il lifecycle IDE.
Attivare un progetto senza installazione/aggiornamento richiede soltanto una
nuova chat/sessione.

Un profilo vuoto chiede una volta scopo, obiettivi, principi, stato e attività;
l'invito riusa il profilo condiviso. Passi successivi facoltativi: mostrare
contesto e fonti, trasformare una priorità in Plan/Task o aprire Work. Non
vengono creati dati demo o tour obbligatori.

<a id="normal-operation"></a>
## Uso ordinario

SessionStart avvia lo stack locale isolato o contatta l'autorità remota
approvata; i prompt recuperano contesto e Stop salva i turni completati.
I link Work includono l'identità progetto. Non servono operazioni terminale.

Durante guasti di rete/server il client può usare l'ultimo manuale autenticato,
conservato privatamente per progetto, checkout e dispositivo. Memoria e Work
correnti possono mancare; non parte uno stack sostitutivo. Errori di
autorizzazione, revoca o aggiornamento obbligatorio non usano il fallback.

Per diagnosi o riparazione esplicita usare `setup`, `doctor`, `status` e
`memory-status`. La telemetria Claude si ripara da `setup` e rimane sul
computer di ciascun collaboratore.
### Nome del progetto

Chiedi in chat «Rinomina questo progetto in …», oppure clicca direttamente sul
nome nella dashboard. Può farlo il gestore dell’infrastruttura. Cambia solo il
nome visualizzato: repository, identità, memoria e link restano invariati. Il
nome sul server è autorevole; l’etichetta iniziale nella configurazione locale
non annulla la rinomina durante avvio o ripristino.
