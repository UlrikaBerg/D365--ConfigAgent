'use strict';

// Small, agent-scoped pre-invocation guard. No network, subprocess, token store,
// execution of requested tools, or persistent logs. Never echoes tool arguments.
const local = new Set([
  'read_file', 'file_search', 'grep_search',
  'read/readFile', 'search/fileSearch', 'search/textSearch',
]);
const methods = ['data_find_entity_type', 'data_get_entity_metadata', 'data_find_entities_sql', 'api_find_actions'];
const servers = [
  ['dynamics365', 'mcp_dynamics_365__'],
  ['dynamics365-cmp-sandbox', 'mcp_dynamics_3652_'],
  ['dynamics365-product-source', 'mcp_dynamics_3653_'],
];
const remote = new Map();
for (const [server, prefix] of servers) {
  for (const method of methods) {
    remote.set(`${server}/${method}`, method);
    remote.set(`${prefix}${method}`, method);
  }
}

function decide(event) {
  const deny = reason => ({ allowed: false, reason: `READ_ONLY_DENY: ${reason}` });
  if (!event || typeof event !== 'object' || Array.isArray(event)) return deny('invalid event');
  let name = event.tool_name ?? event.toolName;
  if (typeof name !== 'string') return deny('missing tool name');
  name = name.replace(/^functions\./, '');
  // Unknown names, session-store actions and broad transports all fail closed.
  if (local.has(name)) return { allowed: true, reason: 'READ_ONLY_ALLOW: local read' };
  const method = remote.get(name);
  if (!method) return deny('tool is not in the positive read allowlist');
  let args = event.tool_input ?? event.toolArgs;
  if (typeof args === 'string') {
    try { args = JSON.parse(args); } catch { return deny('invalid arguments'); }
  }
  if (!args || typeof args !== 'object' || Array.isArray(args)) return deny('missing arguments');
  if (method === 'data_find_entities_sql') {
    if (typeof args.companyId !== 'string' || !args.companyId.trim()) return deny('explicit companyId required');
    const sql = args.sqlExpression;
    if (typeof sql !== 'string' || !/^\s*SELECT\b/i.test(sql) ||
        /;|--|\/\*|\*\/|\b(?:INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|TRUNCATE|EXEC|EXECUTE|INTO|CREATE|GRANT|REVOKE)\b/i.test(sql)) {
      return deny('only one bounded SELECT without command chaining or comments');
    }
    if (!/\bTOP\s+[1-9]\d*\b/i.test(sql) || !/\bWHERE\b/i.test(sql)) return deny('bounded TOP and WHERE required');
  }
  return { allowed: true, reason: 'READ_ONLY_ALLOW: classified discovery/metadata/SELECT' };
}

function hookOutput(decision) {
  const permissionDecision = decision.allowed ? 'allow' : 'deny';
  const permissionDecisionReason = decision.reason;
  // Local consumes hookSpecificOutput; Copilot uses the top-level equivalents.
  return {
    permissionDecision,
    permissionDecisionReason,
    hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision, permissionDecisionReason },
  };
}

if (require.main === module) {
  let decision;
  try {
    const input = require('node:fs').readFileSync(0, 'utf8');
    decision = input.length <= 1024 * 1024 ? decide(JSON.parse(input)) : decide(null);
  } catch { decision = decide(null); }
  process.stdout.write(JSON.stringify(hookOutput(decision)));
}

module.exports = { decide, hookOutput };