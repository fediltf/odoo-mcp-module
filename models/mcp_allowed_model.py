# -*- coding: utf-8 -*-
from odoo import fields, models


class McpAllowedModel(models.Model):
    _name = 'mcp.allowed.model'
    _description = 'MCP Allowed Odoo Model'

    config_id = fields.Many2one('mcp.config', string='Configuration', ondelete='cascade')
    active = fields.Boolean(default=True)

    model_id = fields.Many2one(
        'ir.model',
        string='Model',
        required=True,
        ondelete='cascade',
    )
    model_name = fields.Char(
        related='model_id.model',
        string='Technical Name',
        store=True,
    )
    model_description = fields.Char(
        related='model_id.name',
        string='Description',
    )

    # Fine-grained permissions per model
    can_read = fields.Boolean(string='Read', default=True)
    can_create = fields.Boolean(string='Create', default=False)
    can_write = fields.Boolean(string='Write', default=False)
    can_unlink = fields.Boolean(string='Delete', default=False)

    allowed_fields = fields.Char(
        string='Allowed Fields',
        help='Comma-separated field names to expose to the LLM. Leave empty for all fields.',
    )

    _sql_constraints = [
        ('unique_model_config', 'unique(config_id, model_id)', 'Model already added to this configuration.'),
    ]
