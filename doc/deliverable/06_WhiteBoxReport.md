## 1 `ReportService.create_report`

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

## 2 `MessagingService._resolve_recipient`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage
S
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

![imm](../../data/img/CFG_notification_count.drawio.svg)

### Atomic Conditions
C1: notification.report_id is None

### Structural Lower Bound
Una lista con almeno due elementi permette di attraversare tutti i nodi e gli edge. Inoltre abbiamo solo un return, quindi il minimo è 1.

### Node Coverage
Nei Nodi è presente un if, quindi servirebbero 2 test per copire l'output true e false, tuttavia una singola lista che contiene un elemento con Id uguale a None e Id diverso da None testa entrambi i branch.
| Test | Input | Reached nodes |
| :---- | :------- | :------------ |
| N1 | {None, 10} | Start, For, C1, C1, update, return|

### Edge Coverage
In totale sono 7 edge di cui dopo il For, 2 possibili edge: Return e C1. Da C1 ci sono 2 possibili edge:  C1->True, C1->False. Come in precedenza basta tuttavia un test per coprirli tutti.

| Test | Input | Edges covered |
| :---- | :------- | :------------ |
| E1 | {None, 10} |S->For->C1->T->For->C1->Update->False->return|

### Condition Coverage
C'è sola condizione C1, basata sul report_id. Come in precedenza, un test che comprende una lista che abbia 2 notifiche, una con id a None e una con un id valido, è sufficiente per testare entrambi i risultati
| Condition | T requires | F requires |
| :---- | :------- | :------------ |
| C1 | report_id=None| report_id!=None |

### Loop Coverage
è presente un loop, per testarlo copriamo i casi di ciclo non iniziato, 1 iterazione, 2+ iterazioni

| Test | Input | Iterations | Notes |
| :---- | :------- | :------- | :----------- |
|L0 | [] | 0 | Uscita Immediata
|L1 | [01] | 1 | Corpo eseguito una volta
|L2| [None, 01, 02] | 2 | tre iterazioni

### Path Coverage
Potenzialmente infiniti, equivalenti alla lunghezza della lista di notification. copriamo i casi di ciclo non iniziato, 1 iterazione, 2+ iterazioni


### Minimal Suite Test

|Criterion |Min tests
| :---- | :----- |
|Node |1
|Edge |1
|Condition | 2
|Path |∞ (Approssimati a 3 dai test per loop coverage)
|Loop |3 (0, 1, 2+)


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

