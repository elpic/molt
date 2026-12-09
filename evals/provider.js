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
//   MOLT_EVAL_TRANSPORT   "cli" (default locally) or "http" (OpenCode Zen API)
//   MOLT_EVAL_API_URL     chat completions URL for the http transport
//   OPENCODE_API_KEY      bearer token for the http transport
//   MOLT_EVAL_RETRIES     retries for an empty or failed HTTP response (default 2)
//   MOLT_EVAL_RETRY_DELAY_MS  base delay between retries (default 2000)
//   MOLT_EVAL_TIMEOUT_MS  per-case timeout (default 180000)

const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const PACK = process.env.MOLT_PACK || path.resolve(__dirname, '..');
const LOCAL = process.env.MOLT_LOCAL_DIR || path.join(os.homedir(), '.molt-local');
const TIMEOUT = Number(process.env.MOLT_EVAL_TIMEOUT_MS || 180000);
const API_URL =
  process.env.MOLT_EVAL_API_URL || 'https://opencode.ai/zen/v1/chat/completions';

function transport() {
  if (process.env.MOLT_EVAL_TRANSPORT) {
    return process.env.MOLT_EVAL_TRANSPORT;
  }
  if (process.env.OPENCODE_API_KEY && process.env.MOLT_EVAL_MODEL) {
    return 'http';
  }
  return 'cli';
}

function readSkill(skill) {
  const ref = process.env.MOLT_PROMPT_REF;
  if (ref) {
    try {
      return execFileSync(
        'git',
        ['-C', PACK, 'show', `${ref}:skills/${skill}/SKILL.md`],
        { encoding: 'utf8', timeout: 30000 },
      );
    } catch {
      // A local skill has no file at the tag; fall through to the working tree.
    }
  }
  for (const file of [
    path.join(PACK, 'skills', skill, 'SKILL.md'),
    path.join(LOCAL, 'skills', skill, 'SKILL.md'),
  ]) {
    if (fs.existsSync(file)) return fs.readFileSync(file, 'utf8');
  }
  throw new Error(`no SKILL.md for skill: ${skill}`);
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

function buildPrompt(skill, input, extraRules, promptFile) {
  if (promptFile) {
    const text = fs.readFileSync(path.resolve(__dirname, promptFile), 'utf8').trim();
    return [
      'Follow the instructions below exactly. Do not use tools, edit files, or ask to continue; answer in text.',
      '',
      text,
      '',
      '## Task',
      input.trim(),
      '',
      '## Response',
      'Produce the work product the instructions call for. Keep the total response under 1,600 words.',
    ].join('\n');
  }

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
    'Produce the work product the skill calls for. Be concrete, and keep the total response under 1,600 words.',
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

function runCli(task) {
  const args = ['run', '--format', 'json', '--archived'];
  if (process.env.MOLT_EVAL_MODEL) {
    args.push('-m', process.env.MOLT_EVAL_MODEL);
  }
  args.push(task);
  // detached + a group kill: opencode can spawn a server child that keeps the
  // stdout pipe open, so a timeout must kill the whole group or the call hangs.
  const result = spawnSync('opencode', args, {
    cwd: os.tmpdir(),
    encoding: 'utf8',
    timeout: TIMEOUT,
    killSignal: 'SIGKILL',
    detached: true,
    maxBuffer: 16 * 1024 * 1024,
    env: process.env,
  });
  if (result.error) {
    if (result.pid) {
      try {
        process.kill(-result.pid, 'SIGKILL');
      } catch {
        // already gone
      }
    }
    throw result.error;
  }
  if (result.status !== 0) {
    throw new Error((result.stderr || `opencode exited ${result.status}`).slice(0, 300));
  }
  return textFromJsonLines(result.stdout);
}

async function httpOnce(task, key, model) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT);
  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        authorization: `Bearer ${key}`,
      },
      body: JSON.stringify({
        model,
        messages: [{ role: 'user', content: task }],
        max_tokens: 6000,
      }),
      signal: controller.signal,
    });
    const body = await response.text();
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${body.slice(0, 200)}`);
    }
    const data = JSON.parse(body);
    const choice = data.choices && data.choices[0];
    const content = choice && choice.message && choice.message.content;
    if (!content) {
      const finish = (choice && choice.finish_reason) || 'unknown';
      throw new Error(`the response had no content (finish_reason: ${finish})`);
    }
    return String(content).trim();
  } finally {
    clearTimeout(timer);
  }
}

async function runHttp(task) {
  const key = process.env.OPENCODE_API_KEY;
  const model = process.env.MOLT_EVAL_MODEL;
  if (!key) {
    throw new Error('OPENCODE_API_KEY is required for the http transport');
  }
  if (!model) {
    throw new Error('MOLT_EVAL_MODEL is required for the http transport');
  }

  const retries = Number(process.env.MOLT_EVAL_RETRIES || 2);
  const baseDelay = Number(process.env.MOLT_EVAL_RETRY_DELAY_MS || 2000);
  let lastError;
  for (let attempt = 0; attempt <= retries; attempt += 1) {
    try {
      return await httpOnce(task, key, model);
    } catch (error) {
      lastError = error;
      if (attempt < retries) {
        const wait = baseDelay * (attempt + 1);
        await new Promise((resolve) => setTimeout(resolve, wait));
      }
    }
  }
  throw new Error(`${lastError.message} after ${retries + 1} attempts`);
}

class OpenCodeProvider {
  constructor(options = {}) {
    this.config = options.config || {};
  }

  id() {
    return 'molt-opencode';
  }

  async callApi(_prompt, context) {
    const vars = (context && context.vars) || {};
    const skill = vars.skill;
    if (!skill) {
      return { error: 'the case needs vars.skill' };
    }
    if (!vars.input) {
      return { error: 'the case needs vars.input' };
    }

    const task = buildPrompt(skill, String(vars.input), vars.rules, this.config.prompt_file);
    const mode = transport();
    try {
      const output = mode === 'http' ? await runHttp(task) : runCli(task);
      if (!output) {
        return { error: 'the model returned no text', metadata: { skill, transport: mode } };
      }
      return {
        output,
        metadata: {
          skill,
          transport: mode,
          model: process.env.MOLT_EVAL_MODEL || '(opencode default)',
          prompt_ref: process.env.MOLT_PROMPT_REF || 'working tree',
        },
      };
    } catch (error) {
      return {
        error: `${mode} transport failed: ${error.message}`,
        metadata: { skill, transport: mode },
      };
    }
  }
}

module.exports = OpenCodeProvider;
