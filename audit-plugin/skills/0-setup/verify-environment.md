# Verify Audit Environment [VE]

Re-run all audit setup checks without changing any configuration.

## Procedure

1. **Check PM setup:** Read `{project-root}/apg-pm-plugin/config.yaml`. Report pass/fail.

2. **Check clients dir:** Read `${CLAUDE_PLUGIN_ROOT}/config.yaml` `paths.clients_dir`. Report set/missing.

3. **Check CRM:** Call `mcp__plugin_audit_apg-crm__list_contacts(limit=1)`. Report pass/fail.

4. **Check client folders:** For each client in `clients.json`, verify local directory structure exists.

5. **Display report:** Same format as Setup Wizard Step 6.
