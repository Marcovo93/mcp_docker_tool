# MCP Docker Tool

Un server Model Context Protocol (MCP) leggero per gestire container Docker ed eseguire comandi bash in isolamento, pensato per modelli AI open-weight.
Questo server MCP permette a modelli locali di effettuare in sicurezza 

## Caratteristiche

- **5 tool mirati:** operazioni chiare, con regole d'uso esplicite e `ToolAnnotations` MCP.
- **Sicuro di default:** nessun tool per eliminare immagini o container; i volumi montati nella sandbox temporanea sono solo in **sola lettura** (`/sandbox:ro`).
- **Pulizia automatica:** i container temporanei vengono terminati e rimossi automaticamente (`auto_remove=True`) anche in caso di errore.
- **Output compatto:** risposte in JSON minificato per risparmiare token sui modelli locali.

## Tool disponibili

| Tool | Tipo | Descrizione |
| --- | --- | --- |
| `list_images` | Sola lettura | Elenca le immagini Docker locali con tag e short ID. |
| `containers_status` | Sola lettura | Mostra i container attivi (o tutti se `all_container=True`). |
| `manage_containers` | Stato | Avvia, ferma o riavvia un container tramite ID o nome. |
| `build_image` | Build | Crea una nuova immagine Docker a partire dalla cartella di un `Dockerfile`. |
| `detach_exec_run` | Sandbox | Esegue un comando bash in un container temporaneo, con eventuale volume in sola lettura su `/sandbox`. |

## Requisiti

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Docker Engine / Docker Desktop attivo in locale

## Installazione

Clona il repository e sincronizza le dipendenze con `uv`:

```bash
git clone [https://github.com/Marcovo93/mcp_docker_tool.git](https://github.com/Marcovo93/mcp_docker_tool.git)
cd mcp_docker_tool
v sync
```

## Qualità delle definizioni (TDQS)

Valutazione eseguita con libreria `tdqs` (modello `openai/gpt-oss-20b`, specifica `1.2`):

- **Valutazione complessiva:** **A (4.2 / 5)**
- **Tool Definition Quality:** **A (4.0)**
- **Coherence:** **A (4.5)** — *Disambiguation 5/5 · Naming Consistency 5/5 · Tool Count 5/5*

| Tool | TDQS | Tier |
| --- | --- | --- |
| `list_images` | 4.2 | A |
| `containers_status` | 4.0 | A |
| `manage_containers` | 3.8 | A |
| `build_image` | 4.2 | A |
| `detach_exec_run` | 4.8 | A |



## Scopo e casi d'uso

Questo server MCP nasce per permettere a modelli locali di eseguire in sicurezza script all'interno di sandbox isolate, verificandone il funzionamento e restituendo in output solo codice effettivamente testato.

Due scenari tipici di utilizzo sono i **benchmark**:

- **Confronto tra modelli:** partire da un modello di riferimento (es. `openai/gpt-oss-20b`) e ripetere la stessa richiesta con modelli dotati di meno parametri per confrontarne le risposte e capire, in base al tool e al task, qual è il modello più adatto.
- **Ottimizzazione delle prestazioni:** chiedere a un modello di generare due script che raggiungono lo stesso risultato (con librerie o linguaggi differenti), testarli in container isolati e restituire come output finale solo quello con il minor tempo di esecuzione.

### Esempio di benchmark (LM Studio + `openai/gpt-oss-20b`)

**Prompt:**
> Crea e testa in un container Python 2 script con librerie differenti che come obiettivo devono creare questa struttura di cartelle:
> ```text
> 2026/                    # cartella principale (1 per anno)
>  └── gennaio/            # cartella figlia 1 (1 per mese)
>       └── 1/             # cartella figlia 2 (1 per giorno)
> ```

<details>
<summary><strong>Script 1 – <code>os.makedirs</code></strong></summary>

```python
#!/usr/bin/env python

import os
import datetime
import time

start = time.time()

root = '2026'
if not os.path.exists(root):
    os.makedirs(root)

for month in range(1, 13):
    month_name = datetime.date(1900, month, 1).strftime('%B').lower()
    month_path = os.path.join(root, month_name)
    if not os.path.exists(month_path):
        os.makedirs(month_path)

    for day in range(1, 32):
        try:
            datetime.date(2026, month, day)
        except ValueError:
            continue  # il giorno non esiste per quel mese
        day_path = os.path.join(month_path, str(day))
        if not os.path.exists(day_path):
            os.makedirs(day_path)

end = time.time()
print('Elapsed:', end - start)
```
</details>
<details>
<summary><strong>Script 2 – <code>pathlib</code></strong></summary>

```python
#!/usr/bin/env python

# installa pathlib2 (solo la prima volta)
import subprocess, sys
subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "pathlib2"])

from pathlib2 import Path
import datetime
import time

start = time.time()

root = Path('2026')
try:
    root.mkdir(parents=True)
except OSError:  # se la cartella esiste già
    pass

for month in range(1, 13):
    month_name = datetime.date(1900, month, 1).strftime('%B').lower()
    month_path = root / month_name
    try:
        month_path.mkdir(parents=True)
    except OSError:
        pass

    for day in range(1, 32):
        try:
            datetime.date(2026, month, day)
        except ValueError:
            continue
        day_path = month_path / str(day)
        try:
            day_path.mkdir(parents=True)
        except OSError:
            pass

end = time.time()
print('Elapsed:', end - start)
```
</details>

### Come sono stati testati

**Immagine container:** `python:2.7-slim` (container temporaneo).

**Comando eseguito**

```bash
python << 'EOF'
<script-content>
EOF
ls -R 2026  # verifica della struttura creata
```

### Risultati
|script     |libreria   |tempo di esecuzione    |
|   :-:     |   :-:     |   :-:                 |
|**Script 1**|`os.makedirs`|`0.0856 s`  |
|**Script 2**|`pathlib2`    |`0.0834 s` |