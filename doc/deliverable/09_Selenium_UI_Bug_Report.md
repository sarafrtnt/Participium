# Task 09 - Report bug Selenium UI Acceptance Testing

Questo documento riassume i bug e le discrepanze di implementazione individuati durante il Selenium UI acceptance testing e durante le successive verifiche manuali con DevTools del browser.

## Riepilogo

| ID | Use case | Tipo | Descrizione breve | Evidenza |
| :-- | :-- | :-- | :-- | :-- |
| BUG-UC03-01 | UC-03 Submit report | Discrepanza parziale rispetto alla specifica | Se vengono caricate più di tre foto, il frontend scarta automaticamente quelle in eccesso invece di chiedere all’utente di correggere manualmente la selezione. | `Discrepanza_implementazione_documentazione_submit_report_4foto.png` |
| BUG-UC05-01 | UC-05 Search and filter reports | Bug di coerenza della vista pubblica | Le richieste filtrate vengono inviate correttamente, ma statistiche pubbliche e informazioni visibili restano globali o stale. | `BUG_UC05_filtro_su_data*.png`, `BUG_UC05_filtro_su_category*.png` |
| BUG-UC07-01 | UC-07 Follow report | Bug di sincronizzazione dello stato frontend | Il follow viene salvato lato backend, ma la pagina dettaglio non si aggiorna dopo il primo click. | `BUG_UC07_*.png` |
| BUG-UC10-UC11-01 | UC-10 Manage report / UC-11 Send message to citizen | Bug intermittente/flaky | L’assegnazione di un report da parte dell’operatore talvolta fallisce con `/assign` → `401 Unauthorized`, bloccando UC-10 e il setup di UC-11. | `BUG_UC10_UC11_unauthorized_operator.png` |
| BUG-UC15-01 | UC-15 Manage citizen profile | Bug di validazione | Un file non valido come immagine profilo viene accettato come aggiornamento riuscito. | `BUG_UC15.png` |

---

## BUG-UC03-01 - Più di tre foto vengono troncate automaticamente

**Use case:** UC-03 - Submit report  
**Estensione collegata:** 6b - More than three photos attached  
**Tipo:** Discrepanza parziale tra documentazione e implementazione  
**Severità:** Bassa / Media, a seconda di quanto rigidamente viene interpretata la documentazione

### Descrizione

La documentazione ufficiale dello use case dice che, quando vengono allegate più di tre foto, il sistema dovrebbe rifiutare gli allegati in eccesso e chiedere al cittadino di ridurre il numero di foto.

Durante il testing, l’applicazione rispetta il limite massimo di tre foto, ma lo fa automaticamente. Quando l’utente seleziona quattro foto, il frontend conserva solo le prime tre, mostra un messaggio informativo/di errore e permette comunque di inviare il report.

### Passi per riprodurre

1. Effettuare il login come cittadino.
2. Aprire la pagina di creazione nuovo report.
3. Compilare un form valido.
4. Selezionare quattro file immagine.
5. Osservare il messaggio mostrato dal frontend.
6. Inviare il report.

### Comportamento atteso

Il sistema dovrebbe chiedere al cittadino di ridurre manualmente il numero di foto allegate prima di permettere il submit.

### Comportamento reale

Il frontend mostra il messaggio:

```text
A report can contain at most 3 photos. Only the first 3 have been selected.
```

Il numero di foto selezionate diventa 3 e il report può comunque essere inviato con successo.

### Evidenza

![UC-03 discrepanza più di tre foto](../../data/img/09_bugs/Discrepanza_implementazione_documentazione_submit_report_4foto.png)

### Conclusione

L’applicazione rifiuta effettivamente l’allegato in eccesso, perché la quarta foto viene esclusa. Tuttavia, non chiede davvero al cittadino di ridurre manualmente il numero di foto. Il comportamento è quindi una discrepanza parziale rispetto a UC-03 estensione 6b.

---

## BUG-UC05-01 - La vista pubblica filtrata resta incoerente dopo l’applicazione dei filtri

**Use case:** UC-05 - Search and filter reports  
**Tipo:** Bug di coerenza frontend / vista stale  
**Severità:** Media

### Descrizione

UC-05 prevede che un visitatore possa filtrare i report pubblicati per categoria, stato, periodo temporale e ordinamento. Dopo il click su **Apply filters**, la pagina dovrebbe mostrare solo i report compatibili con i filtri selezionati. Se nessun report corrisponde ai filtri, dovrebbe essere mostrato uno stato vuoto chiaro.

Le verifiche manuali mostrano che la richiesta filtrata viene inviata correttamente e riceve risposta `200`. Tuttavia, la pagina non aggiorna in modo coerente tutte le informazioni visibili. In particolare, la sezione **Public statistics** può continuare a mostrare informazioni globali o stale, non compatibili con i filtri applicati.

### Passi per riprodurre - filtro per data

1. Aprire la home page pubblica.
2. Impostare un intervallo temporale futuro, ad esempio:
   - Date from: `01/01/2999, 00:00`
   - Date to: `31/12/2999, 23:58`
3. Cliccare **Apply filters**.
4. Osservare la tab Network e la sezione **Public statistics**.

### Comportamento atteso

Con un filtro temporale nel 2999 non dovrebbe essere mostrato nessun report del 2026. La lista dei report pubblici e le statistiche pubbliche dovrebbero riflettere il filtro selezionato oppure mostrare uno stato vuoto.

### Comportamento reale

Il frontend invia una richiesta filtrata, ad esempio:

```text
reports?date_from=2999-01-01...
```

La richiesta riceve status `200`, ma la sezione **Public statistics** continua a mostrare dati relativi a un report del 2026, ad esempio:

```text
Total published reports: 1
Roads and Urban Furniture: 1
Trend: 2026-05-21: 1
```

### Evidenza - filtro per data

![UC-05 richiesta filtro data](../../data/img/09_bugs/BUG_UC05_filtro_su_data.png)

![UC-05 risultato filtro data incoerente](../../data/img/09_bugs/BUG_UC05_filtro_su_data_RESULT.png)

### Passi per riprodurre - filtro per categoria

1. Aprire la home page pubblica.
2. Selezionare una categoria diversa da quella del report attualmente visibile, ad esempio **Public Lighting**.
3. Cliccare **Apply filters**.
4. Osservare la tab Network e la sezione **Public statistics**.

### Comportamento atteso

La lista dei report pubblici e le statistiche dovrebbero riflettere la categoria selezionata.

### Comportamento reale

Il frontend invia una richiesta del tipo:

```text
reports?category_id=4&sort=desc
```

La richiesta riceve status `200`, ma la sezione **Public statistics** può continuare a mostrare:

```text
Roads and Urban Furniture: 1
```

che è incoerente con la categoria selezionata **Public Lighting**.

### Evidenza - filtro per categoria

![UC-05 richiesta filtro categoria](../../data/img/09_bugs/BUG_UC05_filtro_su_category.png)

![UC-05 risultato filtro categoria incoerente](../../data/img/09_bugs/BUG_UC05_filtro_su_category_RESULT.png)

### Impatto sui test Selenium

Alcuni test UC-05 possono comunque passare se usano filtri compatibili con il report già visibile. Per esempio, se il report visibile appartiene già alla categoria selezionata, la pagina può sembrare corretta anche se il filtro non aggiorna davvero tutta la vista. Lo stesso può accadere con un intervallo temporale molto ampio, come `2000 → 2999`, che include comunque i report esistenti.

### Conclusione

Il form dei filtri invia le richieste correttamente, ma il frontend non aggiorna in modo coerente l’intera vista pubblica dopo l’applicazione dei filtri. La sezione **Public statistics** sembra rimanere globale o stale, rendendo la vista filtrata fuorviante.

---

## BUG-UC07-01 - L’azione di follow viene salvata, ma la UI resta stale dopo il primo click

**Use case:** UC-07 - Follow report  
**Tipo:** Bug di sincronizzazione dello stato frontend  
**Severità:** Media

### Descrizione

Un cittadino autenticato dovrebbe poter seguire un report e ricevere immediatamente una conferma visiva. Il comportamento atteso è che il bottone cambi da **Follow report** a **Unfollow report** e che il numero di follower aumenti.

Durante la verifica manuale, il primo click invia correttamente una richiesta al backend, che risponde `200`. Tuttavia, la UI resta invariata. Dopo un refresh della pagina, lo stato salvato viene mostrato correttamente.

### Passi per riprodurre

1. Effettuare il login come cittadino.
2. Aprire il dettaglio di un report pubblico.
3. Cliccare **Follow report** una sola volta.
4. Osservare la tab Network e la pagina dettaglio.
5. Aggiornare la pagina.
6. In alternativa, cliccare il bottone due volte e osservare lo stato visibile.

### Comportamento atteso

Dopo un solo click:

```text
Button: Unfollow report
Followers: 1
```

Il frontend dovrebbe riflettere subito l’azione di follow riuscita.

### Comportamento reale

Dopo il primo click:

```text
Request: follow -> 200
Button: Follow report
Followers: 0
```

Dopo il refresh della pagina:

```text
Button: Unfollow report
Followers: 1
```

Con un doppio click, vengono inviate due richieste `follow` e la UI finisce per mostrare lo stato aggiornato.

### Evidenza

Stato iniziale:

![UC-07 stato iniziale](../../data/img/09_bugs/BUG_UC07_schermata_partenza.png)

Dopo il primo click:

![UC-07 dopo primo click](../../data/img/09_bugs/BUG_UC07_1click.png)

Dopo refresh della pagina:

![UC-07 dopo refresh](../../data/img/09_bugs/BUG_UC07_dopo_refresh_pagina.png)

Dopo doppio click:

![UC-07 dopo doppio click](../../data/img/09_bugs/BUG_UC07_doppio_click.png)

### Conclusione

Il backend sembra salvare correttamente il follow, ma il frontend non aggiorna lo stato locale della pagina dettaglio dopo la prima risposta positiva. Lo stato visibile viene aggiornato solo dopo un refresh completo della pagina o dopo una seconda interazione.

---

## BUG-UC10-UC11-01 - Fallimento intermittente dell’assegnazione operatore con 401 Unauthorized

**Use case:** UC-10 - Manage report; UC-11 - Send message to citizen  
**Tipo:** Bug intermittente / flaky implementation bug  
**Severità:** Alta, quando riprodotto

### Descrizione

Durante UC-10, l’operatore dovrebbe poter assegnare un report pending cliccando **Assign**. Il comportamento atteso è che il report venga rimosso da **Pending reports** e compaia in **Assigned reports**. Questo passaggio è anche una precondizione del main scenario UC-11, perché l’operatore deve avere un report assegnato o gestibile prima di poter inviare un messaggio al cittadino.

Il comportamento osservato è intermittente. In alcune esecuzioni, il flusso funziona correttamente e i test automatici passano. In altre esecuzioni, dopo il click su **Assign**, il report resta in **Pending reports**, non compare in **Assigned reports** e la dashboard operatore mostra errori come:

```text
Authentication required.
```

oppure:

```text
Unable to load operator dashboard.
```

La verifica manuale con DevTools ha confermato che, quando il bug si manifesta, la richiesta `/assign` restituisce:

```text
401 Unauthorized
```

Questo accade anche se la UI sembra mostrare una sessione operatore autenticata, perché nella navbar compaiono **Operator** e **Logout**.

### Passi per riprodurre

1. Effettuare il login come operatore.
2. Aprire la dashboard operatore.
3. Individuare un report nella sezione **Pending reports**.
4. Cliccare **Assign**.
5. Osservare la tab Network e le liste dei report.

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

### Impatto sui test

Il bug impatta direttamente i test UC-10 che dipendono dall’assegnazione del report, per esempio:

```text
test_uc_10_operator_updates_report_and_citizen_receives_notification
```

Può anche bloccare il main scenario UC-11, perché il setup del test richiede che un report venga assegnato all’operatore prima dell’invio del messaggio.

### Conclusione

Il problema sembra legato a una gestione instabile dell’autenticazione o della sessione durante il workflow di assegnazione dell’operatore. La UI mostra uno stato autenticato, ma il backend talvolta rifiuta la richiesta di assegnazione come non autorizzata.

---

## BUG-UC15-01 - Una profile picture non valida non viene rifiutata

**Use case:** UC-15 - Manage citizen profile  
**Estensione collegata:** 4a - Uploaded profile picture is invalid  
**Tipo:** Bug di validazione  
**Severità:** Media

### Descrizione

UC-15 richiede che il caricamento di una profile picture non valida venga rifiutato e che lo stato precedente del profilo venga mantenuto.

Durante il test Selenium è stato selezionato come immagine profilo un file non immagine:

```text
invalid_profile_picture.txt
```

Dopo il click su **Save profile**, l’applicazione non mostra un errore. Al contrario, mostra un messaggio di successo.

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

### Osservazione dal test Selenium

Il test Selenium `test_uc_15_invalid_profile_picture_is_rejected` fallisce perché:

```text
dashboard-error: False
profile-success: True
```

### Conclusione

UC-15 estensione 4a non è implementata correttamente. Il caricamento di una profile picture non valida viene accettato, oppure viene ignorato come aggiornamento riuscito, invece di essere rifiutato con un errore visibile.

---

## Conclusione generale

I difetti individuati durante il Selenium UI acceptance testing riguardano soprattutto sincronizzazione dello stato frontend e validazione degli input:

- UC-05 e UC-07 mostrano stati frontend stale o incoerenti dopo operazioni API concluse con successo.
- UC-10/UC-11 mostrano un problema intermittente di autorizzazione durante l’assegnazione di un report da parte dell’operatore.
- UC-15 non gestisce correttamente la validazione di un file non valido come profile picture.
- UC-03 è una discrepanza parziale tra comportamento documentato e comportamento implementato, più che un grave fallimento funzionale.
