# Task 09 - Selenium UI Bug Report

Questo documento riassume i bug, le discrepanze e gli scenari non completamente automatizzabili emersi durante il Selenium UI acceptance testing della web application **Participium**.

Il report è costruito confrontando:

- la documentazione ufficiale dei casi d’uso;
- i test Selenium realizzati per i flussi public, citizen, operator, admin e auth;
- le verifiche manuali effettuate tramite browser e DevTools;
- gli screenshot disponibili nella cartella `data/img/09_bugs`.

Per ogni bug automatizzabile viene indicato il **test Selenium di riferimento**. Gli screenshot, quando presenti, sono evidenze aggiuntive: non sostituiscono il test automatico.

---

## Criteri usati nel report
I casi sono classificati in tre categorie:

- **Bug riproducibili / discrepanze funzionali**: il comportamento osservato non rispetta la documentazione e il test Selenium è marcato `implementation_bug`.
- **Bug intermittenti / flaky implementation bug**: lo stesso test può passare o fallire a seconda del run, ma quando fallisce raggiunge un punto funzionale coerente con il bug documentato.
- **Scenari documentati ma non forzabili da Selenium UI**: estensioni previste dalla documentazione, ma non completamente esercitabili tramite browser automation perché richiedono servizi esterni, manipolazione backend/database, condizioni di rete, o perché manca un controllo frontend.

---

## Riepilogo bug e discrepanze con test Selenium

| ID | Use case | Tipo | Test Selenium di riferimento | Descrizione breve | Evidenza screenshot |
| :-- | :-- | :-- | :-- | :-- | :-- |
| BUG-UC03-01 | UC-03 Submit report | Discrepanza parziale rispetto alla specifica | `test_uc03_more_than_three_photos_should_block_submission` | Con più di tre foto il frontend conserva automaticamente le prime tre invece di chiedere all’utente di ridurre manualmente la selezione. | `Discrepanza_implementazione_documentazione_submit_report_4foto.png` |
| BUG-UC05-01 | UC-05 Search and filter reports | Bug di coerenza vista pubblica | `test_uc05_no_matching_filters_should_clear_public_view` | Con filtri senza risultati la tabella si svuota, ma le statistiche pubbliche restano globali/stale. | `BUG_UC05_filtro_su_data*.png`, `BUG_UC05_filtro_su_category*.png` |
| BUG-UC07-01 | UC-07 Follow report | Bug di sincronizzazione frontend | `test_uc07_citizen_can_follow_and_unfollow_report` | Il follow viene salvato lato backend, ma bottone e follower count possono non aggiornarsi subito. | `BUG_UC07_*.png` |
| BUG-UC08-01 | UC-08 Export CSV | Discrepanza rispetto all’estensione 2a | `test_uc08_empty_result_export_should_not_create_csv` | Con result set vuoto viene comunque avviato il download CSV invece di informare l’utente. | - |
| BUG-UC09-02 | UC-09 View public statistics | Bug intermittente/flaky | `test_uc09_trend_granularity_should_keep_trend_statistics` | Dopo il cambio di granularità, il trend può diventare vuoto anche se esistono report pubblici. | - |
| BUG-UC10-01 | UC-10 Manage report | Funzionalità mancante nel frontend | `test_uc10_pending_report_should_expose_reject_action_with_motivation` | Un report `Pending Approval` espone solo `Assign`, non il flusso per selezionare `Rejected` con motivazione obbligatoria. | - |
| BUG-UC10-UC11-01 | UC-10 Manage report / UC-11 Send message | Bug intermittente/flaky | `test_uc10_assign_pending_report_should_move_to_assigned_reports` | L’assegnazione di un pending report può fallire con `Authentication required` / `/assign -> 401 Unauthorized`. | `BUG_UC10_UC11_unauthorized_operator.png` |
| BUG-UC14-01 | UC-14 Manage categories and configuration | Bug intermittente/flaky | `test_uc14_admin_can_edit_user_and_restore_original_value` | La modifica utente admin può fallire durante l’editing o dopo il salvataggio con `Unable to load admin data.`\ `Authentication required` | `BUG_UC14_manage_profile.png` |
| BUG-UC14-02 | UC-14 Manage categories and configuration | Bug intermittente/flaky | `test_uc14_admin_can_create_category` | Dopo il submit di una categoria valida, la nuova categoria può non comparire nella tabella entro il timeout. | - |
| BUG-UC15-01 | UC-15 Manage citizen profile | Bug di validazione | `test_uc15_invalid_profile_picture_should_be_rejected` | Una profile picture non valida, ad esempio `.txt`, viene accettata come aggiornamento riuscito. | `BUG_UC15.png` |

---

## BUG-UC03-01 - Più di tre foto vengono troncate automaticamente

**Use case:** UC-03 - Submit report  
**Estensione collegata:** 6b - More than three photos attached  
**Tipo:** Discrepanza parziale tra documentazione e implementazione  
**Severità:** Bassa / Media  
**Test Selenium:** `test_uc03_more_than_three_photos_should_block_submission`  
**Marker:** `implementation_bug`

### Descrizione

La documentazione ufficiale di UC-03 prevede che, quando vengono allegate più di tre foto, il sistema rifiuti gli allegati in eccesso e chieda al cittadino di ridurre il numero di foto.

Durante il testing, l’applicazione rispetta il limite massimo di tre foto, ma lo fa automaticamente. Quando l’utente seleziona quattro foto, il frontend conserva solo le prime tre, mostra un messaggio informativo/di errore e consente comunque di proseguire con tre allegati selezionati.

### Passi per riprodurre

1. Effettuare il login come cittadino.
2. Aprire la pagina di creazione nuovo report.
3. Compilare un form valido.
4. Selezionare quattro file immagine.
5. Osservare il messaggio mostrato dal frontend.
6. Provare a inviare il report.

### Comportamento atteso

Il sistema dovrebbe chiedere al cittadino di ridurre manualmente il numero di foto allegate prima di permettere il submit.

### Comportamento reale

Il frontend mostra il messaggio:

```text
A report can contain at most 3 photos. Only the first 3 have been selected.
```

Il numero di foto selezionate diventa 3. Il comportamento non corrisponde completamente alla formulazione della documentazione, perché il cittadino non è realmente obbligato a ridurre manualmente la selezione.

### Evidenza

![UC-03 discrepanza più di tre foto](../../data/img/09_bugs/Discrepanza_implementazione_documentazione_submit_report_4foto.png)

### Conclusione

Il comportamento non è un blocco grave del flusso principale, perché il limite massimo viene comunque rispettato. Tuttavia, è una discrepanza rispetto a UC-03 estensione 6b: la UI tronca automaticamente la selezione invece di richiedere una correzione manuale.

---

## BUG-UC05-01 - Filtri pubblici con vista e statistiche incoerenti

**Use case:** UC-05 - Search and filter reports  
**Estensione collegata:** 4a - No reports match the selected filters  
**Tipo:** Bug di coerenza frontend / vista obsoleta  
**Severità:** Media  
**Test Selenium:** `test_uc05_no_matching_filters_should_clear_public_view`  
**Marker:** `implementation_bug`

### Descrizione

UC-05 prevede che il visitatore possa filtrare i report pubblicati per categoria, stato, periodo temporale e ordinamento. Dopo il click su **Apply filters**, la pagina dovrebbe mostrare solo i report compatibili con i filtri selezionati. Se nessun report corrisponde ai filtri, il sistema dovrebbe mostrare uno stato vuoto chiaro e coerente.

Durante il testing, la richiesta filtrata viene inviata correttamente e riceve risposta `200`. Tuttavia, la vista non viene aggiornata in modo coerente: la tabella può svuotarsi, ma la sezione **Public statistics** resta valorizzata con dati globali/stale.

### Passi per riprodurre - filtro per data

1. Aprire la home page pubblica.
2. Impostare un intervallo temporale futuro, ad esempio:
   - Date from: `01/01/2999, 00:00`
   - Date to: `31/12/2999, 23:59`
3. Cliccare **Apply filters**.
4. Osservare la tabella e la sezione **Public statistics**.

### Passi per riprodurre - filtro per categoria

1. Aprire la home page pubblica.
2. Selezionare una categoria diversa da quella dei report attualmente visibili, ad esempio `Public Lighting`.
3. Cliccare **Apply filters**.
4. Osservare la richiesta in DevTools e il contenuto aggiornato della pagina.

### Comportamento atteso

Se i filtri non producono risultati, la tabella dovrebbe essere vuota e la vista dovrebbe comunicare chiaramente che non ci sono report corrispondenti. Le statistiche pubbliche dovrebbero essere coerenti con il filtro applicato oppure mostrare uno stato vuoto.

### Comportamento reale

La tabella dei report pubblici si svuota, ma le statistiche restano globali. In un run Selenium il test ha osservato:

```text
Expected public-total-reports-value = 0
Actual public-total-reports-value = 19
```

### Evidenza

![UC-05 filtro data](../../data/img/09_bugs/BUG_UC05_filtro_su_data.png)

![UC-05 risultato filtro data](../../data/img/09_bugs/BUG_UC05_filtro_su_data_RESULT.png)

![UC-05 filtro categoria](../../data/img/09_bugs/BUG_UC05_filtro_su_category.png)

![UC-05 risultato filtro categoria](../../data/img/09_bugs/BUG_UC05_filtro_su_category_RESULT.png)

### Conclusione

Il form dei filtri invia le richieste correttamente, ma il frontend non aggiorna in modo coerente l’intera vista pubblica dopo l’applicazione dei filtri. La sezione **Public statistics** sembra rimanere globale o obsoleta, rendendo la vista filtrata fuorviante.

---

## BUG-UC07-01 - Follow salvato ma UI non aggiornata immediatamente

**Use case:** UC-07 - Follow report  
**Tipo:** Bug di sincronizzazione dello stato frontend  
**Severità:** Media  
**Test Selenium:** `test_uc07_citizen_can_follow_and_unfollow_report`  
**Marker:** `implementation_bug`

### Descrizione

Un cittadino autenticato dovrebbe poter seguire un report e ricevere immediatamente una conferma visiva. Il comportamento atteso è che il bottone cambi da **Follow report** a **Unfollow report** e che il numero di follower aumenti.

Durante la verifica manuale, il primo click invia correttamente una richiesta al backend, che risponde `200`. Tuttavia, la UI può restare invariata. Dopo un refresh della pagina, lo stato salvato viene mostrato correttamente.

### Passi per riprodurre

1. Effettuare il login come cittadino.
2. Aprire il dettaglio di un report pubblico.
3. Cliccare **Follow report** una sola volta.
4. Osservare la tab Network e la pagina dettaglio.
5. Aggiornare la pagina.

### Comportamento atteso

Dopo un solo click:

```text
Button: Unfollow report
Followers: 1
```

### Comportamento reale

Dopo il primo click la richiesta può andare a buon fine, ma la UI può rimanere nello stato precedente:

```text
Request: follow -> 200
Button: Follow report
Followers: 0
```

Dopo il refresh della pagina, lo stato salvato viene mostrato correttamente:

```text
Button: Unfollow report
Followers: 1
```

### Evidenza

![UC-07 stato iniziale](../../data/img/09_bugs/BUG_UC07_schermata_partenza.png)

![UC-07 dopo primo click](../../data/img/09_bugs/BUG_UC07_1click.png)

![UC-07 dopo refresh](../../data/img/09_bugs/BUG_UC07_dopo_refresh_pagina.png)

![UC-07 dopo doppio click](../../data/img/09_bugs/BUG_UC07_doppio_click.png)

### Conclusione

Il backend sembra salvare correttamente il follow, ma il frontend non aggiorna sempre lo stato locale della pagina dettaglio dopo la risposta positiva. Lo stato visibile viene recuperato solo dopo un refresh completo o dopo ulteriori interazioni.

---

## BUG-UC08-01 - Export CSV con risultato vuoto produce comunque un file

**Use case:** UC-08 - Export reports CSV  
**Estensione collegata:** 2a - Result set is empty  
**Tipo:** Incoerenza rispetto alla documentazione  
**Severità:** Bassa / Media  
**Test Selenium:** `test_uc08_empty_result_export_should_not_create_csv`  
**Marker:** `implementation_bug`

### Descrizione

UC-08 prevede che il visitatore possa esportare in CSV i report attualmente visibili. L’estensione 2a prevede che, se il result set è vuoto, il sistema informi l’utente che non ci sono dati da esportare.

Durante il testing, dopo aver applicato un filtro che non produce righe, il pulsante di export rimane utilizzabile e il browser avvia comunque il download di un CSV vuoto o header-only.

### Passi per riprodurre

1. Aprire la home page pubblica.
2. Impostare un filtro che non corrisponde a nessun report, ad esempio un intervallo futuro `2999-01-01` -> `2999-12-31`.
3. Cliccare **Apply filters**.
4. Verificare che la tabella sia vuota.
5. Cliccare **Export CSV**.

### Comportamento atteso

L’applicazione dovrebbe informare il visitatore che non sono presenti report corrispondenti al filtro e non dovrebbe generare un CSV vuoto.

### Comportamento reale

Il browser avvia comunque un download CSV anche se il result set è vuoto.

### Evidenza Selenium

Il test fallisce con un messaggio coerente con il bug:

```text
A CSV download started even though the result set is empty.
```

### Conclusione

L’implementazione non rispetta UC-08 estensione 2a: invece di informare il visitatore che non ci sono report da esportare, produce comunque un file CSV vuoto o header-only.

---

## BUG-UC09-01 - Estensione “no data for selected period” non pienamente esercitabile dalla UI

**Use case:** UC-09 - View public statistics  
**Estensione collegata:** 3a - No data for the selected period  
**Tipo:** Copertura incompleta / discrepanza di implementazione  
**Severità:** Bassa  
**Test Selenium collegati:** `test_uc09_view_public_statistics`, `test_uc09_trend_granularity_should_keep_trend_statistics`

### Descrizione

La documentazione di UC-09 prevede che, quando non sono disponibili dati per il periodo selezionato, il sistema mostri statistiche vuote e informi il visitatore che non sono presenti dati disponibili.

L’implementazione attuale espone una sezione **Public statistics** e permette di cambiare la granularità del trend, ma non espone un vero filtro di periodo dedicato alle statistiche. Di conseguenza, Selenium non può selezionare un periodo senza dati come richiesto dall’estensione 3a.

### Comportamento atteso

La UI dovrebbe permettere di selezionare un periodo o comunque dovrebbe mostrare un messaggio dedicato quando non ci sono dati statistici per la selezione corrente.

### Comportamento reale

La UI permette di cambiare solo la granularità temporale del trend. Non è presente un messaggio empty-state specifico per “no data for selected period”.

### Conclusione

L’UC-09 (estensione 3a) presenta una copertura parziale nell’implementazione corrente. L’anomalia osservata non deriva da un’instabilità dei test Selenium, ma da una carenza dell’interfaccia utente rispetto a quanto specificato nella documentazione.

---

## BUG-UC09-02 - Le statistiche trend possono diventare vuote dopo cambio granularità

**Use case:** UC-09 - View public statistics  
**Tipo:** Flaky implementation bug / incoerenza di aggiornamento della vista  
**Severità:** Media  
**Test Selenium:** `test_uc09_trend_granularity_should_keep_trend_statistics`  
**Marker:** `implementation_bug`

### Descrizione

Durante UC-09, il visitatore dovrebbe poter visualizzare le statistiche pubbliche dei report e modificare la granularità temporale del trend scegliendo tra aggregazione giornaliera, settimanale o mensile.

Il comportamento osservato non è stabile. In alcune esecuzioni, le statistiche pubbliche vengono mostrate correttamente al caricamento iniziale della pagina e il cambio di granularità mantiene trend visibili. In altre esecuzioni, dopo aver cambiato la granularità, la lista delle statistiche trend può diventare vuota anche se sono presenti report pubblici.

### Passi per riprodurre

1. Accedere alla web app come visitatore.
2. Aprire la home page pubblica.
3. Verificare che siano presenti report pubblici e statistiche trend.
4. Cambiare la selezione del campo **Trend granularity**, ad esempio da `day` a `month`.
5. Osservare la lista delle statistiche trend.
6. Ripetere il test più volte, perché il comportamento può essere intermittente.

### Comportamento atteso

Dopo il cambio di granularità, la lista delle statistiche trend dovrebbe essere aggiornata in modo coerente con i report pubblici esistenti.

### Comportamento reale

In alcune esecuzioni, dopo il cambio di granularità, la lista dei trend diventa vuota o non viene aggiornata correttamente.

### Conclusione

Il problema sembra legato all’aggiornamento intermittente della sezione **Public statistics** dopo il cambio di granularità.

---

## BUG-UC10-01 - I pending report non sono rifiutabili dal frontend operatore

**Use case:** UC-10 - Manage report  
**Estensione collegata:** 5a - Rejected status selected without motivation  
**Tipo:** Funzionalità mancante nel frontend  
**Severità:** Alta  
**Test Selenium:** `test_uc10_pending_report_should_expose_reject_action_with_motivation`  
**Marker:** `implementation_bug`

### Descrizione

UC-10 prevede che l’operatore possa gestire report pending o attivi e aggiornare lo stato del report. L’estensione 5a specifica che, se viene selezionato lo stato `Rejected` senza motivazione, il sistema deve chiedere all’operatore di inserire una motivazione obbligatoria.

Tuttavia, per i report in stato `Pending Approval`, il frontend operatore espone solo l’azione **Assign**. Non sono presenti un controllo status, un campo motivazione e un pulsante di update/reject che permettano di selezionare `Rejected` direttamente dal pending report.

### Passi per riprodurre

1. Assicurarsi che esista un report in stato `Pending Approval` visibile all’operatore.
2. Effettuare il login come operatore.
3. Aprire la dashboard operatore.
4. Osservare la riga del report nella sezione **Pending reports**.

### Comportamento atteso

Il frontend dovrebbe esporre un flusso che permetta all’operatore di rifiutare un report pending, selezionando `Rejected` e inserendo la motivazione obbligatoria.

### Comportamento reale

La riga pending espone l’azione **Assign**, ma non espone controlli come:

```text
pending-report-status-<id>
pending-report-note-<id>
pending-report-update-<id>
```

Nel test Selenium il controllo status risulta assente:

```text
Expected pending report to expose a status control so the operator can select Rejected according to UC-10.
assert []
```

### Conclusione

L’implementazione frontend non consente di esercitare completamente UC-10 estensione 5a sui report `Pending Approval`, perché non espone il flusso di rifiuto con motivazione obbligatoria.

---

## BUG-UC10-UC11-01 - Fallimento intermittente dell’assegnazione operatore con 401 Unauthorized

**Use case:** UC-10 - Manage report; UC-11 - Send message to citizen  
**Tipo:** Bug intermittente / flaky implementation bug  
**Severità:** Alta, quando riprodotto  
**Test Selenium:** `test_uc10_assign_pending_report_should_move_to_assigned_reports`  
**Marker:** `implementation_bug`

### Descrizione

Durante UC-10, l’operatore dovrebbe poter assegnare un report pending cliccando **Assign**. Il comportamento atteso è che il report venga rimosso da **Pending reports** e compaia in **Assigned reports**.

Questo passaggio può incidere anche su UC-11, perché l’operatore deve avere un report assegnato o comunque gestibile prima di inviare messaggi al cittadino.

Il comportamento osservato è intermittente. In alcune esecuzioni il flusso funziona correttamente e i test automatici passano. In altre esecuzioni, dopo il click su **Assign**, il report resta in **Pending reports**, non compare in **Assigned reports** e la dashboard operatore mostra errori come:

```text
Authentication required.
```

oppure:

```text
Unable to load operator dashboard.
```

La verifica manuale con DevTools ha confermato che, quando il bug si manifesta, la richiesta `/assign` può restituire:

```text
401 Unauthorized
```

### Passi per riprodurre

1. Effettuare il login come operatore.
2. Aprire la dashboard operatore.
3. Individuare un report nella sezione **Pending reports**.
4. Cliccare **Assign**.
5. Osservare la tab Network e le liste dei report.
6. Ripetere il test più volte, perché il comportamento è intermittente.

### Comportamento atteso

Il report dovrebbe passare da **Pending reports** a **Assigned reports**. Non dovrebbe essere mostrato nessun errore di autenticazione.

### Comportamento reale

In alcune esecuzioni:

```text
/assign -> 401 Unauthorized
```

Il report resta in **Pending reports** e l’assegnazione non viene completata.

### Evidenza

![UC-10 / UC-11 assign unauthorized operatore](../../data/img/09_bugs/BUG_UC10_UC11_unauthorized_operator.png)

### Conclusione

Il problema sembra legato a una gestione instabile dell’autenticazione o della sessione durante il workflow di assegnazione dell’operatore. La UI mostra uno stato autenticato, ma il backend talvolta rifiuta la richiesta di assegnazione come non autorizzata.

---

## BUG-UC14-01 - Modifica utente admin intermittente

**Use case:** UC-14 - Manage categories and configuration  
**Tipo:** Bug intermittente / flaky implementation bug  
**Severità:** Media / Alta  
**Test Selenium:** `test_uc14_admin_can_edit_user_and_restore_original_value`  
**Marker:** `implementation_bug`

### Descrizione

UC-14 prevede che l’amministratore possa gestire configurazione e accessi utente. Durante il Selenium testing, il flusso di modifica di un utente admin è risultato intermittente.

In alcuni run, il test riesce a modificare il campo, salvare e ripristinare il valore originale. In altri run, il campo non accetta il nuovo valore entro il timeout oppure, dopo il salvataggio, compare l’errore:

```text
Unable to load admin data.
```

### Passi per riprodurre

1. Effettuare il login come amministratore.
2. Aprire la pagina admin.
3. Individuare una riga nella sezione user management.
4. Modificare un campo utente, ad esempio `last name`.
5. Cliccare Save.
6. Ripetere il test più volte, perché il comportamento è intermittente.

### Comportamento atteso

Il campo dovrebbe accettare il nuovo valore, il salvataggio dovrebbe riuscire e la dashboard admin dovrebbe rimanere caricata senza errori.

### Comportamento reale

In alcuni run il campo non arriva al valore digitato entro il timeout. In altri run il salvataggio sembra avvenire, ma la pagina mostra:

```text
Unable to load admin data.
```
oppure
```text
Authentication required.
```

### Evidenza

![UC-14 aggiornamento profilo non autorizzato](../../data/img/09_bugs/BUG_UC14_manage_profile.png)

### Conclusione

In particolare l'immagine mostra un primo aggiornamento avvenuto con successo e un secondo, durante la stessa sessione che viene negato. Il problema sembra quindi legato a instabilità frontend/sessione nel flusso admin di modifica utenti. Poiché l’errore non si manifesta sempre, il test è trattato come bug intermittente.

---

## BUG-UC14-02 - Creazione categoria admin intermittente

**Use case:** UC-14 - Manage categories and configuration  
**Tipo:** Bug intermittente / flaky implementation bug  
**Severità:** Media  
**Test Selenium:** `test_uc14_admin_can_create_category`  
**Marker:** `implementation_bug`

### Descrizione

UC-14 prevede che l’amministratore possa effettuare modifiche valide alla configurazione e ricevere conferma. Durante il testing, il flusso di creazione di una nuova categoria valida è risultato intermittente.

In alcuni run, dopo il submit, la nuova categoria compare correttamente nella tabella. In altri run, la nuova categoria non compare entro il timeout, nonostante il form sia stato compilato con un nome univoco.

### Passi per riprodurre

1. Effettuare il login come amministratore.
2. Aprire la pagina admin.
3. Inserire un nome categoria univoco, ad esempio `Selenium Category <uuid>`.
4. Cliccare il pulsante per creare la categoria.
5. Osservare se la nuova riga compare nella tabella.
6. Ripetere più volte, perché il comportamento può essere intermittente.

### Comportamento atteso

La nuova categoria dovrebbe comparire nella tabella e non dovrebbe essere mostrato alcun errore.

### Comportamento reale

In alcuni run, il test va in timeout aspettando che la nuova categoria appaia nella tabella.

### Conclusione

Il problema sembra legato a un aggiornamento intermittente della dashboard admin dopo una modifica di configurazione valida.

---

## BUG-UC15-01 - Una profile picture non valida non viene rifiutata

**Use case:** UC-15 - Manage citizen profile  
**Estensione collegata:** 4a - Uploaded profile picture is invalid  
**Tipo:** Bug di coerenza backend/ implementazione fragile  
**Severità:** Bassa  
**Test Selenium:** `test_uc15_invalid_profile_picture_should_be_rejected`  
**Marker:** `implementation_bug`

### Descrizione

UC-15 richiede che il caricamento di una profile picture non valida venga rifiutato e che lo stato precedente del profilo venga mantenuto.

Durante il test Selenium è stato selezionato come immagine profilo un file non immagine:

```text
invalid_profile_picture.txt
```

Dopo il click su **Save profile**, l’applicazione non mostra un errore. Al contrario, mostra un messaggio di successo.

Questo comportamento evidenzia che la validazione del tipo di file non è implementata o non è robusta a lato backend. Per assicurarsi che il formato possa essere solo un immagine si fa completo affidamento al file picker del browser, che può essere facilmente aggirato da strumenti automatici o richieste HTTP dirette ed è dipendente dal browser.

### Passi per riprodurre

1. Effettuare il login come cittadino.
2. Aprire la dashboard / area impostazioni profilo.
3. Selezionare un file non immagine come profile picture, ad esempio `invalid_profile_picture.txt`.
4. Cliccare **Save profile**.

### Comportamento atteso

Il sistema dovrebbe rifiutare la profile picture non valida, mostrare un messaggio di errore e mantenere invariato lo stato precedente del profilo.

### Comportamento reale

La pagina mostra:

```text
Profile updated.
```

L’errore atteso nella dashboard non viene mostrato.

### Evidenza

![UC-15 profile picture non valida accettata](../../data/img/09_bugs/BUG_UC15.png)

### Conclusione

Il fallimento del test non è dovuto a un limite di Selenium, ma al fatto che il backend accetta il file ricevuto senza effettuare una validazione adeguata del contenuto. La presenza di eventuali controlli lato client non è sufficiente a garantire il rispetto del UC-15 estensione 4a, poiché tali controlli possono essere bypassati.

---

# Scenari documentati ma non completamente automatizzabili da Selenium UI

Questa sezione raccoglie le estensioni previste dalla documentazione ufficiale ma non completamente forzabili tramite test Selenium UI. In questi casi il problema non è necessariamente un bug della UI: spesso servirebbero test backend, test di integrazione, manipolazione del database, controllo del tempo o simulazione di servizi esterni.

---

## UC-01 estensione 5a - Verification link expired or not used in time

**Motivo della non automatizzazione completa:** richiede manipolazione backend/token/tempo.

La documentazione prevede che, se il link di verifica è scaduto o non viene usato in tempo, l’account resti inattivo.

Il test Selenium non forza direttamente la scadenza del link perché sarebbe necessario manipolare il token di verifica, il tempo di sistema o lo stato del database. La suite copre invece il comportamento osservabile correlato: un account registrato ma non verificato non può autenticarsi.

**Test collegato:** `test_uc02_unverified_account_cannot_login`

---

## UC-04 estensione 2a - Map tiles unavailable

**Motivo della non automatizzazione completa:** dipendenza da OpenStreetMap / rete.

La documentazione prevede che, se le tile della mappa non sono disponibili, il sistema mostri un messaggio temporaneo di indisponibilità. Selenium non forza questo scenario perché richiederebbe bloccare o simulare la mancata disponibilità di OpenStreetMap o della rete.

Il test UI verifica il comportamento in condizioni normali: mappa renderizzata, marker presente e dettaglio report raggiungibile.

**Test collegato:** `test_uc04_browse_reports_on_map_and_open_report`

---

## UC-04 estensione 3a - No reports in the visible area

**Motivo della non automatizzazione completa:** dipende da viewport Leaflet e coordinate seed.

Lo scenario “nessun report nell’area visibile” dipende dalla posizione e dallo zoom della mappa, oltre che dalle coordinate presenti nel database seed. Per evitare un test fragile legato all’interazione Leaflet, l’empty result viene esercitato in modo più stabile tramite UC-05, usando filtri che non producono risultati.

**Test collegato indiretto:** `test_uc05_no_matching_filters_should_clear_public_view`

---

## UC-09 estensione 3a - No data for the selected period

**Motivo della non automatizzazione completa:** manca filtro periodo statistiche / manca empty-state dedicato.

La documentazione prevede che, in assenza di dati per il periodo selezionato, il sistema mostri statistiche vuote e informi il visitatore. La UI attuale espone il campo **Trend granularity**, ma non un vero filtro di periodo dedicato alle statistiche pubbliche. Per questo motivo non è possibile selezionare stabilmente da UI un periodo senza dati.

Questo scenario è documentato come `BUG-UC09-01`, cioè copertura incompleta/discrepanza rispetto alla documentazione.

**Test collegati:**

- `test_uc09_view_public_statistics`
- `test_uc09_trend_granularity_should_keep_trend_statistics`

---

## UC-10 estensione 6a - Email service unavailable

**Motivo della non automatizzazione completa:** richiede simulazione del fallimento del servizio email.

UC-10 prevede che, se il servizio email non è disponibile, il sistema logghi il fallimento e consegni comunque le notifiche in-platform. Questo scenario non viene forzato tramite Selenium perché richiederebbe manipolare il gateway email o il backend.

La suite Selenium verifica il workflow osservabile da browser rispetto l'aggiornamento stato; la verifica del fallback email/in-platform richiede test di integrazione o backend.

**Test collegato al flusso principale:** `test_uc10_operator_can_update_assigned_report_status`

---

## UC-11 estensione 4a - Email service unavailable

**Motivo della non automatizzazione completa:** richiede simulazione del fallimento del servizio email.

UC-11 prevede che, se il servizio email non è disponibile, il messaggio resti comunque consegnato in-platform. Selenium verifica che il messaggio non vuoto venga inviato e visualizzato nella conversazione, ma non forza il fallimento del canale email.

**Test collegato al flusso principale:** `test_uc11_operator_can_send_message_to_citizen`

---

## UC-13 estensione 2a - No data for a breakdown

**Motivo della non automatizzazione completa:** richiede dataset admin controllato.

La documentazione prevede che, se non ci sono dati per una breakdown privata, il sistema mostri una tabella/grafico vuoto e continui a mostrare le altre breakdown. Il test Selenium non forza questo scenario perché sarebbe necessario controllare il contenuto del database admin per creare una specifica breakdown vuota.

La suite verifica invece che l’amministratore possa visualizzare metriche private e che utenti non admin non possano accedere alla dashboard admin.

**Test collegati:**

- `test_uc13_admin_can_view_private_statistics`
- `test_uc13_citizen_cannot_access_admin_dashboard`
- `test_uc13_operator_cannot_access_admin_dashboard`

---

## UC-14 estensione 4a - Delete category still used by reports

**Motivo della non automatizzazione completa:** manca il flusso di delete categoria nella UI.

La documentazione prevede che, quando l’amministratore tenta di eliminare una categoria ancora usata da report, il sistema impedisca l’eliminazione e chieda di riassegnare i report oppure annullare l’operazione.

L’attuale frontend admin non espone alcun pulsante o flusso di eliminazione categoria. Sono presenti controlli per modificare il nome, modificare il flag `Active` e salvare, ma non un controllo per avviare la delete. Di conseguenza, Selenium non può raggiungere il caso previsto dall’estensione.

Questo scenario viene documentato come discrepanza funzionale/non implementazione del flusso previsto.

---

## Nota su UC-12

UC-12 richiede che esista già una conversazione avviata dall’operatore. Il file Selenium copre il main scenario e l’estensione della reply vuota:

- `test_uc12_citizen_can_reply_to_message_thread`
- `test_uc12_empty_reply_is_rejected`

Eventuali problemi in UC-10 o UC-11 possono impedire il setup di UC-12, perché la conversazione dipende dal fatto che l’operatore abbia potuto accedere a un report e inviare un messaggio. Tuttavia, senza una prova in cui la conversazione esiste già e la reply del cittadino fallisce comunque, UC-12 viene trattato come impatto indiretto e non come bug autonomo separato.

