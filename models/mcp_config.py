# -*- coding: utf-8 -*-
import logging
import secrets
import urllib.request
import urllib.error

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)


class McpConfig(models.Model):
    _name = 'mcp.config'
    _description = 'MCP Server Configuration'
    _rec_name = 'name'

    name = fields.Char(string='Name', default='Main MCP Server', required=True)
    active = fields.Boolean(default=True)

    # ── Connection ─────────────────────────────────────────────────────────────
    host = fields.Char(
        string='MCP Server Host',
        default='mcp-server',
        required=True,
        help='Docker service name or IP of the MCP container (e.g. mcp-server).',
    )
    port = fields.Integer(string='MCP Server Port', default=8765, required=True)
    api_key = fields.Char(
        string='API Key',
        help='Bearer token configured on the MCP container via MCP_API_KEY env var.',
    )

    # ── Odoo connection info (passed as env vars to the MCP container) ─────────
    odoo_url = fields.Char(
        string='Odoo URL (for MCP container)',
        default='http://odoo:8069',
        required=True,
        help='URL the MCP container uses to reach Odoo via XML-RPC. '
             'Use the Docker service name, e.g. http://odoo:8069.',
    )
    odoo_db = fields.Char(
        string='Database',
        default=lambda self: self.env.cr.dbname,
        required=True,
    )
    odoo_user = fields.Char(
        string='Technical User Login',
        default='admin',
        required=True,
    )
    odoo_password = fields.Char(
        string='Technical User Password',
    )

    # ── Permissions (must match env vars on the MCP container) ────────────────
    allow_write = fields.Boolean(
        string='Allow Write Operations',
        default=False,
        help='Matches MCP_ALLOW_WRITE=1 on the MCP container.',
    )
    allow_execute = fields.Boolean(
        string='Allow Method Execution',
        default=False,
        help='Matches MCP_ALLOW_EXECUTE=1 on the MCP container.',
    )

    # ── Allowed models ────────────────────────────────────────────────────────
    allowed_model_ids = fields.One2many(
        'mcp.allowed.model', 'config_id', string='Allowed Models'
    )

    # ── Status ────────────────────────────────────────────────────────────────
    state = fields.Selection(
        [('unknown', 'Unknown'), ('running', 'Running'), ('unreachable', 'Unreachable')],
        default='unknown',
        string='Status',
        readonly=True,
    )
    last_check = fields.Datetime(string='Last Checked', readonly=True)

    # ── Computed fields ───────────────────────────────────────────────────────
    sse_url = fields.Char(
        string='SSE Endpoint',
        compute='_compute_sse_url',
        store=False,
        help='Connect your LangChain MCP client to this URL.',
    )

    @api.depends('host', 'port')
    def _compute_sse_url(self):
        for rec in self:
            rec.sse_url = f'http://{rec.host}:{rec.port}/sse'

    # ── Actions ───────────────────────────────────────────────────────────────
    def action_check_status(self):
        """Ping the MCP container SSE endpoint to verify it is reachable."""
        self.ensure_one()
        url = f'http://{self.host}:{self.port}/sse'
        reachable = False

        try:
            headers = {}
            if self.api_key:
                headers['Authorization'] = f'Bearer {self.api_key}'
            req = urllib.request.Request(url, headers=headers, method='GET')
            with urllib.request.urlopen(req, timeout=5) as resp:
                reachable = resp.status in (200, 204)
        except urllib.error.HTTPError as e:
            # 401/403 means server is up but auth is enforced — still reachable
            reachable = e.code in (401, 403, 200, 204)
        except Exception as e:
            _logger.warning('MCP server ping failed for %s: %s', url, e)
            reachable = False

        self.write({
            'state': 'running' if reachable else 'unreachable',
            'last_check': fields.Datetime.now(),
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('MCP Status'),
                'message': (
                    _('✅ MCP server is reachable at %s') % url
                    if reachable
                    else _('❌ Could not reach MCP server at %s — check Docker logs: docker compose logs mcp-server') % url
                ),
                'type': 'success' if reachable else 'danger',
                'sticky': not reachable,
            },
        }

    def action_generate_api_key(self):
        """Generate a new random API key."""
        self.ensure_one()
        self.api_key = secrets.token_urlsafe(32)
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('API Key Generated'),
                'message': _(
                    'New key saved. Use "Show docker-compose ENV" to get the full '
                    'environment block, then restart the mcp-server container.'
                ),
                'type': 'success',
                'sticky': True,
            },
        }

    def action_show_env_vars(self):
        """
        Return the docker-compose environment block so the user can
        copy-paste it into their docker-compose.yml.
        """
        self.ensure_one()
        allowed = ','.join(
            self.allowed_model_ids.filtered('active').mapped('model_name')
        )
        env_block = (
            f"environment:\n"
            f"  - MCP_HOST=0.0.0.0\n"
            f"  - MCP_PORT={self.port}\n"
            f"  - MCP_API_KEY={self.api_key or ''}\n"
            f"  - MCP_ODOO_URL={self.odoo_url}\n"
            f"  - MCP_ODOO_DB={self.odoo_db}\n"
            f"  - MCP_ODOO_USER={self.odoo_user}\n"
            f"  - MCP_ODOO_PASSWORD={self.odoo_password}\n"
            f"  - MCP_ALLOW_WRITE={'1' if self.allow_write else '0'}\n"
            f"  - MCP_ALLOW_EXECUTE={'1' if self.allow_execute else '0'}\n"
            f"  - MCP_ALLOWED_MODELS={allowed}\n"
        )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('docker-compose environment block — copy into mcp-server service'),
                'message': env_block,
                'type': 'info',
                'sticky': True,
            },
        }
