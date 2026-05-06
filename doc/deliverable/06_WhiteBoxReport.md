## 1 `ReportService.create_report`

### Control Flow Graph

![img](../../data/img/control_flow_graph_create_report_colored.drawio.svg)

### Atomic Conditions
* C1: `category_id is not None`
* C2: `resolved_category_id`
* C3a: `not category`
* C3b: `not category.is_active` — combined via `or`
* C4a: `not title`
* C4b: `not description` — combined via `or`
* C5a: `latitude is None`
* C5b: `longitude is None` — combined via `or`
* C6: `for photo in photos`
* C7a: `photo`
* C7b: `photo.filename` — combined via `and`
* C8: `not valid_photos`
* C9: `len(valid_photos) > 3`

### Structural Lower Bound
Ci sono 5 if indipendenti e 2 try-except che potrebbero far terminare il programma. Considerando anche il caso di successo il structural lower bound è 8.

### Node Coverage

| Test | Input | Final return |
| :--- | :---  | :----- |
| N1   | `category_id = 'abc'` | `ValidationError("A valid active category is required.")`|
| N2   | `category_id = 999` (id inesistente) | `ValidationError("A valid active category is required.")`| 
| N3   | `title = ""` | `ValidationError("Title and description are required.")`|
| N4   | `latitude = None` | `ValidationError("Latitude and longitude are required.")`|
| N5   | `latitude = 'abc'` | `ValidationError("Latitude and longitude must be valid numbers.")`|
| N6   | `photos = []` | `ValidationError("At least one photo is required.")`|
| N7   | `photos = [ph1, ph2, ph3, ph4]` | `ValidationError("A report can contain at most 3 photos.")`|
| N8   | - | `self.get_report(report.id)`|
---
Note: è stato specificato il parametro di input che causa il comportamento ipotizzando che tutti gli altri parametri passati siano validi.

### Edge Coverage
| Test | Input | Visited |
| :--- | :---  | :----- |
| E1   | `category_id = 'abc'` | C1 T e CATCH primo try-catch|
| E2 | `'category_id = "1"`|  C1 T e SUCCESS primo try-catch C2 T, C3a F, C3b F| 
| E3 | `category_id = None` | C1 F, C2 F, C3 T| 
| E4   | `title = ""` | C4 T|
| E5   | `latitude = None` | C4 F, C5 T|
| E6   | `latitude = 'abc'` | C5 F, CATCH di try-catch del float(latitude)|
| E7   | `photos = []` | SUCCESS di try-catch del float(latitude), C6 F, C8 T|
| E8  | `photos = [ph1, ph2, ph3, ph4]` | C6 T, C7 T, C8 F, C9 T|
|   E9   | `photos = [ph1, invalid_photo]`| C7 F| 
| E10   | - | `self.get_report(report.id)`| C9 F|


### Condition Coverage
| Test | Input | Covered conditions |
| :--- | :---  | :----- |
| CC1   | `category_id = 'abc'` | C1 T e CATCH primo try-catch|
| CC2 | `'category_id = "1"`|  C1 T e SUCCESS primo try-catch C2 T, C3a F, C3b F| 
| CC3 | `category_id = None` | C1 F, C2 F, C3a T| 
| CC4 | `category_id = 1` e `category.is_active = false` | C3b T| 
| CC5   | `title = ""` | C4a T|
| CC6   | `description = ""` | C4b T|
| CC7   | `latitude = None` | C4a F, C4b F, C5a T|
| CC8   | `longitude = None` | C4a F, C4b F, C5b T|
| CC9   | `latitude = 'abc'` | C5a F, C5b F, CATCH di try-catch del float(latitude)|
| CC10   | `photos = []` | SUCCESS di try-catch del float(latitude), C6 F, C8 T|
| CC11  | `photos = [ph1, ph2, ph3, ph4]` | C6 T, C7a T, C7b T, C8 F, C9 T|
|   CC12   | `photos = [ph1, None, photo.filename = None]`| C7a F, C7b F| 
| CC13   | tutti parametri validi passati | C9 F|

### Loop Coverage
| Test| Input (photos) |Obiettivo Loop Coverage|Risultato Atteso |
| :--- | :---  | :----- | :--- |
|LC1 | `photos = []` | Iterazioni: 0, salta entrambi i cicli | ValidationError (At least one photo required)| 
|LC2 | `photos = [ph1]` | Iterazioni: 1 entra nei cicli una sola volta|Successo (Report con 1 foto)|
|LC3|`photos = [ph1, ph2]` | iterazioni: 2 | Successo (Report con 2 foto)|
|LC4|`photos = [ph1, ph2, ph3]`|Limite massimo, iterazioni: 3, testa il limite massimo di foto | Successo (Report con 3 foto)|
|LC5 |`photos = [p1, p2, p3, p4]`| Oltre il limite |ValidationError (Max 3 photos)|

### Path Coverage
Ogni volta che è presente un if o un except che lancia una ValidationError si interrompe un path, dunque il numero di path è limitato. Senza considerare che il for può avere n iterazioni e quindi creare infiniti path, e trattandolo come un bivio dove o si entra nel for o si esce si hanno:
* Path 1: errore nella conversione int(category_id)
* Path 2: categoria non trovata (Category è None)
* Path 3: categoria trovata ma non attiva
* Path 4: titolo mancante (not title)
* Path 5: titolo presente, ma descrizione mancante (not description)
* Path 6: latitudine mancante (latitude is None)
* Path 7: latitudine presente, ma longitudine mancante (longitude is None)
* Path 8: errore nella conversione float() delle coordinate
* Path 9: nessuna foto valida dopo il filtraggio (not valid_photos)
* Path 10: troppe foto valide (len > 3)
* Path 11: Tutti i controlli passano

### Minimal Suite Test

Questa suite soddisfa i criteri di Node, Edge, Condition, Loop (0, 1, 3, >3 iterazioni) e Path Coverage.

| ID | Scenario di Test | Input | Obiettivo di Copertura | Risultato Atteso |
| :--- | :--- | :--- | :--- | :--- |
| T01 | Conversione ID fallita | `category_id = "non_num"` | Node (Exception 1), Edge (Try-Except) | `ValidationError` |
| T02 | Categoria assente | `category_id = None` | Edge (Ternario), C3a | `ValidationError` |
| T03 | Categoria disattivata | `is_active = False` | C3b | `ValidationError` |
| T04 | Titolo mancante | `title = ""` | C4a | `ValidationError` |
| T05 | Descrizione mancante | `description = ""` | C4b | `ValidationError` |
| T06 | Latitudine mancante | `latitude = None` | C5a | `ValidationError` |
| T07 | Longitudine mancante | `longitude = None` | C5b| `ValidationError` |
| T08 | Coordinate invalide | `latitude = "abc"` | Node (Exception 2), Edge (Try-Except) | `ValidationError` |
| T09 | Lista foto vuota | `photos = []` | Loop (0 iterazioni), C8 | `ValidationError` |
| T10 | Filtraggio foto | `photos = [ph1, None, ph_no_name]` | C7a, C7b, Loop (Filtro) | Successo (1 foto) |
| T11 | Limite massimo foto | `photos = [p1, p2, p3, p4]` | Loop (>3), C9 | `ValidationError` |
| T12 | Path di successo con numero minimo di foto | Dati corretti, 1 foto | Loop (1 iterazione), Path (Successo) | `Report Object` |
| T13 | Path di successo con numero massimod di foto | Dati corretti, 3 foto | Loop (3 iterazioni) | `Report Object` |

### Giustificazione della Suite

*   Analisi delle Condizioni: i test T04-T05 e T06-T07 sono separati per garantire che entrambi i lati degli operatori `OR` siano stati valutati singolarmente
*   Copertura dei Cicli: copre i casi critici del Loop Coverage: skip (T09), iterazione singola (T12), limite massimo (T13) e violazione del limite (T11)
*   Integrità del filtro delle foto non valide: il test T10 si assicura che il flusso scarti i dati sporchi senza interrompere l'intero processo

## 2 `MessagingService._resolve_recipient`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

## 3 `NotificationService.notify_status_change`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test


## 4 `NotificationService.count_unread_message_notifications_by_report`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test


## 5 `UserService.update_user`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

