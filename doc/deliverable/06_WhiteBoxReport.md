## 1 `ReportService.create_report`

### Control Flow Graph

![img](../../data/img/cfg_create_report.svg)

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
| CC13   | - | `self.get_report(report.id)`| C9 F|

### Loop Coverage
| Test| Input (photos) |Obiettivo Loop Coverage|Risultato Atteso |
| :--- | :---  | :----- | :--- |
|LC1 | `photos = []` | Iterazioni: 0, salta entrambi i cicli | ValidationError (At least one photo required)| 
|LC2 | `photos = [ph1]` | Iterazioni: 1 entra nei cicli una sola volta|Successo (Report con 1 foto)|
|LC3|`photos = [ph1, ph2]` | iterazioni: 2 | Successo (Report con 2 foto)|
|LC4|`photos = [ph1, ph2, ph3]`|Limite massimo, iterazioni: 3, testa il limite massimo di foto | Successo (Report con 3 foto)|
|LC5 |`photos = [p1, p2, p3, p4]`| Oltre il limite |ValidationError (Max 3 photos)|

### Path Coverage

### Minimal Suite Test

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

