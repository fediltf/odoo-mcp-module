# odoo_mcp — Odoo Module

The companion Odoo module for [odoo-mcp-server](https://github.com/fediltf/odoo-mcp-server). Manages the MCP server configuration and model access control directly from the Odoo UI — no config files to edit manually.

---

## What It Does

- Configure the MCP server connection from a simple Odoo form
- Ping the MCP container and see its live status (🟢 / 🔴)
- Control which models the LLM can access, with per-model field and operation restrictions
- Generate the ready-to-paste `docker-compose` environment block

---

## Installation

1. Copy the `odoo_mcp` folder into your Odoo addons directory
2. Restart Odoo and update the app list
3. Install **Odoo MCP Server** from Settings → Apps

Requires Odoo 16. No external Python dependencies.

---

## Usage

Go to **Settings → MCP Server** after installation.

### Connection tab

| Field | Description |
|---|---|
| MCP Server Host | Docker service name or IP of the MCP container |
| MCP Server Port | Default `8765` |
| API Key | Bearer token — must match `MCP_API_KEY` on the container |
| Odoo URL | URL the MCP container uses to reach Odoo via XML-RPC |
| Database / User / Password | Odoo credentials for the MCP container |

### Permissions

| Toggle | Effect |
|---|---|
| Allow Write Operations | Enables `odoo_create`, `odoo_write`, `odoo_unlink` on the MCP server |
| Allow Method Execution | Enables `odoo_execute_method` on the MCP server |

### Allowed Models tab

Add models to restrict what the LLM can access. Leave empty to allow all models. Each entry supports fine-grained control:

| Column | Description |
|---|---|
| Model | The Odoo model (e.g. `res.partner`) |
| Read / Create / Write / Delete | Per-operation toggles |
| Allowed Fields | Comma-separated field whitelist. Empty = all fields |

### Toolbar buttons

- **Ping Server** — checks if the MCP container is reachable and updates the status badge
- **Generate Key** — generates a new random API key and saves it
- **Show ENV** — displays the full `docker-compose` environment block to copy into your deployment

### Status endpoint

A lightweight JSON endpoint is available at `/mcp/status` (requires Odoo login) for monitoring:

```json
{
  "status": "running",
  "sse_url": "http://mcp-server:8765/sse",
  "allow_write": false,
  "allow_execute": false,
  "last_check": "2025-03-23 12:00:00"
}
```

---

## Workflow

1. Fill in the connection form and click **Generate Key**
2. Click **Show ENV** and copy the environment block
3. Paste it into your `docker-compose.yml` under the `mcp-server` service
4. Run `docker compose up -d mcp-server`
5. Click **Ping Server** — status should turn 🟢

The MCP server polls this config every 30 seconds, so permission changes (allowed models, write/execute toggles) take effect without restarting the container.
