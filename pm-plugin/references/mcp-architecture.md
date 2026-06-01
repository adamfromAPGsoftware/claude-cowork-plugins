# MCP Architecture Reference

> Reference for Agent 4 (Automation Researcher). Use this to identify which MCP servers are available and how to compose them in automation solutions.

---

## What is an MCP Server?

An MCP (Model Context Protocol) server is a bridge between Claude and an external service. It exposes tools that Claude can call during a session — reading data, writing data, sending messages, triggering actions.

MCP servers are configured at the OS or harness level and run as local processes or via HTTP. Claude Code and Claude Desktop both support MCP servers.

---

## Commonly Available MCP Servers

### Your CRM (if configured)
- **Configured at:** OS/harness level (global MCP configuration)
- **Configure:** Set `integrations.crm.mcp_server_name` in `config.yaml` and ensure the server is configured in your global MCP settings
- **Typical tools:** create_task, update_task, list_tasks, create_invoice, create_contact, search_contacts
- **Use for:** CRM task tracking, invoice management, client records

### Google Sheets MCP
- **Source:** Available via Claude.ai integration or local MCP server
- **Tools:** read_sheet, write_sheet, append_rows, get_sheet_metadata
- **Use for:** Reading/writing scheduling spreadsheets, roster management, configuration data
- **Client setup required:** OAuth credentials

### Google Calendar MCP
- **Source:** Available via Claude.ai integration
- **Tools:** list_events, create_event, get_event, update_event
- **Use for:** Cross-referencing appointments, checking availability, creating calendar entries
- **Client setup required:** OAuth credentials

### Twilio MCP (or direct API)
- **Use for:** Bulk SMS distribution, automated notifications, staff rostering alerts
- **Client setup required:** Twilio account, provisioned number

### Gmail MCP
- **Source:** Available via Claude.ai integration
- **Tools:** send_email, read_message, list_messages, create_draft
- **Use for:** Email notifications, draft approvals, reading client-provided context
- **Client setup required:** OAuth credentials

### n8n (workflow trigger)
- **Use for:** Triggering autonomous workflows, scheduling recurring tasks
- **Client setup required:** n8n instance (cloud or self-hosted)

---

## MCP Composition Patterns

### Pattern 1: Read + Generate (Cowork skill with live data)
```
Google Sheets MCP (read template) → Claude generates schedule → output to chat
```
Good for: Daily scheduling, report generation, any task that reads live data and produces a text output.

### Pattern 2: Read + Generate + Write
```
Google Sheets MCP (read) → Claude generates → Google Sheets MCP (write result)
```
Good for: Updating a spreadsheet directly after Claude generates content.

### Pattern 3: Generate + Send
```
Claude generates messages → Twilio MCP (send SMS to 50 staff)
```
Good for: Bulk notifications, shift reminders, approval confirmations.

### Pattern 4: Trigger + Execute (n8n)
```
Schedule trigger → n8n workflow → Claude via API → output action
```
Good for: Fully automated background tasks that don't need human review.

---

## MCP Server Setup Complexity

| Server | Client Setup Required | Typical Setup Time |
|--------|-----------------------|--------------------|
| Your CRM | Configure globally | 30 min |
| Google Sheets | OAuth setup | 30 min |
| Google Calendar | OAuth setup | 30 min |
| Gmail | OAuth setup | 30 min |
| Twilio | Account + number | 1–2 hours |
| n8n cloud | Account + workflow | 1–3 hours per workflow |

---

## Demo vs Production

**For demos:** MCP calls are mocked — embed the data that the MCP would return directly in the SKILL.md. The demo runs without any client infrastructure.

**For production:** MCP servers must be installed and authenticated on the client's machine/account. This is part of the implementation scope, not the demo.

---

## Declaring MCP Servers

MCP servers are configured globally at the OS or harness level, not per-plugin. This avoids duplicate declarations across plugins.
