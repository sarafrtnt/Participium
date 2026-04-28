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

![CFG_notify_status_change](../../data/img/CFG_notify_status_change.svg)

### Atomic Conditions
- C1: `for recipient in recipients` (loop guard)
- C2a: `recipient is None`
- C2b: `recipient.id in seen`

### Structural Lower Bound

### Node Coverage

| Test | Input | Percorso | Final return |
|:--| :-----| :------| :------|
| T1 | [ ] | 1 -> 2 -> 3 | `None` |
| T2 | [User1] | 1 -> 2 -> 4 -> 5 -> 2 -> 3 | `None` |
| T3 | [None] | 1 -> 2 -> 4 -> 6 -> 2 -> 3 | `None` |

```python
notify_status_change([ ], report, body)
notify_status_change([User1], report, body)
notify_status_change([None], report, body)
```

#### Note
Ho utilizzato dei numeri per definire il percorso dei signoli test. Per il corrispettivo nodo, guardare il Control Flow Graph.


### Edge Coverage
Archi rilevanti:
- 1 -> 2
- 2 -> 3 (C1: F) 
- 2 -> 4 (C1: T)
- 4 -> 5 (C2a && C2b: F)
- 4 -> 6 (C2a: T || (C2a: F && C2b: T))

In questo caso, i test che verificano la Node Coverage sono gli stessi che verificano l'Edge Coverage.

### Condition Coverage
| Test | Input | C1 | C2a | C2a |
|:--| :-----| :------| :-----| :---|
| C2t | [ ] | `False` | Non Valutata | Non Valutata |
| C2t | [None] | `True` -> `False` | `True` | Non Valutata |
| C3t | [User1] | `True` -> `False` | `False` | `False` |
| C4t | [User1, User1] | `True` -> `False` | `False` | `False` -> `True` | 

### Loop Coverage

| Test | Input | Iterazioni |
|:--| :-----| :------|
| L1 | [ ] | 0 |
| L2 | [User1] | 1 |
| L3 | [User1, User2, ..., UserN] | > 1 |

### Path Coverage
Tutti i percorsi sono coperti dalle condizioni enunciate nella sezione "Condition Coverage".

```python
notify_status_change([ ], report, body) # 0 iterazioni
notify_status_change([User1], report, body) # 1 iterazione
notify_status_change([None], report, body) # 1 iterazione
notify_status_change([User1, User1], report, body) # 2 iterazioni
```

### Minimal Suite Test
```python
notify_status_change([ ], report, body)
notify_status_change([User1], report, body) 
notify_status_change([None], report, body)
notify_status_change([User1, User1], report, body)
```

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

