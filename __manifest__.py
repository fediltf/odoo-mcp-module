# -*- coding: utf-8 -*-
{
    'name': 'Odoo MCP Server',
    'version': '16.0.2.0.0',
    'category': 'Technical',
    'summary': 'Configure and monitor a Dockerized MCP server for LLM integration',
    'description': """
        Manages the configuration of an external MCP (Model Context Protocol) server
        running as a separate Docker container.

        The MCP server exposes Odoo data and actions as tools consumable by LLMs
        via LangChain or any MCP-compatible client (Claude, GPT-4, Llama, etc.).

        Features:
        - Configure MCP server connection settings from the Odoo UI
        - Per-model access control (whitelist)
        - Ping / health-check the MCP container
        - Generate docker-compose environment variable block
        - Compatible with any MCP SSE client
    """,
    'author': 'FediSd',
    'depends': ['base', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'security/mcp_security.xml',
        'views/mcp_config_views.xml',
        'views/mcp_allowed_model_views.xml',
        'views/mcp_menu.xml',
        'data/mcp_default_data.xml',
    ],
    # No external Python dependencies — MCP runs in its own container
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
