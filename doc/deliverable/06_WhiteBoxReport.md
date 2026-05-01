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
- C2b: `recipient.id in seen` - combinati con "or"

### Structural Lower Bound
Nella funzione non sono presenti eccezioni e return. Lo Structural Lower Bound è quindi definito da 4 test.

### Node Coverage

| Test | Input | Percorso | Final return |
|:--| :-----| :------| :------|
| N1 | [ ] | 1 -> 2 -> 3 | `None` |
| N2 | [User1] | 1 -> 2 -> 4 -> 5 -> 2 -> 3 | `None` |
| N3 | [None] | 1 -> 2 -> 4 -> 6 -> 2 -> 3 | `None` |

#### Note
- Ho deciso di mantenere separati i test N2 e N3 e non considerare un unico test `[User1, None]` per garantire atomicità e indipendenza dei rami (in questo caso l'ordine conta e quindi l'output potrebbe essere diverso per `[None, User1]`).
- Ho utilizzato dei numeri per definire il percorso dei signoli test. Per il corrispettivo nodo, guardare il Control Flow Graph.

### Edge Coverage
Archi rilevanti:
- 1 -> 2
- 2 -> 3 (C1: F) 
- 2 -> 4 (C1: T)
- 4 -> 5 (C2a && C2b: F)

- Con short-circuit:
    - 4 -> 6 (C2a: T || (C2a: F && C2b: T)) 
- Senza short-circuit:
    - 4 -> 6 ((C2a: T && C2b: F) || (C2a: F && C2b: T)) 

L'Edge Coverage è verificta dalla stessa suite di test della Node Coverage.

### Condition Coverage
Riporto per facilità l'unica condizione da valutare nella funzione:

| Condizione | Requisiti True | Requisiti False |
|:-----------|:---------------|:----------------|
| C2a | recipient is None | recipient is not None |
| C2b | recipient.id in seen | recipient.id not in seen |

#### Con short-circuit
| Test | Input | C1 | C2a | C2b |
|:--| :-----| :------| :-----| :---|
| T1 | [ ] | `False` | Non Valutata | Non Valutata |
| T2 | [None] | `True` -> `False` | `True` | Non Valutata |
| T3 | [User1] | `True` -> `False` | `False` | `False` |
| T4 | [User1, User1] | `True` -> `True` -> `False` | `False` -> `False` | `False` -> `True` | 

#### Senza short-circuit
| Test | Input | C1 | C2a | C2b |
|:--| :-----| :------| :-----| :---|
| T1 | [ ] | `False` | Non Valutata | Non Valutata |
| T2 | [None] | `True` -> `False` | `True` | `False` |
| T3 | [User1] | `True` -> `False` | `False` | `False` |
| T4 | [User1, User1] | `True` -> `True` -> `False` | `False` -> `False` | `False` -> `True` |

In entrambi i casi, il numero minimo di test è 4.

#### Note
La freccia presente in alcune righe indica il risultato riferito alla iterazione successiva.

### Loop Coverage

| Test | Input | Iterazioni | Note |
|:-----|:------|:-----------|:-----|
| L1 | [ ] | 0 | Uscita immaediata |
| L2 | [User1] "or" [None] | 1 | A seconda dell'input viene eseguito il body della funzione |
| L3 | [User1, None, User1, User2, ..., UserN] | > 1 |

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

