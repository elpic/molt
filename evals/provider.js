// Promptfoo provider that runs the molt skill prompt through the OpenCode CLI.
//
// The prompt is assembled from the skill under test, optional store rules, and
// the case input. No tools run: the model answers in text, so the assertion
// tests the prompt, not the agent's environment.
//
// Environment:
//   MOLT_PACK             pack root (default: this repo)
//   MOLT_EVAL_MODEL       provider/model passed to `opencode run -m`
//   MOLT_PROMPT_REF       git ref to read SKILL.md from, for baseline comparisons
//   MOLT_EVAL_WITH_STORE  "1" to append the live store rules for the skill
//   MOLT_EVAL_TIMEOUT_MS  per-case timeout (default 180000)

const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const PACK = process.env.MOLT_PACK || path.resolve(__dirname, '..');
const TIMEOUT = Number(process.env.MOLT_EVAL_TIMEOUT_MS || 180000);

function readSkill(skill) {
  const ref = process.env.MOLT_PROMPT_REF;
  if (ref) {
    return execFileSync(
      'git',
      ['-C', PACK, 'show', `${ref}:skills/${skill}/SKILL.md`],
      { encoding: 'utf8', timeout: 30000 },
    );
  }
  return fs.readFileSync(path.join(PACK, 'skills', skill, 'SKILL.md'), 'utf8');
}

function readRules(skill) {
  if (process.env.MOLT_EVAL_WITH_STORE !== '1') {
    return '';
  }
  try {
    return execFileSync(
      'bash',
      [path.join(PACK, 'scripts', 'store.sh'), 'read', `rules-${skill}.yml`],
      {
        encoding: 'utf8',
        timeout: 60000,
        env: process.env,
      },
    );
  } catch (error) {
    return `(store rules unavailable: ${error.message.trim()})`;
  }
}

function buildPrompt(skill, input, extraRules) {
  const rules = extraRules || readRules(skill);
  return [
    `You are executing the molt skill "${skill}". Its procedure and seed rules follow.`,
    'Follow them exactly. Do not use tools, edit files, or ask to continue; answer in text.',
    '',
    readSkill(skill).trim(),
    '',
    '## Store rules (learned)',
    rules.trim() || '(none yet)',
    '',
    '## Task',
    input.trim(),
    '',
    '## Response',
    'Produce the work product the skill calls for. Be concrete and brief.',
  ].join('\n');
}

function textFromJsonLines(stdout) {
  const parts = [];
  for (const line of stdout.split('\n')) {
    if (!line.trim()) continue;
    let event;
    try {
      event = JSON.parse(line);
    } catch {
      continue;
    }
    if (event.type === 'text' && event.part && event.part.type === 'text') {
      parts.push(event.part.text);
    }
  }
  return parts.join('\n').trim();
}

class OpenCodeProvider {
  id() {
    return 'molt-opencode';
  }

  async callApi(prompt, context) {
    const vars = (context && context.vars) || {};
    const skill = vars.skill;
    if (!skill) {
      return { error: 'the case needs vars.skill' };
    }
    if (!vars.input) {
      return { error: 'the case needs vars.input' };
    }

    const task = buildPrompt(skill, String(vars.input), vars.rules);
    const args = ['run', '--format', 'json', '--archived'];
    if (process.env.MOLT_EVAL_MODEL) {
      args.push('-m', process.env.MOLT_EVAL_MODEL);
    }
    args.push(task);

    try {
      const stdout = execFileSync('opencode', args, {
        cwd: os.tmpdir(),
        encoding: 'utf8',
        timeout: TIMEOUT,
        maxBuffer: 16 * 1024 * 1024,
        env: process.env,
      });
      const output = textFromJsonLines(stdout);
      if (!output) {
        return { error: 'OpenCode returned no text', metadata: { skill } };
      }
      return {
        output,
        metadata: {
          skill,
          model: process.env.MOLT_EVAL_MODEL || '(opencode default)',
          prompt_ref: process.env.MOLT_PROMPT_REF || 'working tree',
        },
      };
    } catch (error) {
      return {
        error: `opencode failed: ${error.message}`,
        metadata: { skill },
      };
    }
  }
}

module.exports = OpenCodeProvider;
