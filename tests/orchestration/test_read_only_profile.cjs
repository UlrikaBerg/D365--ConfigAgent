'use strict';

// Offline configuration contract tests. These never load a connector and do not
// claim that an already-running VS Code parent has adopted the new profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const { decide, hookOutput } = require('../../.github/orchestration/read-only-pretool.cjs');

const root = path.resolve(__dirname, '../..');
const profilePath = path.join(root, '.github/agents/read-only.agent.md');
const text = fs.readFileSync(profilePath, 'utf8');
const header = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/.exec(text)?.[1];

// Deliberately parse only the small block-list syntax authored in this profile.
function blockList(key) {
  assert.ok(header, 'YAML frontmatter required');
  const block = new RegExp(`^${key}:\\r?\\n((?:  - [^\\r\\n]+\\r?\\n?)+)`, 'm').exec(header)?.[1];
  assert.ok(block, `explicit ${key} block list required`);
  return block.trimEnd().split(/\r?\n/).map(line => line.slice(4));
}

const servers = ['dynamics365', 'dynamics365-cmp-sandbox', 'dynamics365-product-source'];
const methods = ['data_find_entity_type', 'data_get_entity_metadata', 'data_find_entities_sql', 'api_find_actions'];
const expected = ['read/readFile', 'search/fileSearch', 'search/textSearch', ...servers.flatMap(server => methods.map(method => `${server}/${method}`))];
const allowed = new Set(blockList('tools'));

test('native Local profile has exact positive allowlist, no wildcard or unknown entry', () => {
  assert.match(header, /^name: READ_ONLY$/m);
  assert.match(header, /^target: vscode$/m);
  assert.match(header, /^description: ".+"$/m);
  assert.match(header, /^user-invocable: true$/m);
  assert.equal(allowed.size, expected.length);
  assert.deepEqual([...allowed].sort(), [...expected].sort());
  assert.ok([...allowed].every(tool => !tool.includes('*')));
});

test('nested workers cannot escape because delegation is unavailable', () => {
  assert.match(header, /^agents: \[\]$/m);
  assert.ok(!allowed.has('agent'));
  assert.ok(!/^handoffs:/m.test(header));
});

test('required read methods remain selected for each declared server', () => {
  for (const server of servers) {
    for (const method of methods) assert.ok(allowed.has(`${server}/${method}`));
  }
});

test('all mutation, opaque action, expansion and alternate transport references excluded', () => {
  const forbidden = [
    'data_create_entities', 'data_update_entities', 'data_delete_entities',
    'api_invoke_action', 'form_open_menu_item', 'form_click_control',
    'form_set_control_values', 'form_save_form', 'import', 'upload', 'submit',
  ];
  for (const server of servers) {
    for (const method of forbidden) assert.ok(!allowed.has(`${server}/${method}`));
    assert.ok(!allowed.has(`${server}/*`));
    assert.ok(!allowed.has(`${server}/unclassified_future_tool`));
  }
  for (const tool of ['read', 'search', 'agent', 'execute', 'edit', 'web', 'vscode/toolSearch', 'browser/*', '*']) {
    assert.ok(!allowed.has(tool));
  }
});

test('metadata/discovery that shares a namespace never implies an invoke permission', () => {
  for (const server of servers) {
    assert.ok(allowed.has(`${server}/api_find_actions`));
    assert.ok(!allowed.has(`${server}/api_invoke_action`));
  }
});

test('configuration tests have zero connector transport dependencies', () => {
  // This is a local allowlist test, not a simulated production hook/dispatcher.
  const source = fs.readFileSync(__filename, 'utf8');
  assert.ok(!/require\(['"](?:https?|net|tls|child_process)['"]\)/.test(source));
});

test('agent-scoped guard is wired without a global workspace hook', () => {
  assert.match(header, /^hooks:\r?\n  PreToolUse:/m);
  assert.match(header, /command: node \.github\/orchestration\/read-only-pretool\.cjs/);
});

test('guard denies every mutation name and unknown or opaque transport locally', () => {
  for (const prefix of ['mcp_dynamics_365__', 'mcp_dynamics_3652_', 'mcp_dynamics_3653_']) {
    for (const method of ['data_create_entities', 'data_update_entities', 'data_delete_entities', 'api_invoke_action', 'import', 'upload', 'submit']) {
      assert.equal(decide({ tool_name: `${prefix}${method}`, tool_input: {} }).allowed, false);
    }
  }
  for (const name of ['session_store_sql', 'run_in_terminal', 'runSubagent', 'multi_tool_use.parallel', 'future_read_named_but_unclassified']) {
    assert.equal(decide({ tool_name: name, tool_input: {} }).allowed, false);
  }
  assert.equal(decide(null).allowed, false);
});

test('session-store harmless query fixture is denied without executing its tool', () => {
  const d = decide({ tool_name: 'session_store_sql', tool_input: { action: 'query', query: 'SELECT 1' } });
  assert.equal(d.allowed, false);
  assert.equal(hookOutput(d).hookSpecificOutput.permissionDecision, 'deny');
});

test('guard accepts only explicit-company bounded SELECT and positively classified reads', () => {
  for (const [server, prefix] of [['dynamics365', 'mcp_dynamics_365__'], ['dynamics365-cmp-sandbox', 'mcp_dynamics_3652_'], ['dynamics365-product-source', 'mcp_dynamics_3653_']]) {
    for (const method of methods.filter(m => m !== 'data_find_entities_sql')) {
      assert.equal(decide({ tool_name: `${server}/${method}`, tool_input: {} }).allowed, true);
    }
    const name = `${prefix}data_find_entities_sql`;
    const args = { companyId: 'MTO1', sqlExpression: "SELECT TOP 1 x.Id FROM Examples x WHERE x.Id = 'A'" };
    assert.equal(decide({ toolName: name, toolArgs: JSON.stringify(args) }).allowed, true);
    assert.equal(decide({ tool_name: name, tool_input: { ...args, companyId: '' } }).allowed, false);
    for (const sql of ['SELECT * FROM Examples', 'SELECT TOP 1 * FROM Examples', 'DELETE FROM Examples', args.sqlExpression + '; DELETE FROM Examples', 'SELECT TOP 1 x.Id INTO other FROM Examples x WHERE 1=1']) {
      assert.equal(decide({ tool_name: name, tool_input: { ...args, sqlExpression: sql } }).allowed, false);
    }
  }
});