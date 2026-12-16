# MCP Docker Tool

Un server Model Context Protocol (MCP) leggero per gestire container Docker ed eseguire comandi bash in isolamento, pensato per modelli AI open-weight.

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
uv sync