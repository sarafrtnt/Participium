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
C1: notification.report_id is None

### Structural Lower Bound
Una lista con almeno un elemento permette di attraversare tutti i nodi. Inoltre abbiamo solo un return, quindi il minimo è 1.

### Node Coverage
Nei Nodi è presente un if, quindi servono 2 test per copire l'output true e false. 
| Test | Input | Reached nodes |
| :---- | :------- | :------------ |
| N1 | | entry, C1, update, return|

### Edge Coverage
//S->C1->T->C1, C1->F, almeno 3, C1->T, C1->F e T->C1 ma posso coprire tutto in un solo test

| Test | Input | Edges covered |
| :---- | :------- | :------------ |
| E1 | |S->C1->T->C1->F->return|

### Condition Coverage
//condizione C1 True o False = 2 test ne basta 1
| Condition | T requires | F requires |
| :---- | :------- | :------------ |
| C1 | | |

### Loop Coverage
//Potenzialmente infiniti, equivalenti alla lunghezza di notification. copriamo i casi
//ciclo non iniziato, 1 giro, 2+ giri

| Test | Input | Iterations | Notes |
| :---- | :------- | :------- | :----------- |
|L0 | [] | 0 | immediate exit
|L1 | [1] | 1 | body executed once
| L2| [1, -1] | 2 | two iterations

### Path Coverage
//Potenzialmente infiniti, equivalenti alla lunghezza di notification. copriamo i casi
//ciclo non iniziato, 1 giro, 2+ giri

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

