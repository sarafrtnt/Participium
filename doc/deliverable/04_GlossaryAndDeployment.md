# 1) Glossary / Class Diagram

![imm](../../data/img/GlossarioParticipium.svg)

## Motivazioni di alcune scelte:
La classe astratta Utente contiene gli attributi minimi necessari per definire e autenticare i diversi utenti Cittadino, Operatore e Amministratore. Ciascuno di questi ha una propria classe che estende Utente dove sono presenti gli attributi esclusivi del ruolo.<br>
La classe AggiornamentoStato modella l'evoluzione temporale di una segnalazione, permettendo di consultarne l'intero ciclo di vita.<br>
La classe intermedia Follow gestisce la relazione molti-a-molti tra cittadini e segnalazioni, consentendo di registrare metadati specifici (es. data).<br>
La gestione delle immagini è limitata a un massimo di tre per segnalazione (1..3) come specificato nei requisiti.<br>
Le preferenze dell'utente sono gestite dall'attributo notificheEmail nel Cittadino, mentre la classe Notifica distingue tra messaggi in-app e messaggi inviati tramite mail tramite il flag perEmail.<br>
La Categoria è modellata come classe (non come enumerazione) per permettere l'aggiunta di nuove tipologie senza modificare il codice.<br>
Il sistema di statistiche utilizza l'ereditarietà dalla classe StatistichePubbliche per definire StatistichePrivate, dove gli amministratori possono scegliere di aggregare le informazioni secondo diversi filtri e le loro combinazioni.


# 2) Deployment Diagram

Attach your deployment diagram as an image under `../data/img/` and link it here:

- `![](../data/img/deployment-diagram.png)`

Also, make sure to include the JSON source file downloaded from the UML Modeler used to draw the diagram in the `../data/` folder (for example `deployment-diagram.json`).
