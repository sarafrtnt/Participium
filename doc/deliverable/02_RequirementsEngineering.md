# 1) Stakeholders

| ID     | Stakeholder name | Description | Role | Main concerns |
|:-------|:-----------------|:------------|:-----|:--------------|
| STK-01 | Cittadino (Registrato)                | Inserisce e visualizza segnalazioni e interagisce con la mappa  | Utente     |  Usabilità, Accessibilità, Anonimato (tutela dell'identità), Trasparenza con gli apparati comunali |
| STK-02 | Personale Uffici Comunali                 |   Gestisce e revisiona le segnalazioni nuove e già accettate         | Utente Operativo    |  Completezza dei dati, Correttezza delle segnalazioni, Efficienza           |
| STK-03 | Amministratore di Sistema               |  Gestisce operazioni di configurazione, di analisi e manutenzione            |  Admin   |  Competenza tecnica e analitica, Sicurezza, Stabilità della piattaforma           |
| STK-04 | Comune di Torino               |  Commissiona e finanzia la piattaforma           | Committente     |   Trasparenza, Privacy, Carico di lavoro, Usabilità   
| STK-05 | Garante Protezione Dati personali   |   Garantisce il rispetto del trattamento dei dati personali e della privacy     |    Ente Esterno | Privacy, Conformità alle normative legislative, Sicurezza|
| STK-06| Pubblica Amministrazione             | Replica il software sviluppato       | (Potenziale) Usufruitore     |  Trasparenza nella documentazione, Disponibilità e Portabilità       |
| STK-07 | Comunità Open-source di Programmatori    |  Usufruiscono e contribuiscono allo sviluppo del codice             |Collaboratore     |  Trasparenza nella documentazione, Adesione alle normative e ai requisiti di progetto            |
| STK-08 | Amministratore Database    |  Gestisce il database e lo storage dei dati           |    Programmatore | Carico di lavoro, Costi, Integrità    |
| STK-09 | Visitatore     | Accede alle statische pubbliche senza autenticarsi           |    Utente | Accessibilità, Usabilità              |
| STK-10 | Associazioni per la tutela delle Disabilità    | Tutelano cittadini con disabilità o specifiche necessità.      |    Ente di Controllo | Accessibilità, Efficacia nella segnalazione       |
| STK-11 | Associazioni Ambientaliste   | Monitorano il rispetto e la tutela dell'ambiente   |    Ente di Controllo | Trasparenza sui dati relativi alle segnalazioni, Tempistiche di risoluzione delle segnalazioni   |
| STK-12 | Personale Uffici Tecnici  | Gestisce le procedure di intervento in base alle segnalazioni ricevute   |    Ente Esterno | Correttezza sui dati relativi alle segnalazioni  |


### Giustificazione e Priorità degli Stakeholder

La gerarchia degli stakeholder è stata definita analizzando l'impatto dei loro requisiti sulla riuscita del progetto e il loro potere di influenzare il design complessivo del sistema.

* **Cittadino e Personale Comunale (STK-01, STK-02, STK-12) — [Priorità: MOLTO ALTA]**: Attori principali del sistema. La loro esperienza determina il successo del progetto. 
* **Comune di Torino e Garante Privacy (STK-04, STK-05) — [Priorità: MOLTO ALTA]**: Definiscono i vincoli legali e di progetto. Il mancato rispetto delle norme da essi imposte bloccherebbe il rilascio del software.
* **Associazioni di Tutela (STK-10, STK-11) — [Priorità: MEDIA/ALTA]**: Rendono essenziali i vincoli sull'accessibilità e sono fondamentali per la validazione sociale e l'inclusività del progetto.
* **Amministratori (STK-03, STK-08) — [Priorità: ALTA]**: Sono fondamentali per la continuità operativa e la consistenza dall'applicazione.
* **Community e Altre Pubbliche Amministrazioni (STK-06, STK-07) — [Priorità: MEDIA/BASSA]**: Favoriscono l'evoluzione e riuso del sistema e incentivano ad avere una buona documentazione.
* **Visitatore (STK-09) — [Priorità: BASSA]**: Utente occasionale che giustifica un’interfaccia pubblica semplice ed efficiente.


---

# 2) Context Diagram
![Participium](../../data/img/ContextDiagram.svg)

## Descrizione del Flusso e delle interazioni col Sistema
I Cittadini inviano segnalazioni (composte da coordinate geografiche, descrizioni testuali e foto) al sistema e ricevono in cambio aggiornamenti in tempo reale e risposte dirette dagli uffici comunali. I visitatori interagiscono con la piattaforma filtrando i dati della mappa pubblica e consultando le statistiche generali. Gli Uffici Comunali gestiscono il flusso operativo inserendo variazioni di stato e note tecniche sulle segnalazioni. Gli Amministratori eseguono un'analisi sulle statistiche urbane e definiscono la configurazione del portale.
Inoltre, il sistema scambia dati e token di sicurezza con il Servizio di Autenticazione per garantire accessi protetti, acquisisce le mappe e dati spaziali dal Servizio Mappe per la visualizzazione dei problemi segnalati, trasmette i file multimediali al Servizio di Archiviazione Cloud per una conservazione sicura ed efficiente, inoltra i contenuti di messaggi e avvisi verso il Servizio E-mail e il Servizio Notifiche.

---

# 3) Interfaces

| ID    | Interface | Actor       | Physical interface | Logical interface |
|:------|:----------|:------------|:-------------------|:------------------|
| **IF-01** | **Interfaccia Web Cittadino** | Cittadino | Dispositivo Mobile/PC + Internet (HTTPS-TLS) | **API**: Interfaccia Grafica per utente che permette l'invio e la visualizzazioni di segnalazioni (visualizzazione mappa, account, notifiche).
| **IF-02** | **Pannello Operativo Uffici** | Uffici Comunali | PC + Internet (HTTPS-TLS)  | **API**: Strumento di gestione interna per l'aggiornamento degli stati delle segnalazioni (revisione, intervento, gestione) e il coordinamento delle comunicazioni con i cittadini. |
| **IF-03** | **Console di Amministrazione** | Amministratore | PC + Internet (HTTPS-TLS)  | **API**: Pannello di controllo centrale per la configurazione delle logiche del sistema, la gestione dei permessi e la generazione di analisi dettagliate sui dati raccolti. |
| **IF-04** | **Interfaccia Web Visitatori** | Visitatore | Mobile/PC + Internet (HTTPS-TLS)  | **API (solo lettura)**: Sezione che espone mappe e statistiche, senza necessità di autenticazione. |
| **IF-05** | **Servizio Mappe Interattive** | Servizio Mappe (OpenStreetMap) | Rete Internet | **API**: Servizi cartografici per la visualizzazione della mappa cittadina e gestione dei servizi di localizzazione per trasformare le coordinate GPS in indirizzi civici. |
| **IF-06** | **Gateway Autenticazione (SPID/CIE)** | Servizio Autenticazione | Rete Internet | **Standard di Identità Digitale**: Gateway di sicurezza per l'autenticazione certificata degli utenti tramite SPID o Carta d'Identità Elettronica (verifica dell'identità, protezione del profilo). |
| **IF-07** | **Pannello Notifiche** | Servizio Notifiche | Internet (HTTPS) | **API**: Sistema dedicato all'invio di avvisi istantanei all'interno della piattaforma per informare l'utente su ogni aggiornamento rilevante. |
| **IF-08** | **Interfaccia E-mail** | Servizio E-mail | Internet (HTTPS) | **API**: Protocollo per l'invio di comunicazioni formali e messaggi  direttamente alla casella di posta elettronica, assicurando una consegna sicura dei contenuti. |
| **IF-09** | **API Archiviazione Cloud** | Servizio Archiviazione Cloud | Internet (HTTPS) | **API**: Servizio di archiviazione per la gestione delle foto (caricamento, visualizzazione). |
---


# 4) Personas

| ID     | Name | Role | Background / Context | Goals | Constraints | Devices / Usage setting | Accessibility / Additional needs |
|:-------|:-----|:-----|:---------------------|:------|:------------|:------------------------|:---------------------------------|
| **PER-01** | **Elena V.** | Cittadina attiva | 29 anni, architetto. Si sposta in bici. Nota spesso buche o piste ciclabili ostruite durante il tragitto casa-lavoro. | Inviare una segnalazione in meno di 60 secondi; tracciare l'avanzamento di più segnalazioni sulla mappa | Poco tempo a disposizione; distrazioni ambientali (traffico); fastidio per procedure di login lunghe. | Smartphone | Interfaccia intuitiva ed reattiva, navigazione chiara,  precisione e chiarezza della mappa|
| **PER-02** | **Alessia M.** | Cittadino (Genitore) | 35 anni, insegnante. Frequenta i parchi gioco con i figli; segnala attrezzature rotte o situazioni di degrado. | Garantire la sicurezza degli spazi per bambini; ricevere avvisi quando il parco viene messo in sicurezza. | Forte preoccupazione per la privacy (non vuole che i figli appaiano nelle foto);  | Smartphone; spesso scrive con una mano mentre tiene d'occhio i bambini. | Navigazione fluida; affidabilità servizio e-mail; opzione di anonimato pubblico |
| **PER-03** | **Domenico F.** | Commerciante Locale | 50 anni, titolare di un negozio in centro. Segnala problemi di illuminazione o rifiuti davanti alla sua vetrina. | Risoluzione rapida per non danneggiare il decoro e l'immagine della sua attività commerciale. |  Desidera un canale di comunicazione diretto con l'operatore. Si affida principalmente alla visualizzazione tramite tabella | Smartphone nel punto vendita; Laptop aziendale per controllare lo storico delle risposte. | Notifiche push immediate per ogni cambio di stato della segnalazione. |
| **PER-04** | **Mohammed K.** | Nuovo Residente / Studente | 24 anni, studente straniero. Vive a Torino da un anno; parla italiano base ma preferisce l'inglese. | Visita per la prima volta il portale; viasualizza problemi vicino alla residenza universitaria. | Barriera linguistica; non conosce bene i nomi delle vie (si affida totalmente alla mappa). | Smartphone con piano dati limitato; necessità di caricamenti immagini ottimizzati. | Icone grafiche intuitive per la scelta delle categorie. |
| **PER-05** | **Maria L.** | Cittadina Anziana | 72 anni, ex impiegata. Ha poca dimestichezza con le applicazioni moderne. | Segnalare problemi di marciapiedi sconnessi per prevenire cadute proprie o dei vicini. | Difficoltà con termini tecnici; preferisce procedure guidate passo dopo passo. | Tablet di vecchia generazione o PC Desktop; connessione Wi-Fi domestica. | Interfaccia  semplificata; terminologia comune. |
| **PER-06** | **Luca S.** | Cittadino con disabilità motoria | 34 anni. Si muove in sedia a rotelle. Segnala barriere architettoniche e rampe danneggiate. | Ricercare e filtrare le segnalazioni in base alla categoria di interesse; identificare ostacoli| Difficoltà fisica nel manovrare lo smartphone mentre è in movimento con la carrozzina. | Smartphone montato su supporto meccanico; Laptop con tecnologie assistive a casa. | Comunicazione efficiente delle segnalazioni; Integrazione comandi da tastiera e navigazione semplificata |
| **PER-07** | **Giulia M.** | Operatrice Comunale | 42 anni, dipendente comunale. Gestisce le segnalazioni in arrivo e interagisce con gli utenti| Validare le segnalazioni con precisione; aggiornare lo stato delle segnalazioni accettate | Stress da alto volume di dati in ingresso; deve rispettare tempi di risposta stretti. | PC con doppio monitor in ufficio; connessione stabile. | dashboard con visualizzazione aggregata. |
| **PER-08** | **Roberto D.** | Dirigente | 50 anni, responsabile comunale. Effettua decisioni sulla configurazione dell'applicazione | Monitorare i tempi medi di risoluzione; individuare le zone della città con più criticità ricorrenti. | Necessità di sintesi e dati aggregati; deve produrre report chiari per la Giunta Comunale. | Laptop aziendale; Tablet durante i meeting istituzionali. | Visualizzazioni grafiche interattive (grafici); esportazione dati in formato CSV. |

---

# 5) User Stories

| ID    | Persona/Role | User story (As a… I want… so that…) |
|:------|:-------------|:------------------------------------|
| **US-01** | Cittadino (PER-01, PER-02, PER-03, PER-05) | Come cittadino registrato, voglio creare un account e verificare la mia email così da poter inviare e monitorare report |
| **US-02** | Cittadino  (PER-01, PER-02, PER-03, PER-05) | Come cittadino registrato, voglio inviare una segnalazione (mappa, titolo, descrizione, categoria e max 3 foto) così da notificare ufficialmente un problema al Comune in modo rapido. |
| **US-03** | Cittadino (PER-03) | Come cittadino registrato, voglio poter scambiare messaggi diretti con l'operatore comunale sulla pagina di dettaglio così da fornire chiarimenti rapidi. |
| **US-04** | Cittadino (PER-02) | Come cittadino registrato, voglio poter contrassegnare la mia segnalazione come anonima così da proteggere la mia privacy nelle visualizzazioni pubbliche del portale. |
| **US-05** | Cittadino (PER-01) | Come cittadino registrato, voglio ricevere notifiche (in-app ed email opzionali) sui cambi di stato così da monitorare l'evoluzione del problema senza dover controllare manualmente il sito. |
| **US-06** | Cittadino (PER-03) | Come cittadino registrato, voglio poter "seguire" segnalazioni caricate da altri così da ricevere aggiornamenti su problemi che sono di mio interesse |
| **US-07** | Cittadino (PER-01, PER-02, PER-03, PER-05) | Come cittadino, voglio poter gestire le mie preferenze (notifiche email, foto profilo, username) così da personalizzare la mia esperienza d'uso. |
| **US-08** | Visitatore (PER-06, PER-05, PER-04) | Come cittadino registrato, voglio filtrare le segnalazioni per categoria e stato nella vista tabellare così da identificare le segnalazioni in base alla categoria di mio interesse. |
| **US-09** | Visitatore (PER-03, PER-04) | Come cittadino, voglio poter esportare i risultati della ricerca filtrata in formato CSV così da analizzare i dati offline o condividerli. |
| **US-10** | Visitatore (PER-04) | Come utente (anche non registrato), voglio visualizzare le segnalazioni sulla mappa così da capire istantaneamente quali problemi interessano una determinata zona. |
| **US-11** | Visitatore (PER-04) | Come visitatore, voglio consultare statistiche pubbliche su trend e categorie così da valutare l'impegno del Comune nella risoluzione dei problemi urbani. |
| **US-12** | Operatore Comunale (PER-07) | Come operatore, voglio revisionare le nuove segnalazioni in una coda dedicata così da approvare solo quelle conformi e scartare i duplicati o i contenuti inappropriati. |
| **US-13** | Operatore Comunale (PER-07) | Come operatore, voglio poter respingere una segnalazione con una motivazione esplicita così da informare il cittadino sul perché la sua richiesta non è stata accettata. |
| **US-14** | Operatore Comunale (PER-07) | Come operatore, voglio aggiornare lo stato di una segnalazione (In Progress, Resolved, ecc.) così da informare automaticamente tutti gli interessati sui progressi dell'intervento. |
| **US-15** | Operatore Comunale (PER-07) | Come operatore, voglio assegnare una segnalazione approvata all'ufficio tecnico competente così da avviare operativamente la gestione del problema. |
| **US-16** | Amministratore (PER-08) | Come amministratore, voglio gestire i ruoli e i permessi degli account così da garantire che solo il personale autorizzato acceda alle funzioni di gestione interna. |
| **US-17** | Amministratore (PER-08) | Come amministratore, voglio accedere ad analisi avanzate così da monitorare l'efficienza complessiva del sistema. |
| **US-18** | Amministratore (PER-08) | Come amministratore, voglio poter configurare i parametri del sistema (es. modificare le categorie di segnalazione) così da adattare la piattaforma alle nuove necessità comunali. |

---

Nella specifica delle funzionalità accessibili al cittadino sono state incluse tutte quelle che sono concesse al visitatore. Questo giustifica il fatto che nella specifica dei ruoli/persone alcune funzionalità associate al Visitatore sono condivisi con persone che sono a tutti gli effetti cittadini registrati.

# 6) Functional Requirements (FR)

| ID | Requirement statement (The system shall…) | Priority | User story ID | Notes |
|:---|:---|:---|:---|:---|
| **FR-01** | Il sistema deve permettere la registrazione di un account cittadino e la successiva verifica dell'identità tramite link inviato via email. | Alta | US-01 | Supporta le interfacce IF-01 e IF-06. |
| **FR-02** | Il sistema deve consentire l'inserimento di una segnalazione completa di titolo, descrizione testuale e categoria predefinita. | Alta | US-02 | Funzionalità core del sistema. |
| **FR-03** | Il sistema deve permettere di allegare fino a un massimo di 3 fotografie per ogni singola segnalazione inviata. | Alta | US-02 | Rispetta il vincolo di progetto sugli allegati. |
| **FR-04** | Il sistema deve integrare le mappe di OpenStreetMap per consentire la geolocalizzazione del problema tramite selezione sulla mappa. | Alta | US-02, US-03 | Supporta l'interfaccia IF-05.  |
| **FR-05** | Il sistema deve mostrare le segnalazioni approvate sia su una mappa interattiva che in una visualizzazione tabellare strutturata. | Alta | US-03, US-04 | Accessibile sia a cittadini che visitatori (IF-04). |
| **FR-06** | Il sistema deve fornire filtri di ricerca per categoria, stato della segnalazione e intervallo temporale di inserimento. | Alta | US-04 | Essenziale per la navigazione di grandi volumi di dati. |
| **FR-07** | Il sistema deve fornire una pagina di dettaglio per ogni segnalazione che mostri foto, posizione, stato corrente e storico degli aggiornamenti. | Alta | US-02, US-05 | Punto di riferimento informativo per tutti gli stakeholder. |
| **FR-08** | Il sistema deve permettere all'utente di pubblicare segnalazioni in forma anonima, nascondendo l'identità nelle viste pubbliche. | Media | US-06 | L'identità resta visibile solo agli uffici competenti. |
| **FR-09** | Il sistema deve gestire i passaggi di stato delle segnalazioni (Pending, Assigned, In Progress, Suspended, Rejected, Resolved). | Alta | US-14 | Definisce il ciclo di vita della segnalazione. |
| **FR-10** | Il sistema deve inviare notifiche (in-app ed email) agli utenti segnalanti e a coloro che hanno scelto di "seguire" una segnalazione. | Media | US-07, US-08 | Implementa il servizio di tracciamento attivo. |
| **FR-11** | Il sistema deve consentire lo scambio di messaggi testuali diretti tra il cittadino segnalante e gli operatori comunali. | Alta | US-05 | Supporta il coordinamento operativo e la richiesta di chiarimenti. |
| **FR-12** | Il sistema deve permettere l'esportazione dei risultati delle ricerche filtrate in formato CSV. | Media | US-09 | Per trasparenza e analisi dati offline. |
| **FR-13** | Il sistema deve consentire agli utenti di gestire le preferenze del profilo (username, foto profilo opzionale, impostazioni notifiche). | Media | US-10 | |
| **FR-14** | Il sistema deve generare statistiche pubbliche aggregate per categoria e trend temporali (giorno/settimana/mese). | Media | US-11 | Visualizzazione tramite grafici e tabelle pubbliche. |
| **FR-15** | Il sistema deve fornire agli operatori una coda di moderazione per approvare, respingere o richiedere modifiche alle nuove segnalazioni. | Alta | US-12 | Funzione di verifica iniziale dei contenuti. |
| **FR-16** | Il sistema deve obbligare l'operatore a inserire una motivazione testuale esplicita in caso di rifiuto di una segnalazione. | Alta | US-13 | Garantisce la trasparenza e il feedback verso il cittadino. |
| **FR-17** | Il sistema deve permettere l'assegnazione delle segnalazioni validate agli uffici tecnici comunali competenti per l'intervento. | Alta | US-15 | Gestione delle responsabilità operative interne. |
| **FR-18** | Il sistema deve fornire all'amministratore strumenti per la gestione degli account utente e l'assegnazione dei ruoli . | Alta | US-16 | Supporta l'interfaccia IF-03 (Admin Console). |
| **FR-19** | Il sistema deve generare report privati avanzati per l'amministratore (es. performance uffici, analisi top segnalatori). | Media | US-17 | Statistiche private non visibili al pubblico. |
| **FR-20** | Il sistema deve permettere all'amministratore la configurazione dinamica delle categorie di segnalazione disponibili nel sistema. | Media | US-18 | Aumenta la flessibilità e la portabilità del software. |


---

# 7) Non-Functional Requirements (NFR)

| ID     | Category | Requirement statement | Metric / Target | Verification                           | Priority | Notes |
|:-------|:---------|:----------------------|:----------------|:---------------------------------------|:---------|:------|
| **NFR-01** | **Scalabilità** | Il sistema deve supportare la crescita del numero di utenti senza degradazione dei servizi principali. | Supporto per 50.000 utenti registrati e 500 sessioni attive simultanee. | **Test**: Stress test  per misurare i tempi di risposta sotto picco. | Alta | Fondamentale per l'estensione del servizio a tutta l'area metropolitana di Torino. |
| **NFR-02** | **Sicurezza** | Tutte le comunicazioni tra client e server devono essere cifrate per prevenire intercettazioni. | Protocollo HTTPS con TLS 1.3; assenza di vulnerabilità critiche | **Ispezione/Analisi**: scansione automatizzata tramite tool di sicurezza . | Alta | Protegge i dati sensibili forniti in fase di registrazione. |
| **NFR-03** | **Accessibilità** | La piattaforma deve essere fruibile da persone con disabilità visive o motorie, garantendo l'inclusività. | Conformità allo standard di inclusività. | **Ispezione**: Valutazione dell’accessibilità attraverso test con strumenti di assistenza e verifiche automatizzate. | Alta | Requisito critico per soddisfare le necessità di **Luca (PER-06)** e **Maria (PER-05)**. |
| **NFR-04** | **Usabilità** | L'interfaccia deve essere intuitiva e non richiedere sessioni di training specifiche per le funzioni di base. | Tasso di successo dell'invio segnalazione > 90% al primo tentativo. | **Test**: Sessioni di testing con utenti reali su task specifici. | Alta | Include un design per l'uso efficace su smartphone in mobilità (**Elena (PER-01)**). |
| **NFR-05** | **Compatibilità** | Il sistema deve garantire un rendering corretto e funzionale sui browser web moderni. | Supporto ufficiale per le ultime 2 versioni di Chrome, Firefox, Safari ed Edge. | **Analisi**: Test di compatibilità automatizzati su diverse versioni di browser e OS. | Alta | Assicura che la piattaforma sia accessibile indipendentemente dal dispositivo scelto (PC/Mobile). |
| **NFR-06** | **Prestazioni** | I tempi di caricamento delle componenti grafiche non devono scoraggiare l'utente all'uso immediato. | Tempo di caricamento mappa e visualizzazione tabellare **< 3 secondi** su rete 4G/5G. | **Analisi**: test delle prestazioni tramite specifici DevTools | Alta | Essenziale per il contesto d'uso  descritto per la Persona **Elena (PER-01)**. |
| **NFR-07** | **Affidabilità** | Il servizio deve garantire il funzionamento continuo per permettere segnalazioni di emergenza in ogni momento. | Uptime del **99.5%** su base mensile (esclusi periodi di manutenzione comunicati). | **Analisi**: Revisione dei log di monitoraggio del server e servizi di controllo dell'uptime | Alta | Garantisce la disponibilità del servizio 24 ore su 24 per tutti i cittadini. |
| **NFR-08** | **Privacy** | Il sistema deve proteggere l'identità di chi segnala nelle visualizzazioni aperte al pubblico. | Anonimizzazione nelle API di sola lettura. | **Ispezione**: Code review dei controller API e verifica dello schema di mascheramento dati nel database. | Alta | Risponde direttamente alle preoccupazioni di privacy di **Alessia (PER-02)** e delle normative sulla privacy |
| **NFR-09** | **Riservatezza** | La messaggistica tra utenti e Comune deve essere accessibile esclusivamente alle parti coinvolte. | Gestione degli accessi tramite assegnazione di permessi per ruolo, con verifiche a livello di database. | **Analisi**: Test di sicurezza mirati sull’accesso ai contenuti riservati e verifica dei permessi utente. | Alta | Protegge le comunicazioni dirette tra l'utente **Domenico (PER-03)** e l'operatrice **Giulia (PER-07)**. |
| **NFR-10** | **Portabilità** | Il software deve essere facilmente adottabile da altre Pubbliche Amministrazioni come soluzione open-source. | Installazione completa tramite Docker in ambiente cloud in meno di 30 minuti. | **Test**: Esecuzione guidata della procedura di deploy su un ambiente cloud di test. | Media | Il codice deve seguire standard di qualità elevati per favorire il riuso e la collaborazione. |
| **NFR-11** | **Manutenibilità** | L'architettura deve permettere l'aggiunta di nuove funzioni senza compromettere la stabilità del sistema. | Copertura dei test unitari **> 75%** del codice sorgente. | **Analisi**: Report generato da strumenti di analisi statica del codice | Media | Facilita l'integrazione di futuri aggiornamenti o moduli aggiuntivi richiesti dal Comune. |
| **NFR-12** | **Accuratezza** | La geolocalizzazione deve essere sufficientemente precisa per guidare gli interventi sul campo. | Scarto massimo di **5 metri** tra la posizione reale rilevata dal servizio mappe (OpenStreetMap) e il marker sulla mappa. | **Test**: Validazione sul campo tramite dispositivi mobili e confronto con coordinate reali. | Alta | Necessario affinché l'operatrice **Giulia (PER-07)** possa assegnare con precisione l'intervento agli uffici. |
