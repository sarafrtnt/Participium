
## 1 `participium.services.auth_service.AuthService.authenticate`

Suggested test file: `test_authenticate.py`

Prototype: `authenticate(identifier: str, password: str) -> User`

| TC-ID | identifier | password | Expected | Fixture |
| :---- | :--------- | :------- | :------- | :------ |
| TC-01 | `"mario.rossi"` | `"password123"` | `User` (id=101) | `USER_ACTIVE` esistente |
| TC-02 | `"mario.rossi@example.com"` | `"password123"` | `User` (id=101) | `USER_ACTIVE` esistente |
| TC-03 | `"mario.rossi"` | `"wrong_pass"` | `AuthenticationError` | `USER_ACTIVE` esistente |
| TC-04 | `"non.esisto"` | `"password123"` | `AuthenticationError` | Nessun utente corrispondente |
| TC-05 | `"luca.inattivo"` | `"password123"` | `AuthenticationError` | `USER_INACTIVE` esistente |
| TC-06 | `"giulia.neri@example.com"` | `"password123"` | `AuthenticationError` | `USER_UNVERIFIED` esistente |
| TC-07 | `""` | `"password123"` | `AuthenticationError` | Sistema vuoto |
| TC-08 | `"MARIO.ROSSI"` | `"password123"` | `User` (id=101) | `USER_ACTIVE` esistente |

Come test boundary sono stati presi in considerazione il caso in cui viene passata una stringa vuota come identificatore (TC-07) e il caso in cui come identificatore viene passato uno username con caratteri maiuscoli ma che corrispondono a uno user reale (case insensitive).

## 2 `participium.core.utils.parse_date`

Suggested test file: `test_parse_date.py`

Prototype: `parse_date(value: str | None) -> datetime | None`

| TC-ID | value | Expected | Fixture |
| :---- | :---- | :------- | :------ |
| TC-01 | `"2026-04-19T11:42:00"` | `datetime("2026-04-19T11:42:00")` | - |
| TC-02 | `""` | `None` | - |
| TC-03 | `None` | `None` | - |
| TC-04 | `"19-04-2026"` | `ValueError` | - |
| TC-05 | `"2026-13-01"` | `ValueError` | - |
| TC-06 | `"2023-02-29"` | `ValueError` | - |
| TC-07 | `"2026-04-31"` | `ValueError` | - |
| TC-08 | `"1500-13-01"` | `ValueError` | - |
| TC-09 | `"2026.04.19"` | `ValueError` | - |

### Note
- TC-04: Formato errato;
- TC-05: Mese inesistente;
- TC-06: Anno non bisestile;
- TC-07: Giorno del mese non esistente;
- TC-08: Anno non supportato dal sistema;
- TC-09: Formato errato;

## 3 `participium.core.status_flow.ensure_transition_allowed`

Suggested test file: `test_status_flow.py`

Prototype: `ensure_transition_allowed(current_status: ReportStatus, next_status: ReportStatus) -> bool` 

Allowed transitions:
`Pending Approval -> Pending Approval | Assigned | Rejected`;
`Assigned -> Assigned | In Progress | Suspended | Resolved`;
`In Progress -> In Progress | Suspended | Resolved`;
`Suspended -> Suspended | In Progress | Resolved`;
`Rejected -> Rejected`;
`Resolved -> Resolved`.

| TC-ID | current_status | next_status | Expected | Fixture |
| :---- | :------------- | :---------- | :------- | :------ |
| TC-01 | Pending Approval | Pending Approval | True | * |
| TC-02 | Pending Approval | Assigned | True |  |
| TC-03 | Pending Approval | Rejected | True |  |
| TC-04 | Pending Approval | In Progress | Exception |  |
| TC-05 | Pending Approval | Resolved | Exception |  |
| TC-06 | Assigned | Assigned | True |  |
| TC-07 | Assigned | In Progress | True |  |
| TC-08 | Assigned | Suspended | True |  |
| TC-09 | Assigned | Pending Approval | Exception |  |
| TC-10 | Assigned | Resolved | True |  |
| TC-11 | In Progress | In Progress | True |  |
| TC-12 | In Progress | Suspended | True |  |
| TC-13 | In Progress | Resolved | True |  |
| TC-14 | In Progress | Assigned | Exception |  |
| TC-15 | In Progress | Rejected | Exception |  |
| TC-16 | In Progress | Pending Approval | Exception |  |
| TC-17 | Pending Approval | Suspended | Exception |  |
| TC-18 | Assigned | Rejected | Exception |  |
| TC-19 | Suspended | Suspended | True |  |
| TC-20 | Suspended | In Progress | True |  |
| TC-21 | Suspended | Resolved | True |  |
| TC-22 | Suspended | Assigned | Exception |  |
| TC-23 | Suspended | Rejected | Exception |  |
| TC-24 | Suspended | Pending Approval | Exception |  |
| TC-25 | Rejected | Rejected | True |  |
| TC-26 | Rejected | In Progress | Exception |  |
| TC-27 | Rejected | Resolved | Exception |  |
| TC-28 | Rejected | Assigned | Exception |  |
| TC-29 | Rejected | Suspended | Exception |  |
| TC-30 | Rejected | Pending Approval | Exception |  |
| TC-31 | Resolved | Resolved | True |  |
| TC-32 | Resolved | In Progress | Exception |  |
| TC-33 | Resolved | Rejected | Exception |  |
| TC-34 | Resolved | Assigned | Exception |  |
| TC-35 | Resolved | Suspended | Exception |  |
| TC-36 | Resolved | Pending Approval | Exception |  |
| TC-37 | None | None | Exception |  |

N.B. per tutti i casi la fixture comprende l'esistenza di un report

## 4 `participium.services.report_service.ReportService.create_report`

Suggested test file: `test_create_report.py`

Prototype: `create_report(reporter: User, category_id: int | str | None, title: str | None, description: str | None, latitude: float | str | None, longitude: float | str | None, photos: list[FileStorage], is_anonymous: bool = False) -> Report`

| TC-ID | reporter | category_id | title | description | latitude | longitude | photos | is_anonymous | Expected | Fixture |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-1 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | Report | - |
| TC-2 | VALID_REPORTER | None | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-3 | VALID_REPORTER | "1" | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-4 | VALID_REPORTER | 999 | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-5 | VALID_REPORTER | INACTIVE_CATEGORY.id | "Title" | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-6 | VALID_REPORTER | 1 | None | "Description" | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-7 | VALID_REPORTER | 1 | "Title" | None | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-8 | VALID_REPORTER | 1 | None | None | 1.0 | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-9 | VALID_REPORTER | 1 | "Title" | "Description" | None | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-10 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | None | [VALID_PHOTO] | True | ValidationError | - |
| TC-11 | VALID_REPORTER | 1 | "Title" | "Description" | None | None | [VALID_PHOTO] | True | ValidationError | - |
| TC-12 | VALID_REPORTER | 1 | "Title" | "Description" | "abc" | 1.0 | [VALID_PHOTO] | True | ValidationError | - |
| TC-13 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | "abc" | [VALID_PHOTO] | True | ValidationError | - |
| TC-14 | VALID_REPORTER | 1 | "Title" | "Description" | "abc" | "abc" | [VALID_PHOTO] | True | ValidationError | - |
| TC-15 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | [] | True | ValidationError | - |
| TC-16 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | INVALID_SET_PHOTO_NO_FILENAME | True | ValidationError | - |
| TC-17 | VALID_REPORTER | 1 | "Title" | "Description" | 1.0 | 1.0 | INVALID_SET_PHOTO_TOO_MANY | True | ValidationError | - |
---
**Fixture**:
per i test è necessario che il database sia popolato almeno da un VALID_REPORTER (tipo User v), un INACTIVE_CATEGORY (Tipo Category con attributo is_active=False) e VALID_PHOTO e INVALID_PHOTO (tipo FileStorage la prima con filename valido, la seconda con filename=none).<br><br>
**Note**: nel test TC-4 si considera il caso in cui ci sia ValidationError a causa dell'inserimento di un id di uno User che non è presente nel database.
## 5 `participium.services.report_service.ReportService.update_status`

Suggested test file: `test_update_status.py`

Prototype: `update_status(report_id: int, operator: User, next_status_value: str, note: str | None = None) -> Report`

### Requirement

Il sistema deve permettere agli operatori autorizzati (ruolo OPERATOR o ADMIN)di aggiornare lo stato di una segnalazione (FR-13). Il sistema deve convalidare che la transizione sia permessa richiamando la logica di ensure_transition_allowed. Se lo stato viene impostato su REJECTED, è obbligatorio fornire una nota descrittiva (FR-19). Se il report non esiste, deve sollevare NotFoundError. <br>
Requirement Ref: FR-13, FR-19 <br>
Use Case Ref: UC-15, UC-17, UC-18, UC-19, UC-20 <br>

Criterion:
- ruolo dell'operatore (operator)

Predicate:
- operator.role in {Role.OPERATOR o Role.ADMIN} → valido
- operator.role == Role.CITIZEN → invalido (AuthorizationError)

Criterion:
- logica di transizione (stato attuale del report vs next_status_value)

Predicate:
- la transizione tra lo stato persistito e quello richiesto è ammessa dal grafo degli stati → valido
- la transizione viola le regole di progressione (es.ritorno da uno stato terminale) → invalido (ValidationError)

Criterion: 
- presenza della nota per stato REJECTED (FR-19)

Predicate: 
- next_status_value == REJECTED AND note non vuota → valido
- next_status_value == REJECTED AND note vuota/None → invalido (ValidationError)

Criterion: 
- esistenza della segnalazione (report_id)

Predicate: 
- report_id esistente nel database → valido
- report_id non esistente → invalido (NotFoundError)

Criterion:
- competenza per categoria 

Predicate:
- operator.category_id == report.category_id (o role == ADMIN) → valido
- operator.category_id != report.category_id → invalido (AuthorizationError)

Equivalence Classes (EC)

Per ruolo operatore:
- EC1: utente autorizzato (OPERATOR / ADMIN)
- EC2: utente non autorizzato (CITIZEN)

Per logica transizione:
- EC3: transizione valida secondo la macchina a stati
- EC4: transizione negata (es. tentativo di riaprire un report RESOLVED)

Per nota di rifiuto:
- EC5: stato != REJECTED (nota opzionale)
- EC6: stato == REJECTED con nota valida fornita (stringa non vuota)
- EC7: stato == REJECTED con nota assente o vuota.

Per esistenza report:
- EC8: report_id presente a sistema
- EC9: report_id inesistente o report_id < 0

Per competenza categoria:
- EC10: categoria operatore corrispondente a quella del report (o utente ADMIN)
- EC11: categoria operatore non corrispondente

Combinations of equivalence classes

Poiché il comportamento dipende sia dall'input che dallo stato caricato dal database, le combinazioni sono:
```
EC1 × EC8 × EC3 × EC5 × EC10
EC1 × EC8 × EC3 × EC6 × EC10
EC1 × EC8 × EC3 × EC7 × EC10
EC1 × EC8 × EC4 × EC10
EC1 × EC9
EC2 × EC8
EC1 × EC8 × EC3 × EC10
```

| TC-ID | report_id | operator | next_status_value | note | EC covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TC5-1 | `101` | `User(role=Role.ADMIN)` | `ReportStatus.ASSIGNED` | `"In carico"` | EC1, EC8, EC3, EC5, EC10 | `Report` | Report#101 in PENDING_APPROVAL |
| TC5-2 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.REJECTED` | `"Documentazione insufficiente"` | EC1, EC8, EC3, EC6, EC10 | `Report` | Report#101 (cat.1) in PENDING_APPROVAL |
| TC5-3 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.REJECTED` | `None` | EC1, EC8, EC3, EC7, EC10 | `ValidationError` | Report#101 in PENDING_APPROVAL |
| TC5-4 | `102` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.ASSIGNED` | `"Reset"` | EC1, EC8, EC4, EC10 | `ValidationError` | Report#102 in RESOLVED |
| TC5-5 | `101` | `User(role=Role.CITIZEN)` | `ReportStatus.ASSIGNED` | `"Errore"` | EC2, EC8 | `AuthorizationError` | Report#101 in PENDING_APPROVAL |
| TC5-6 | `999` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `"Test"` | EC1, EC9 | `NotFoundError` | ID non presente |
| TC5-7 | `101` | `User(role=Role.OPERATOR, operator.category_id=1)` | `ReportStatus.ASSIGNED` | `"Test"` | EC1, EC8, EC3, EC11 | `AuthorizationError` | Report#101 (cat.1) in PENDING_APPROVAL |


#### Note:
- Le combinazioni di classi di equivalenza identificate riflettono la gerarchia di controllo del sistema. Le classi EC9 (ID inesistente) e EC2 (Operatore non autorizzato) sono considerate "bloccanti": qualora queste condizioni si verifichino, il sistema interrompe l'esecuzione sollevando rispettivamente un NotFoundError o un AuthorizationError. In questi scenari, la validazione delle altre classi (come la correttezza della transizione o la presenza della nota) non viene eseguita, rendendo superfluo il test delle loro combinazioni.

- La colonna Fixture indica la pre-condizione necessaria nel database affinché il test sia significativo. Questo è fondamentale per le classi EC3 (transizione valida) e EC4 (transizione negata): la logica di update_status non riceve lo stato corrente come parametro, ma lo recupera dal database. Pertanto, i test vengono eseguiti manipolando preventivamente lo stato di partenza del report nel sistema (es. impostando il report in PENDING_APPROVAL o RESOLVED) prima di invocare il comando di aggiornamento.

- Il criterio di competenza per categoria (EC10, EC11) modella il vincolo per cui un OPERATOR può gestire solo segnalazioni appartenenti alla propria categoria (competenza territoriale/funzionale). La classe EC10 include sia il caso di corrispondenza tra category_id dell'operatore e del report, sia il caso del ruolo ADMIN, il quale possiede privilegi globali e scavalca nativamente il controllo di categoria. La classe EC11 rappresenta invece la violazione di tale vincolo, che deve sollevare un AuthorizationError.

Boundary: Autorizzazione (ruolo)

Testiamo il confine tra il ruolo cittadino (non autorizzato) e operatore (autorizzato).

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-1 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `None` | Exact boundary (Min authorized) | `Report` | Report#101 in PENDING_APPROVAL |
| TCB5-2 | `101` | `User(role=Role.ADMIN)` | `ReportStatus.ASSIGNED` | `None` | Upper boundary (Max authorized) | `Report` | Report#101 in PENDING_APPROVAL |
| TCB5-3 | `101` | `User(role=Role.CITIZEN)` | `ReportStatus.ASSIGNED` | `None` | Immediately below (Unauthorized) | `AuthorizationError` | Report#101 in PENDING_APPROVAL |

Boundary: Validazione della nota obbligatoria (FR-19)

Testiamo il limite della stringa note quando lo stato è REJECTED.

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-4 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.REJECTED` | `"A"` | Exact boundary (min length 1) | Report | Report#101 in PENDING_APPROVAL |
| TCB5-5 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.REJECTED` | `""` | Immediately below (empty string) | `ValidationError` | Report#101 in PENDING_APPROVAL |
| TCB5-6 | `101` | `User(role=Role.OPERATOR)` | `ReportStatus.REJECTED` | `" "` | Immediately below (whitespace) | `ValidationError` | Report#101 in PENDING_APPROVAL |


Boundary: esistenza del Report (report_id)

Testiamo il confine dell'ID nel database.

| TC-ID | report_id | operator | next_status_value | note | Boundary covered | Expected | Fixture |
| :---- | :-------- | :------- | :---------------- | :--- | :------- | :--------| :------ |
| TCB5-7 | `1` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `None` | Exact boundary (Min valid ID) | `Report` | Report#1 esistente |
| TCB5-8 | `0` | `User(role=Role.OPERATOR)` | `ReportStatus.ASSIGNED` | `None` | Immediately below (Invalid ID) | `NotFoundError` | - |




## 6 `participium.services.report_service.ReportService.list_public_reports`

Suggested test file: `test_public_reports.py`

Prototype: `list_public_reports(category_id: int | None = None, status: ReportStatus | None = None, date_from: datetime | None = None, date_to: datetime | None = None, sort: str = "desc") -> list[Report]`

### Requirement

Il sistema deve fornire filtri di ricerca per categoria, stato della segnalazione e intervallo temporale di inserimento (FR-11). Deve garantire che per i report marcati come anonimi (report.is_anonymous == True) l'identità del segnalatore sia protetta nei risultati pubblici (FR-09). Deve, inoltre, validare che l'intervallo temporale sia logicamente corretto (data inizio precedente o uguale a data fine).<br>
Requirement Ref: FR-09, FR-11 <br>
Use Case Ref: UC-06 <br>

Criterion:
- intervallo temporale (date_from, date_to)

Predicate:
- date_from $\leq$ date_to (o parametri non forniti) → valido
- date_from $>$ date_to → invalido (ValidationError)

Criterion:
- privacy e anonimato (FR-09)

Predicate:
- report.is_anonymous == True → identità del segnalatore oscurata nel risultato → valido
- report.is_anonymous == False → identità del segnalatore visibile nel risultato → valido

Criterion:
- filtri di ricerca e corrispondenza dati (category_id, status)

Predicate:
- filtro specifico: category_id (o status) fornito → 'output include esclusivamente le segnalazioni corrispondenti a quel criterio → valido
- filtro assente: category_id (o status) == None → nessuna restrizione applicata alla ricerca per quel campo → valido
- match presente: esistono report nel database che corrispondono ai filtri applicati → ritorna list[Report] popolata → valido
- match assente: Nessun report nel database corrisponde ai filtri → ritorna [] (lista vuota) → valido (coerente con UC-06 Estensione 4a)

Criterion:
- ordinamento dei risultati (sort)

Predicate:
- valore esplicito: sort fornito dall'utente (es. "asc") → i risultati vengono ordinati secondo la direzione indicata → valido
- valore nullo/assente: sort non fornito (parametro omesso) → il sistema applica l'ordinamento predefinito "desc" (data decrescente) → valido 

Criterion:
- tipo e validità dei parametri di input (category_id, status, date_from, date_to, sort)

Predicate:
- category_id: 
  - intero $> 0$ o None → valido 
  - tipo non conforme o valore non ammesso ($\leq 0$) → invalido
- status: 
  - istanza di ReportStatus o valore nullo (None) → valido     
  - valore non definito nell'enumerazione ReportStatus → invalido
- date_from e date_to: 
   - oggetti datetime o valore nullo (None) → valido
   - stringhe non convertibili in data o tipi errati → invalido
- sort: 
  - valore appartenente al set di costanti ammesse ("asc", "desc") → valido
  - qualsiasi altro valore non supportato → invalido (o gestione tramite valore di default)


Equivalence Classes (EC)

Per intervallo temporale:
- EC1: intervallo cronologico valido o date non fornite ($date\_from \leq date\_to$)
- EC2: intervallo cronologico invertito ($date\_from > date\_to$)

Per privacy e anonimato (FR-09):
- EC3: segnalazione marcata come anonima (is_anonymous == True)
- EC4: segnalazione non anonima (is_anonymous == False)

Per filtri e corrispondenza dati:
- EC5: almeno un filtro applicato con occorrenze presenti nel database
- EC6: ricerca globale (nessun filtro applicato)
- EC7: filtri applicati senza match nel database (lista vuota)

Per l'ordinamento:
- EC8: direzione di ordinamento specificata esplicitamente ("asc" o "desc")
- EC9: direzione di ordinamento non fornita (applicazione del default "desc")

Per tipo e validità dei parametri:
- EC10: tutti i parametri di input sono conformi per tipo e dominio
- EC11: category_id non conforme (tipo errato o valore $\leq 0$)
- EC12: status non conforme (non presente nell'enumerazione)
- EC13: date_from o date_to non conformi (tipo errato)
- EC14: parametro sort con valore non supportato (es. "random")

Combinations of equivalence classes

Le combinazioni significative per testare i requisiti di filtraggio (FR-11), privacy (FR-09) e robustezza sono:

```
EC1 × EC6 × EC10 × EC9 × EC4   
EC1 × EC5 × EC10 × EC8 × EC4   
EC1 × EC7 × EC10               
EC1 × EC6 × EC10 × EC3         
EC2                            
EC11                           
EC12                           
EC13                           
EC14                           
```
#### Note:
- Le classi relative alla validazione dell'input (EC2, EC11, EC12, EC13, EC14) sono considerate "bloccanti". Se i parametri di input violano i vincoli di tipo (es. stringa invece di datetime) o i vincoli logici (es. date invertite o ID $\le 0$), il sistema interrompe l'esecuzione sollevando un ValidationError. In questi scenari, l'interazione con il database non avviene, rendendo superfluo il controllo dei match o della privacy (FR-09).

- A differenza della update_status, dove la Fixture preparava un singolo record, qui le Fixture definiscono lo stato complessivo del database. Per i test di filtraggio (TC6-2) e anonimato (TC6-4), è necessaria una pre-popolazione del DB con dati eterogenei per verificare che la query SQL generata applichi correttamente i filtri WHERE e le clausole di protezione della privacy.

- Si distingue tra errore di input (che genera ValidationError) e ricerca senza match (che genera lista vuota []). Il test TC6-5 valida specificamente che il sistema gestisca correttamente l'assenza di risultati senza andare in errore, soddisfacendo l'estensione 4a dello UC-06.

| TC-ID | category_id | status | date_from | date_to | sort | EC covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TC6-1 | `None` | `None`  | `2026-01-01`  | `2026-01-31` | `None`  | EC1, EC6, EC10, EC9, EC4 | `list[Report]`  | Report pubblici presenti |
| TC6-2 | `1` | `ASSIGNED`  | `2026-01-01`  | `2026-01-31` | `"asc"`  | EC1, EC5, EC10, EC8, EC4 | `list[Report]`  | Report Cat#1 in ASSIGNED |
| TC6-3 | `None` | `None`  | `2026-12-31`  | `2026-01-01` | `"desc"`  | EC2 | `ValidationError` | - |
| TC6-4 | `None` | `None`  | `None`  | `None` | `"desc"`  | EC1, EC6, EC10, EC3 | `list[Report]` | Report con is_anonymous=True |
| TC6-5 | `999` | `RESOLVED`  | `None`  | `None` | `"desc"`  | EC1, EC7, EC10 | `[]` | Nessun match nel DB |
| TC6-6 | `-5` | `None`  | `None`  | `None` | `"desc"`  | EC11 | `ValidationError` | - |
| TC6-7 | `None` | `INVALID`  | `None`  | `None` | `"desc"`  | EC12 | `ValidationError` | - |
| TC6-8 | `None` | `None`  | `"data_errata"`  | `None` | `"desc"`  | EC13 | `ValidationError` | - |
| TC6-9 | `None` | `None`  | `None`  | `None` | `"random"`  | EC14 | `ValidationError` | - |

Boundary: intervallo temporale (date_from vs date_to)

Testiamo la precisione del limite cronologico e l'inclusività dell'intervallo.

| TC-ID | category_id | status | date_from | date_to | sort | Boundary covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TCB6-1 | `None` | `None`  | `2026-05-01 10:00`  | `2026-05-01 10:00` | `"desc"`  | Exact boundary ($date\_from = date\_to$) | `list[Report]`  | Report creato in quell'istante |
| TCB6-2 | `None` | `None`  | `2026-05-01 10:00:01`  | `2026-05-01 10:00:00` | `"desc"`  | Immediately above ($date\_from > date\_to$) | `ValidationError`  | - |

Boundary: validità ID Categoria (category_id)

Testiamo il confine numerico degli identificativi delle categorie nel sistema.

| TC-ID | category_id | status | date_from | date_to | sort | Boundary covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TCB6-3 | `1` | `None`  | `None`  | `None` | `"desc"`  | Exact boundary (Min valid ID) | `list[Report]`  | Report in Cat#1 esistente |
| TCB6-4 | `0` | `None`  | `None`  | `None` | `"desc"`  | Immediately below (Invalid ID) | `ValidationError`  | - |
| TCB6-4 | `-1` | `None`  | `None`  | `None` | `"desc"`  | Negative boundary (Invalid ID) | `ValidationError`  | - |

Boundary: Parametro di Ordinamento (sort)

Testiamo il limite di accettazione della stringa di ordinamento, inclusa la sensibilità ai caratteri.

| TC-ID | category_id | status | date_from | date_to | sort | Boundary covered | Expected | Fixture |
| :---- | :---------- | :----- | :-------- | :------ | :--- | :------- | :------ | :-------|
| TCB6-5 | `None` | `None`  | `None`  | `None` | `"desc"`  | Exact match (Lower case) | `list[Report]`  | Report presenti |
| TCB6-6 | `None` | `None`  | `None`  | `None` | `"DESC"`  | Case sensitivity boundary | `ValidationError`  | - |
| TCB6-7 | `None` | `None`  | `None`  | `None` | `"des"`  | String truncation boundary | `ValidationError`  | - |

## 7 `participium.services.messaging_service.MessagingService.send_message`

Suggested test file: `test_send_message.py`

Prototype: `send_message(report: Report, sender: User, body: str) -> Message`

| TC-ID | report | sender | body | Expected | Fixture |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-1 | VALID_REPORT | CITIZEN_AUTHOR | VALID_BODY | Message | VALID_REPORT, CITIZEN_AUTHOR |
| TC-2 | VALID_REPORT | OPERATOR_GREEN | VALID_BODY | Message | VALID_REPORT, OPERATOR_GREEN |
| TC-3 | VALID_REPORT | ADMIN_USER | VALID_BODY | Message | VALID_REPORT, ADMIN_USER |
| TC-4 | VALID_REPORT | CITIZEN_STRANGER | VALID_BODY | AuthorizationError | VALID_REPORT, CITIZEN_STRANGER |
| TC-5 | VALID_REPORT | OPERATOR_LIGHTS | VALID_BODY | AuthorizationError | VALID_REPORT, OPERATOR_LIGHTS |
| TC-6 | VALID_REPORT | CITIZEN_AUTHOR | "   " | ValidationError | VALID_REPORT, CITIZEN_AUTHOR |
| TC-7 | VALID_REPORT | CITIZEN_AUTHOR | "" | ValidationError | VALID_REPORT, CITIZEN_AUTHOR |
| TC-8 | REPORT_NO_CAT | ADMIN_USER | VALID_BODY | ValidationError | REPORT_NO_CAT, ADMIN_USER |
| TC-9 | REPORT_NO_REP | ADMIN_USER | VALID_BODY | ValidationError | REPORT_NO_REP, ADMIN_USER |
---
**Note**: si è ipotizzato che un utente può accedere solo al thread di un proprio report (cioè se il campo reporter_id di report coincide con il campo id dello User di tipo CITIZEN) e che un operatore può rispondere solo nei thread che hanno come categoria la stessa del report (parametro category_id di operatore deve coincidere con quello di report_id). Nello specifico: OPERATOR_GREEN si occupa di categoria CAT_GREEN (la stessa del report fatto da CITIZEN_AUTHOR) e OPERATOR_LIGHTS si occupa di CAT_LIGHTS, incompatibile con quella del VALID_REPORT. Utenti di tipo ADMIN possono accedere a qualsiasi thread.<br>
I test 8 e 9 usano REPORT_NO_CAT per un report che non ha category_id (dunque nessun operatore può rispondere) e REPORT_NO_REP per un report senza reporter_id (nessuno User può accedere al thread).

## 8 `participium.core.security.verify_password`

Suggested test file: `test_verify_password.py`

Prototype: `verify_password(password: str, password_hash: str) -> bool`

| TC-ID | password | password_hash | Expected | Fixture |
| :---- | :------- | :------------ | :------- | :------ |
| TC-01 | "corretta" | hash(esempiopassw)  | True | Funzione di hash |
| TC-02 | "passerrata" | hash(esempiopassw)  | False | Funzione di hash  |
| TC-03 | "corretta"   | "INVALID"      | False     |  |
| TC-04 | ""       | "INVALID"      | False     |  |

## 9 `participium.services.notification_service.NotificationService.create_notification`

Suggested test file: `test_create_notification.py`

Prototype: `create_notification(user: User | None, notification_type: NotificationType, title: str, body: str, report: Report | None = None) -> Notification | None`

| TC-ID | user | notification_type | title | body | report | Expected | Fixture |
| :---- | :--- | :---------------- | :---- | :--- | :----- | :------- | :------ |
| TC-01 | `None`  | `SYSTEM` | `"Creazione Account"` | `"Creazione account avvenuta"`  | `None` | `None` | - |
| TC-02 | `User` | `STATUS_CHANGE` | `"Aggiornamento Stato"` | `"Stato segnalazione aggiornato"` | `Report` | `Notification` | Esiste `User` e `Report` |
| TC-03 | `User` | `MESSAGE` | `"Nuovo Messaggio"` | `"Aggiornamento conversazione operatore"` | `None` | `Notification` | Esiste `User` |
| TC-04 | `User` | `MESSAGE` | `""` | `"Aggiornamento conversazione operatore"` | `None` | `Notification` | Esiste User |
| TC-05 | `User` | `MESSAGE` | `"Nuovo Messaggio"` | `""` | `None` | `Notification` | Esiste `User` |

Ho aggiunto ulteriori test per soddisfare la coverage della funzione, in particolare la seguente parte di funzione:

```python
if user.email_notifications_enabled:
    try:
        self.email_gateway.send(user.email, title, body)
    except Exception:
        logger.exception("Email notification delivery failed for user_id=%s", user.id)
```

| TC-ID | email_enabled | simulate_error | Expected | Fixture |
| :---- | :---- | :---- | :---- | :----- |
| TC-06 | `True` | `False` | `True` | - |
| TC-07 | `False` | `False` | `False` | - |
| TC-08 | `True` | `True` | `True` | - |



## 10 `participium.services.user_service.UserService.update_profile`

Suggested test file: `test_update_profile.py`

Prototype: `update_profile(user: User, username: str | None = None, first_name: str | None = None, last_name: str | None = None, email_notifications_enabled: bool | None = None, profile_picture: FileStorage | None = None) -> User`

| TC-ID | user | username | first_name | last_name | email_notifications_enabled | profile_picture | Expected | Fixture |
| :---- | :--- | :------- | :--------- | :-------- | :-------------------------- | :-------------- | :------- | :------ |
| TC-01 | `user1` | `"nuovo.nome"` | `"Mario"` | `"Rossi"` | `True` | `FileStorage(filename="av.png")` | `User` aggiornato | `user1` esistente |
| TC-02 | `user1` | `None` | `"SoloNome"` | `None` | `None` | `None` | `User` (solo nome cambiato) | `user1` esistente |
| TC-03 | `user1` | `"user2.preso"` | `None` | `None` | `None` | `None` | `ValidationError` | `user1`, `user2` esistenti |
| TC-04 | `user1` | `None` | `None` | `None` | `None` | `None` | `User` (nessun cambiamento) | `user1` esistente |
| TC-05 | `user1` | `"user.originale"` | `None` | `None` | `None` | `None` | `User` (successo, stesso nick) | `user1` esistente |
| TC-06 | `user1` | `""` | `None` | `None` | `None` | `None` | `ValidationError` | `user1` esistente |
| TC-07 | `user1` | `None` | `None` | `None` | `False` | `FileStorage(filename="new.jpg")` | `User` (notifiche/foto cambiate) | `user1` esistente |
| TC-08 | `user1` | `"   "` | `None` | `None` | `None` | `None` | `ValidationError` | `user1` esistente |
