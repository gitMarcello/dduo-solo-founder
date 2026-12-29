[EN · English](CONTRIBUTING.md) · [**IT · Italiano**](CONTRIBUTING.it.md)

# Contribuire

dDuo Solo Founder è una memoria Beta isolata per progetto. Limitare il perimetro
delle modifiche, spiegare le scelte e aggiungere test per i rami che riguardano
persistenza, lifecycle client, installazione, recovery o isolamento.

<a id="development-setup"></a>
## Ambiente di sviluppo

Esegui i controlli in locale dalla radice di una copia di prova del repository,
con una home isolata. L’esempio usa Bash, `uv`, una [versione compatibile di
Node.js](docs/platform-support.it.md), npm e Docker Compose. Per i test nel
browser serve Chromium di Playwright. Se manca, esegui `npx playwright install chromium`
nella cartella `frontend` dopo `npm ci`.

```bash
uv sync --frozen --extra dev --extra benchmark
uv run --no-sync ruff check backend tests benchmarks scripts migrations
uv run --no-sync pytest
node --test tests/*.test.mjs
(
  cd frontend &&
  npm ci && npm run lint && npm test && npm run build &&
  npm run test:browser:types && npm run test:browser
)
docker compose config --quiet
```

I test Python impongono almeno il 95% di coverage con misurazione dei branch.
Il frontend ha soglie indipendenti per statement, funzioni, righe e branch.
Le modifiche installer devono preservare dry-run, install/uninstall in home
isolata, rollback transazionale, migrazione delle installazioni precedenti e checksum.
`node scripts/generate-checksums.mjs` si esegue dopo l'ultima modifica sorgente.

Per le modifiche all’installer prova il runtime con dipendenze bloccate,
l’aggiornamento, il ripristino, MCP e gli hook con account simulati. Indica
i sistemi operativi verificati. Su Windows controlla l’avvio nativo di `.exe`,
`.cmd` e degli hook Node. Su VPS Linux verifica `remote-preflight`,
`init --headless`, l’accesso privato in abbonamento e la separazione fra la
configurazione del server e il collegamento del computer.

Le modifiche Sprint devono preservare un solo Sprint attivo, collocazione
esplicita dei task, versioni ottimistiche, ricevute idempotenti e snapshot
compatte immutabili di chiusura. Non assegnare automaticamente task precedenti
e non riscrivere gli esiti passati. Verificare filtri e isolamento nelle letture
esatte, paginate e semantiche, compresi Plan conclusi e storico versionato.

Per le modifiche agli embedding esterni serve anche una prova separata e
autorizzata. `./scripts/e2e-live.sh` usa i client reali di Codex e Claude e
una chiave OpenAI per gli embedding a consumo. All’uscita esegue
`docker compose down -v`. Usa un progetto Compose di prova con volumi dedicati
e una configurazione isolata dei client. Tieni la chiave fuori da Git e dai log.

I test backup coprono cifratura autenticata, archivi malformati, hash completi,
catalogo PostgreSQL, destinazioni fallite, race di generazione e retention.
Non usare archivi di progetti reali come fixture. Il restore deve dimostrare
che le sostituzioni distruttive seguono autenticazione e consenso esplicito.

Il consolidamento deve preservare il singolo batch strutturato, gli ID fonte,
l'unica revisione corrente, l'isolamento task e l'assenza di fallback API
generativa. I test distinguono il client d'origine dall'esecutore del progetto
e non consumano abbonamenti reali nella suite ordinaria. Prima del tag, il
controllo manuale previsto esercita una chat Codex e una Claude tramite lo
stesso esecutore di progetto.

<a id="agent-plugins-contract"></a>
## Contratto Agent Plugins

`plugin.json`, `skills/` e `mcp.json` sono la superficie portabile Agent Plugins
1.0. Applicazione Python e stack Docker sono il runtime condiviso. Non spostare
dati progetto nel packaging. `PLUGIN_ROOT` individua risorse installate in
lettura; `PLUGIN_DATA` non deve diventare memoria, Work, segreti o coordinamento
autorevole fra client.

Codex e Claude Code sono gli unici client Beta supportati. Gli adapter lifecycle
restano sottili sopra runtime e MCP comuni. Modifiche a manifest, hook,
identità client o launcher MCP riguardano compatibilità e permessi e richiedono
revisione e test mirati. Il discovery del manifest non basta a supportare un
altro client: servono adapter e test del suo lifecycle.

Ogni checkout continua a risolvere una sola autorità isolata. Un binding remoto
non crea o interroga un fallback locale. Installer, migrazioni e scorciatoie
non devono far ereditare a un progetto identità, segreti, database, collection
Qdrant o token di un altro.

<a id="beta-releases"></a>
## Release Beta

L'utente sceglie esplicitamente la revisione da installare o aggiornare.
L'API del progetto non può attivare codice sul client. L'installer verifica
checksum e dipendenze bloccate, poi cambia runtime e adapter in transazione;
un errore deve lasciare utilizzabile l'installazione precedente.

Prima di creare un tag Beta:

1. Aggiornare tutte le versioni, incluse le immagini dei due README in `docs/assets/`,
   il changelog e la presentazione bilingue in
   `.github/release-notes/<VERSION>.md`. La pubblicazione legge le note
   dall'archivio verificato, non dai riepiloghi automatici delle PR.
2. Rigenerare `checksums.sha256` dopo l'ultima modifica.
3. Eseguire i controlli completi backend, frontend, Compose, pacchetto e installer.
4. Validare `plugin.json`, `mcp.json` e Skill distribuita.
5. Esercitare l'installer in una home isolata e verificare rollback e migrazione
   transazionale dei segreti delle installazioni precedenti.

L'accettazione Beta comprende installazione pulita, aggiornamento, nuova chat
Codex e nuova sessione Claude. I test nativi automatici usano account sintetici:
indicare separatamente prove reali di abbonamento, consenso e VPS pubblica per
ogni OS effettivamente provato. Setup verifica i prerequisiti del deployment;
la promozione stabile richiede comunque l'accettazione con client reali.

`VERSION` deve coincidere con il tag senza `v` iniziale; gli artefatti immutabili
derivano da quel commit verificato. Dopo l’aggiornamento seguire le
[istruzioni per il client scelto](docs/installation.it.md#required-handoff)
per ricaricare plugin, hook e server MCP.

<a id="pull-requests"></a>
## Pull request

- `main` è protetto: non inviare push diretti, nemmeno da amministratore.
- Usare un branch breve, aprire una PR e mantenerla aggiornata con `main`.
- Prima del merge, eseguire in locale i controlli pertinenti sulla revisione
  della PR. Registrare nella PR comandi, esiti e limiti della verifica.
  Per le candidate seguire la procedura per le release Beta qui sopra.
- Il flusso solo founder non impone un numero minimo di approvazioni.
- Descrivere comportamento visibile e modalità di errore.
- Aggiungere una migrazione Alembic per ogni modifica di schema.
- Non committare credenziali, memorie progetto, volumi o chiavi benchmark.
- Preservare compatibilità Codex/Claude salvo migrazione graduale documentata.
- Le azioni esterne appartengono all'agente attivo, non al runtime dDuo.

Usare titoli commit convenzionali e imperativi. Le vulnerabilità seguono il
processo privato in [Sicurezza](SECURITY.it.md), non le issue pubbliche.
