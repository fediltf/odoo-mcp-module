# -*- coding: utf-8 -*-
import json
from odoo import http
from odoo.http import request


class McpStatusController(http.Controller):

    @http.route('/mcp/status', type='http', auth='user', methods=['GET'])
    def mcp_status(self):
        config = request.env['mcp.config'].sudo().search([], limit=1)
        if not config:
            data = {'status': 'not_configured'}
        else:
            data = {
                'status': config.state,
                'sse_url': config.sse_url,
                'host': config.host,
                'port': config.port,
                'allow_write': config.allow_write,
                'allow_execute': config.allow_execute,
                'last_check': config.last_check and str(config.last_check),
            }
        return request.make_response(
            json.dumps(data),
            headers=[('Content-Type', 'application/json')],
        )
