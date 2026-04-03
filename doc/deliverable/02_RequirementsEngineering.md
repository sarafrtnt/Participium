# 1) Stakeholders

| ID     | Stakeholder name | Description | Role | Main concerns |
|:-------|:-----------------|:------------|:-----|:--------------|
| STK-01 | Cittadino registrato               | Segnala rapidamente problemi urbani, riceve aggiornamenti sullo stato, interagisce con gli operatori | Utente  principale; inserimento e  tracciamento dei report  |  Privacy, usabilità, anonimato (tutela dell'identità), trasparenza con gli apparati comunali |
| STK-02 | Visitatore (non registrato)                | Sfoglia i report pubblicati senza autenticarsi, visualizza mappe e statistiche, esporta dati | Utente  del portale pubblico in sola lettura  | Trasparenza, accessibilità dei dati |
| STK-03 | Personale Comunale (Ufficio di Verifica)                |    Revisiona le proposte in arrivo; accetta o rifiuta le segnalazioni     | Utente operativo; triage efficiente dei report, categorizzazione chiara, gestione del carico di lavoro  |  Completezza dei dati, qualità delle proproste di segnalazioni            |
| STK-04 | Personale Comunale (Ufficio Tecnico)       | Gestisce le procedure di intervento in base alle segnalazioni ricevute   |  Utente operativo;   visualizzazione organizzata del lavoro assegnato, capacità di aggiornamento e comunicazione dello stato | Completezza e corretto instradamento dei report  |
| STK-05 | Amministratore di Sistema               |  Gestisce operazioni di configurazione della piattaforma e degli account utente, di analisi e manutenzione            |  Admin; stabilità del sistema, accesso ad analisi avanzate, gestione degli account   |  Competenza tecnica e analitica, sicurezza,  , integrità dei dati           |
| STK-06 | Comune di Torino               |  Commissiona e finanzia la piattaforma delle cui operazioni è responsabile          | Proprietario;  migliorare la fiducia pubblica, ridurre i tempi di risposta, dimostrare trasparenza  |    Costi, conformità, percezione pubblica
| STK-07 | Autorità per la  Protezione dei Dati    |   Sovrintende alla gestione dei dati personali |    Ente esterno; garanzia della conformità legale (GDPR) e dei diritti degli utenti| Privacy, consenso, conservazione dei dati |
| STK-08 | Comunità Open-source di Programmatori            |Svilppatori che contribuiscono allo sviluppo del codice e possono estendere o migliorare il software |Collaboratori esterni     |  Qualità del codice, chiarezza e consistenza nella documentazione tecnica, piena adesione ai requisiti di progetto            |
| STK-09 | Amministratore Database    |  Responsabile di gestione, manutenzione e sicurezza del database, e dello storage dei dati            |    Sviluppatore/Staff tecnico | Carico di lavoro, prestazioni delle query, integrità dei dati   |             |
| STK-10 | Associazioni per la tutela delle Disabilità    | Tutelano cittadini con disabilità o specifiche necessità.      |    Ente di Controllo | Accessibilità, efficacia nelle segnalazioni, semplicità d'uso per tutti  gli utilizzatori     |
| STK-11 | Associazioni Ambientaliste   | Monitorano il rispetto e la tutela dell'ambiente e la gestione del verde e dei rifiuti  |    Ente di Controllo | Trasparenza sui dati relativi alle segnalazioni, tempistiche di risoluzione delle segnalazioni e di risposta del Comune |
| STK-12| Altre Amministrazioni Pubbliche             | Replicano il software sviluppato       | Potenziali adottanti del sistema open-source   |  Trasparenza nella documentazione, adattabilità, licenze       |



### Giustificazione e Priorità degli Stakeholder

La gerarchia di priorità degli stakeholder è stata definita analizzando l'impatto dei loro requisiti sulla riuscita del progetto e il loro potere di influenzare il design complessivo del sistema. Inoltre si noti come sia stato deciso di modellare STK-03 e STK-04 come stakeholder separati in quanto ricoprenti ruoli distinti nel ciclo di vita del rapporto: verifica e intervento tecnico. Hanno obiettivi diversi e esigenze informative differenti, che genereranno user story separate e potenzialmente visioni specifiche per ruoli nel sistema.

 


* **Cittadino e Personale Comunale (STK-01, STK-03, STK-04) — [Priorità: MOLTO ALTA]**: Attori principali del sistema. La loro esperienza determina il successo del progetto. 
* **Comune di Torino e Garante Privacy (STK-06, STK-07) — [Priorità: MOLTO ALTA]**: Definiscono i vincoli legali e di progetto. Il mancato rispetto delle norme da essi imposte bloccherebbe il rilascio del software.
* **Associazioni di Tutela (STK-10, STK-11) — [Priorità: MEDIA/ALTA]**: Rendono essenziali i vincoli sull'accessibilità e sono fondamentali per la validazione sociale e l'inclusività del progetto.
* **Amministratori (STK-05, STK-09) — [Priorità: ALTA]**: Sono fondamentali per la continuità operativa e la consistenza dall'applicazione.
* **Community e Altre Pubbliche Amministrazioni (STK-08, STK-12) — [Priorità: MEDIA/BASSA]**: Favoriscono l'evoluzione e riuso del sistema e incentivano ad avere una buona documentazione.
* **Visitatore (STK-02) — [Priorità: BASSA]**: Utente occasionale che giustifica un’interfaccia pubblica semplice ed efficiente.


---

# 2) Context Diagram
![immagine](../../data/img/ContextDiagram.svg)

## Descrizione del Flusso e delle interazioni col Sistema
I Cittadini registrati inviano segnalazioni (composte da coordinate geografiche, descrizioni testuali e foto) al sistema e ricevono in cambio  aggiornamenti in tempo reale e risposte dirette dagli uffici comunali. 
I visitatori navigano nel portale pubblico, consultando la mappa e le statistiche generali senza necessità di autenticazione. 
Il Personale Comunale (uffici di verifica e tecnici) gestisce il flusso operativo inserendo variazioni di stato e note tecniche sulle segnalazioni, comunicando l'avanzamento dei lavori ai cittadini registrati. 
Gli amministratori di sistema gestiscono gli aspetti di configurazione della piattaforma e dei relativi account utente, e accedono ad analisi avanzate sulle statistiche urbane.
A livello di architettura e integrazioni, il sistema si interfaccia con i seguenti servizi esterni:
* servizio di rendering cartografico: fornisce una visualizzazione basata su tasselli ("tile-based") tramite le API di OpenStreetMap, permettendo la geolocalizzazione precisa delle segnalazioni e la consultazione della mappa urbana;

* servizio di consegna via e-mail: agisce come gateway per le comunicazioni in uscita, ed è attivato dal sistema per l'invio del link di verifica dell'identità in fase di registrazione e per il recapito delle notifiche email (secondo le preferenze espresse dall'utente) legate a cambi di stato, nuovi messaggi o iscrizione al portale.

* servizio di archiviazione di file/oggetti (cloud storage): gestisce la persistenza degli allegati fotografici (fino a 3 per segnalazione) e delle immagini del profilo utente, garantendo scalabilità e sicurezza nell'accesso ai file multimediali;

Nota:
nessun servizio di autenticazione o di notifica "in piattaforma" dedicato è presente come sistema esterno perché la base specifica solo la verifica via email per la registrazione: sono componenti core sviluppate internamente, mentre il recapito verso caselle di posta esterne è delegato a un fornitore di servizi email tramite protocollo standard (SMTP/API). Qualora in una futura versione venisse introdotto un fornitore di identità di terze parti (ad esempio, OAuth), allora apparirebbe come un sistema esterno nel context diagram.

---

# 3) Interfaces

| ID    | Interface | Actor       | Physical interface | Logical interface |
|:------|:----------|:------------|:-------------------|:------------------|
| IF-01 | Interfaccia Web Cittadini | Cittadino registrato| Dispositivo Mobile/PC + Internet (HTTPS-TLS) | Interfaccia Web Responsive: consente login, l'invio di segnalazioni, il caricamento di foto, il monitoraggio dello stato, notifiche, messaggi, e la gestione del profilo. 
| IF-02 | Interfaccia Web Visitatori | Visitatore | Dispositivo Mobile/PC + Internet (HTTPS-TLS) | Responsive Web GUI (pubblica): vista mappa, lista dei rapporti, filtraggio, statistiche, esportazione CSV.
| IF-03 | Pannello Operativo Uffici | Personale Comunale | PC + rete interna/Internet (HTTPS-TLS)  | Dashboard Web dell'operatore: gestione interna di coda di revisione, aggiornamenti di stato, assegnazione, respingimento con motivazione esplicita o chiusura dopo la risoluzione dei report, e al coordinamento delle comunicazioni con i cittadini. |
| IF-04 | Console di Amministrazione | Amministratore di Sistema | PC + rete interna/Internet (HTTPS-TLS)  | Dashboard Web centrale: configurazione delle logiche di sistema, gestione dei permessi e degli account, e generazione di analisi dettagliate sui dati raccolti. | |
| IF-05 | Servizio Mappe Interattive | Servizio Mappe (OpenStreetMap) | Rete Internet | Tile HTTP API: servizi cartografici per la visualizzazione della mappa cittadina e gestione dei servizi di localizzazione per trasformare le coordinate GPS in indirizzi civici. |
| IF-06 | Interfaccia e-mail | Servizio di consegna via e-mail | Internet (HTTPS) | Protocollo SMTP/API: notifiche email in uscita attivate da cambiamenti di stato, nuovi messaggi e verifica della registrazione, assicurando una consegna sicura dei contenuti. |
| IF-07 | Archiviazione di file/oggetti | Servizio Archiviazione Cloud | Rete cloud  (HTTPS/TLS) | REST API: caricamento (PUT) e recupero (GET) di allegati fotografici dei rapporti (massimo 3 per rapporto) e immagini di profilo. |
---


# 4) Personas

| ID     | Name | Role | Background / Context | Goals | Constraints | Devices / Usage setting | Accessibility / Additional needs |
|:-------|:-----|:-----|:---------------------|:------|:------------|:------------------------|:---------------------------------|
| PER-01 | Elena V.| Cittadina attiva | 29 anni, architetto. Si sposta in bici. Nota spesso buche o piste ciclabili ostruite durante il tragitto casa-lavoro. | Inviare una segnalazione in meno di 60 secondi; tracciare l'avanzamento di più segnalazioni sulla mappa | Poco tempo a disposizione; distrazioni ambientali (traffico); fastidio per procedure di login lunghe. | Smartphone | Interfaccia intuitiva ed reattiva, navigazione chiara,  precisione e chiarezza della mappa|
| PER-02 | Alessia M.| Cittadino (Genitore) | 35 anni, insegnante. Frequenta i parchi gioco con i figli; segnala attrezzature rotte o situazioni di degrado. | Garantire la sicurezza degli spazi per bambini; ricevere avvisi quando il parco viene messo in sicurezza. | Forte preoccupazione per la privacy (non vuole che i figli appaiano nelle foto);  | Smartphone; spesso scrive con una mano mentre tiene d'occhio i bambini. | Navigazione fluida; affidabilità servizio e-mail; opzione di anonimato pubblico |
| PER-03 | Domenico F. | Commerciante Locale | 50 anni, titolare di un negozio in centro. Segnala problemi di illuminazione o rifiuti davanti alla sua vetrina. | Risoluzione rapida per non danneggiare il decoro e l'immagine della sua attività commerciale. |  Desidera un canale di comunicazione diretto con l'operatore. Si affida principalmente alla visualizzazione tramite tabella | Smartphone nel punto vendita; Laptop aziendale per controllare lo storico delle risposte. | Notifiche push immediate per ogni cambio di stato della segnalazione. |
| PER-04 | Will T. | Nuovo Residente / Studente | 24 anni, studente straniero. Vive a Torino da un anno; parla italiano base ma preferisce l'inglese. | Visita per la prima volta il portale; viasualizza problemi vicino alla residenza universitaria. | Barriera linguistica; non conosce bene i nomi delle vie (si affida totalmente alla mappa). | Smartphone con piano dati limitato; necessità di caricamenti immagini ottimizzati. | Icone grafiche intuitive per la scelta delle categorie. |
| PER-05 | Maria L. | Cittadina Anziana | 72 anni, ex impiegata. Ha poca dimestichezza con le applicazioni moderne. | Segnalare problemi di marciapiedi sconnessi per prevenire cadute proprie o dei vicini. | Difficoltà con termini tecnici; preferisce procedure guidate passo dopo passo. | Tablet di vecchia generazione o PC Desktop; connessione Wi-Fi domestica. | Interfaccia  semplificata; terminologia comune. |
| PER-06 | Luca S. | Cittadino con disabilità motoria | 34 anni. Si muove in sedia a rotelle. Segnala barriere architettoniche e rampe danneggiate. | Ricercare e filtrare le segnalazioni in base alla categoria di interesse; identificare ostacoli| Difficoltà fisica nel manovrare lo smartphone mentre è in movimento con la carrozzina. | Smartphone montato su supporto meccanico; Laptop con tecnologie assistive a casa. | Comunicazione efficiente delle segnalazioni; Integrazione comandi da tastiera e navigazione semplificata |
| PER-07 | Giulia M. | Operatrice Comunale | 42 anni, dipendente comunale. Gestisce le segnalazioni in arrivo e interagisce con gli utenti| Validare le segnalazioni con precisione; aggiornare lo stato delle segnalazioni accettate | Stress da alto volume di dati in ingresso; deve rispettare tempi di risposta stretti. | PC con doppio monitor in ufficio; connessione stabile. | dashboard con visualizzazione aggregata. |
| PER-08 | Roberto D. | Dirigente | 50 anni, responsabile comunale. Effettua decisioni sulla configurazione dell'applicazione | Monitorare i tempi medi di risoluzione; individuare le zone della città con più criticità ricorrenti. | Necessità di sintesi e dati aggregati; deve produrre report chiari per la Giunta Comunale. | Laptop aziendale; Tablet durante i meeting istituzionali. | Visualizzazioni grafiche interattive (grafici); esportazione dati in formato CSV. |

---

# 5) User Stories

| ID    | Persona/Role | User story (As a… I want… so that…) |
|:------|:-------------|:------------------------------------|
| US-01 | Visitatore (PER-04)| Come visitatore, voglio creare un account e verificare la mia email così da poter inviare e monitorare report. |
| US-02 | Cittadino  (PER-01, PER-02, PER-03, PER-05) | Come cittadino registrato, voglio poter fare il login all'applicazione per utilizzare le funzioni riservate ai cittadini registrati.|
| US-03 | Cittadino  (PER-01, PER-02, PER-03, PER-05) | Come cittadino registrato, voglio inviare una segnalazione selezionando una località sulla mappa, aggiungendo un titolo, una descrizione, una categoria e fino a 3 foto, così da poter notificare al comune un problema urbano. |
| US-04 | Cittadino (PER-03) | Come cittadino registrato, desidero scambiare messaggi diretti con un operatore comunale sulla pagina di dettaglio, per poter fornire ulteriori informazioni o ricevere chiarimenti, in merito ad una segnalazione specifica.  |
| US-05 | Cittadino (PER-02) | Come cittadino registrato, voglio poter contrassegnare la mia segnalazione come anonima affinché la mia identità e la mia privacy siano protette nelle visualizzazioni pubbliche del portale. |
| US-06 | Cittadino (PER-03) |Come cittadino registrato, voglio seguire un rapporto presentato da un altro cittadino per ricevere aggiornamenti sulla sua evoluzione e su problemi che sono di mio interesse. |
| US-07 | Cittadino (PER-03) | Come cittadino registrato, voglio consultare lo stato attuale e la storia dei miei rapporti per poterne monitorare i progressi. |
| US-08 | Cittadino (PER-01) |Come cittadino registrato, voglio ricevere notifiche in-platform quando cambia lo stato di una segnalazione che ho inviato o seguito, così da monitorare l'evoluzione del problema senza dover controllare manualmente il sito. |
| US-09 | Cittadino (PER-01) |Come cittadino registrato, voglio ricevere opzionalmente notifiche via email oltre a quelle in-platform, così da essere notificato anche quando non sto usando la piattaforma. |
| US-10 | Cittadino (PER-01, PER-02, PER-03, PER-05) | Come cittadino, voglio gestire le mie preferenze (notifiche e-mail, foto profilo, username) così da personalizzare la mia esperienza d'uso sulla piattaforma. |
| US-11 | Cittadino (PER-01, PER-02, PER-03, PER-05) | Come cittadino registrato, voglio poter eliminare l'account in qualsiasi momento per tutelare la mia privacy quando decido di non utilizzare più il servizio. | 
| US-12 | Visitatore (PER-04) | Come visitatore, voglio visualizzare tutte le segnalazioni pubblicate sulla mappa così da capire istantaneamente quali problemi interessano una determinata zona. |
| US-13 | Visitatore (PER-03, PER-04) | Come visitatore, voglio filtrare e ordinare la lista dei rapporti per categoria, stato e periodo di tempo, così da poter trovare rapidamente le informazioni rilevanti. |
| US-14 | Visitatore (PER-04) |Come visitatore, voglio visualizzare la pagina dettagliata di un rapporto così da poterne leggere la descrizione completa, le foto, la posizione e gli aggiornamenti di stato.|
| US-15 | Visitatore (PER-04) |Come visitatore, desidero consultare le statistiche pubbliche sul numero di segnalazioni per categoria e tendenze nel tempo, così da poter valutare la reattività del comune.|
| US-16 | Visitatore (PER-04) |Come visitatore, voglio esportare la lista dei report in formato CSV così da poter effettuare un'analisi offline o condividere i dati. |
| US-17 | Operatore Comunale (PER-07) | Come operatore comunale, voglio accettare un rapporto e assegnarlo all'ufficio tecnico competente affinché venga instradato per l'intervento avviando operativamente la gestione del problema. |
| US-18 | Operatore Comunale (PER-07) | Come operatore comunale, voglio respingere una segnalazione con una motivazione esplicita scritta così da informare il cittadino sul perché la sua richiesta non è stata accettata.|
| US-19 | Operatore Comunale (PER-07) | Come operatore comunale, voglio visionare la coda dedicata delle segnalazioni in sospeso, così da poterle riesaminare e gestire le nuove in modo efficiente, approvando solo quelle conformi e scartando i duplicati o i contenuti inappropriati.|
| US-20 | Operatore Comunale (PER-07) |Come operatore comunale, voglio inviare un messaggio a un cittadino riguardo al suo rapporto per poter chiedere chiarimenti o comunicare i risultati. |
| US-21 | Operatore Comunale (PER-07) |Come operatore comunale, voglio aggiornare lo stato di una segnalazione (Pending Approval, Assigned, In Progress, Suspended, Rejected, Resolved) in modo che cittadini vengano automaticamente informati dei progressi. |
| US-22 | Amministratore (PER-08) | Come amministratore, voglio gestire i ruoli e i permessi degli account così da garantire che solo il personale autorizzato acceda alle funzioni di gestione interna. |
| US-23 | Amministratore (PER-08) | Come amministratore, voglio accedere a statistiche private così da effettuare analisi avanzate e monitorare l'efficienza complessiva del sistema producendo report di gestione. |
| US-24 | Amministratore (PER-08) | Come amministratore, voglio configurare i parametri del sistema (es. modificare le categorie di segnalazione disponibili) così da adattare la piattaforma alle nuove necessità comunali. |

---
Nota: La mappatura delle Personas sulle User Stories segue un principio di rilevanza funzionale e gerarchia dei ruoli: il ruolo "Cittadino Registrato" include intrinsecamente tutte le funzionalità accessibili a quello del "Visitatore". Pertanto, le storie associate al Visitatore sono estendibili a tutte le Personas rappresentanti cittadini  (da PER-01 a PER-06).
Tuttavia, viene indicata solo la Persona "primaria" che meglio rappresenta il bisogno specifico (es. PER-04 per la navigazione esplorativa).
Dunque, l'associazione di una specifica Persona a una User Story non ne indica l'esclusività, ma evidenzia il profilo utente che trae il massimo vantaggio da quella funzionalità o che presenta i vincoli più stringenti per la sua progettazione (es. PER-06 per l'accessibilità dei filtri).


# 6) Functional Requirements (FR)

| ID | Requirement statement (The system shall…) | Priority | User story ID | Notes |
|:---|:---|:---|:---|:---|
| FR-01 | Il sistema deve permettere a un visitatore la registrazione di un account cittadino fornendo nome, cognome e-mail e completando con la successiva verifica dell'identità tramite link inviato via e-mail. | Critica | US-01 | Supporta le interfacce IF-01 e IF-06. |
| FR-02 | Il sistema deve permettere a un cittadino registrato di accedere con le proprie credenziali (username e password).| Critica | US-02 | Garantisce l'accesso e l'uso delle funzionalità specifiche della piattaforma. |
| FR-03 | Il sistema deve permettere a un cittadino registrato di gestire preferenze per la personalizzazione del proprio account (username, foto profilo opzionale, impostazioni notifiche). | Alta | US-10 | Supporta l'interfaccia IF-01. |
| FR-04| Il sistema deve permettere a un cittadino  registrato di richiedere l'eliminazione immediata dell'account con conseguente eliminazione dei dati personali dal database. | Alta | US-11 | Essenziale per garantire la tutela dei dati personali (GDPR). |
| FR-05 | Il sistema deve permettere a un cittadino registrato di abilitare o disabilitare le notifiche via email. | Media | US-09, US-10 | Supporta le interfacce IF-01 e IF-06. |
| FR-06 | Il sistema deve consentire a un cittadino registrato l'inserimento di una segnalazione completa di titolo, descrizione testuale e categoria predefinita. | Critica | US-03 | Funzionalità core del sistema |
| FR-07 | Il sistema deve permettere a un cittadino registrato di allegare fino a un massimo di 3 fotografie per ogni singola segnalazione inviata. | Alta | US-03 | Rispetta il vincolo di progetto sugli allegati |
| FR-08 | Il sistema deve integrare le mappe di OpenStreetMap per consentire a la geolocalizzazione del problema, la cui posizione deve essere memorizzata in termin i di coordinate di latitudine e longitudine, tramite selezione sulla mappa. | Alta | US-03, US-12 | Supporta l'interfaccia IF-05. |
| FR-09 | Il sistema deve permettere a un cittadino registrato di contrassegnare una segnalazione come anonima, nascondendo l'identità nelle viste pubbliche. | Alta | US-05 | L'identità resta visibile solo agli uffici competenti, affinché l'identità digitale del cittadino venga protetta. |
| FR-10 | Il sistema deve mostrare le segnalazioni approvate sia su una mappa interattiva che in una visualizzazione tabellare strutturata. | Alta | US-12, US-14 | Accessibile sia a cittadini che visitatori (IF-01, IF-02). |
| FR-11 | Il sistema deve fornire filtri di ricerca per categoria, stato della segnalazione e intervallo temporale di inserimento. | Alta | US-13 | - |
| FR-12 | Il sistema deve fornire una pagina di dettaglio per ogni segnalazione che mostri foto, posizione, stato corrente e storico degli aggiornamenti. | Alta | US-07, US-14 | - |
| FR-13 | Il sistema deve gestire i passaggi di stato delle segnalazioni (Pending, Assigned, In Progress, Suspended, Rejected, Resolved). | Alta | US-19, US-21 | Fondamentale per monitorare il cambiamento di stato di una segnalazione. |
| FR-14 | Il sistema deve inviare notifiche (in-app ed email) agli utenti segnalanti e a coloro che hanno scelto di "seguire" una segnalazione. | Media | US-06, US-08, US-09 | Implementa il servizio di tracciamento attivo delle segnalazioni. |
| FR-15 | Il sistema deve consentire lo scambio di messaggi testuali diretti tra il cittadino segnalante e gli operatori comunali. | Alta | US-04, US-20 | Supporta la comunicazione tra utente e operatore. |
| FR-16 | Il sistema deve permettere l'esportazione dei risultati delle ricerche filtrate in formato CSV. | Media | US-16 | Per trasparenza e analisi dati offline. |
| FR-17 | Il sistema deve generare statistiche pubbliche aggregate per categoria e trend temporali (giorno/settimana/mese). | Media | US-15 | Visualizzazione tramite grafici e tabelle. |
| FR-18 | Il sistema deve fornire agli operatori una coda di moderazione per approvare, respingere o richiedere modifiche alle nuove segnalazioni. | Alta | US-18, US-19 | Fondamentale per permettere all'operatore di filtrare le richieste. |
| FR-19 | Il sistema deve obbligare l'operatore a inserire una motivazione testuale esplicita in caso di rifiuto di una segnalazione. | Alta | US-18 | Garantisce la trasparenza e il feedback verso il cittadino. |
| FR-20 | Il sistema deve permettere l'assegnazione delle segnalazioni validate agli uffici tecnici comunali competenti per l'intervento. | Alta | US-17 | Fondamentale per la comunicazione e il coordinamento per la risoluzione dei problemi urbani. |
| FR-21 | Il sistema deve fornire all'amministratore strumenti per la gestione degli account utente e l'assegnazione dei ruoli. | Alta | US-22 | Supporta l'interfaccia IF-04. |
| FR-22 | Il sistema deve generare report privati avanzati per l'amministratore. | Media | US-23 | Fondamentale per l'analisi dell'utilizzo della piattaforma da parte degli utenti. |
| FR-23 | Il sistema deve permettere all'amministratore la configurazione delle categorie di segnalazione disponibili nel sistema. | Media | US-24 | Aumenta la flessibilità e la portabilità del software. |


---

# 7) Non-Functional Requirements (NFR)

| ID     | Category | Requirement statement | Metric / Target | Verification                           | Priority | Notes |
|:-------|:---------|:----------------------|:----------------|:---------------------------------------|:---------|:------|
| NFR-01 | Scalabilità | Il sistema deve supportare la crescita del numero di utenti senza degradazione dei servizi principali. | Supporto per 50.000 utenti registrati e 500 sessioni attive simultanee. | Stress test per misurare i tempi di risposta sotto picco. | Alta | Fondamentale per l'estensione del servizio a tutta l'area metropolitana di Torino. |
| NFR-02 | Sicurezza | Tutte le comunicazioni tra client e server devono essere cifrate per prevenire intercettazioni. | Protocollo HTTPS con TLS 1.3; assenza di vulnerabilità critiche | Scansione automatizzata tramite tool di sicurezza. | Alta | Protegge i dati sensibili forniti in fase di registrazione. |
| NFR-03 | Accessibilità | La piattaforma deve essere fruibile da persone con disabilità, garantendo l'inclusività. | Conformità allo standard di inclusività. | Valutazione dell’accessibilità attraverso test con strumenti di assistenza e verifiche automatizzate. | Alta | Requisito critico per soddisfare le necessità di PER-06 e PER-05. |
| NFR-04 | Usabilità | L'interfaccia deve essere intuitiva e semplice anche per gli utenti inesperti. | Tasso di successo dell'invio segnalazione > 90%. | Test: Sessioni di testing con utenti reali su task specifici. | Alta | Include un design per l'uso efficace su smartphone in mobilità PER-01. |
| NFR-05 | Compatibilità | Il sistema deve garantire un rendering corretto e funzionale sui browser web moderni. | Supporto ufficiale per le ultime 2 versioni di Chrome, Firefox, Safari ed Edge. | Test di compatibilità automatizzati su diverse versioni di browser e OS. | Alta | Assicura che la piattaforma sia accessibile indipendentemente dal dispositivo scelto. |
| NFR-06 | Prestazioni | I tempi di caricamento delle componenti grafiche non devono scoraggiare l'utente all'uso immediato. | Tempo di caricamento mappa e visualizzazione tabellare 3 secondi su rete 4G/5G. | Test delle prestazioni tramite specifici DevTools | Alta | Essenziale per il contesto d'uso descritto per PER-01. |
| NFR-07 | Affidabilità | Il servizio deve garantire il funzionamento continuo per permettere segnalazioni di emergenza in ogni momento. | Uptime del 99.5% su base mensile (esclusi periodi di manutenzione comunicati). | Revisione dei log di monitoraggio del server e servizi di controllo dell'uptime | Alta | Garantisce la disponibilità del servizio 24 ore su 24 per tutti i cittadini. |
| NFR-08 | Privacy | Il sistema deve proteggere l'identità di chi segnala nelle visualizzazioni aperte al pubblico. | Anonimizzazione nelle API di sola lettura. | Test di conformità sui database di sola lettura per verificare che non si possa risalire all'identità dell'utente. | Alta | Risponde direttamente alle preoccupazioni di privacy di PER-02 e delle normative sulla privacy |
| NFR-09 | Riservatezza | La messaggistica tra utenti e Comune deve essere accessibile esclusivamente alle parti coinvolte. | Gestione degli accessi tramite assegnazione di permessi per ruolo, con verifiche a livello di database. | Test di sicurezza mirati sull’accesso ai contenuti riservati e verifica dei permessi utente. | Alta | Protegge le comunicazioni dirette, soddisfando le richieste delle persone PER-03, PER-07. |
| NFR-10 | Portabilità | Il software deve essere facilmente adottabile da altre Pubbliche Amministrazioni come soluzione open-source. | Installazione completa tramite Docker in ambiente cloud in meno di 30 minuti. | Esecuzione guidata della procedura di deploy su un ambiente cloud di test. | Media | Il codice deve seguire standard di qualità elevati per favorire il riuso e la collaborazione. |
| NFR-11 | Manutenibilità | L'architettura deve permettere l'aggiunta di nuove funzioni senza compromettere la stabilità del sistema. | Copertura dei test unitari > 75% del codice sorgente. | Report generato da strumenti di analisi statica del codice | Media | Facilita l'integrazione di futuri aggiornamenti o moduli aggiuntivi richiesti dal Comune. |
| NFR-12 | Accuratezza | La geolocalizzazione deve essere sufficientemente precisa per guidare gli interventi sul campo. | Scarto massimo di 5 metri tra la posizione reale rilevata dal servizio mappe (OpenStreetMap) e il marker sulla mappa. | Validazione sul campo tramite dispositivi mobili e confronto con coordinate reali. | Alta | Necessario affinché PER-07 possa assegnare con precisione l'intervento agli uffici. |
