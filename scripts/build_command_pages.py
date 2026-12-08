#!/usr/bin/env python3
"""Build one docs page per molt command.

Reads docs/command-template.html, fills the placeholders from the PAGES table,
and writes docs/commands/<name>/index.html. Standard library only.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

DATE = "2026-12-06"
ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "docs" / "command-template.html"

PAGES = {
    "inspect": {
        "title": "molt inspect: read the rule store",
        "description": "Use /molt/inspect to list every skill, rule status, topic confidence, and unsynced fallback block. Add --open to open the gist in the browser.",
        "tag": "read-only",
        "command": "/molt/inspect [scope] [--open]",
        "claude": "/molt:inspect [scope] [--open]",
        "body": """
<p><code>/molt/inspect</code> is the read-only view of the store. It answers one question: what does molt know right now? It reads the gist and the fallback blocks, then prints a compact report. It never writes.</p>

<h2>What it shows</h2>
<ul>
<li><strong>Skills.</strong> Every <code>rules-&lt;skill&gt;.yml</code> in the gist with `active`, `probation`, and `retired` counts, the oldest evidence date, and any rule that has no evidence line.</li>
<li><strong>Topics.</strong> <code>topic-*.md</code> files with confidence, updated date, and review after, read through <code>topics.yml</code> when it exists. Overdue topics are flagged.</li>
<li><strong>Unseeded skills.</strong> Skills that have no file in the gist yet, so you know a first run will create one.</li>
<li><strong>Fallback queue.</strong> Any <code>molt:&lt;skill&gt;</code> block marked <code>unsynced: true</code>.</li>
</ul>

<h2>Usage</h2>
<pre><code>/molt/inspect
/molt/inspect debugging
/molt/inspect --open</code></pre>
<p>Scope it to one skill or one topic name. With no argument it reports everything.</p>

<h2>Open the store</h2>
<p><code>--open</code> asks the store client, <code>store.sh open</code>, to open the backend: a gist in the browser, a directory in the file manager, or whatever the custom backend supports. The report still prints, so you can inspect the summary and edit the raw files in one step.</p>

<h2>How it finds the store</h2>
<p>It reads the <code>STORE:</code> line from the molt block in harness memory and calls <code>store.sh</code>, which resolves a gist, a directory, or a custom program. If no store is configured it stops and tells you to run the installer with <code>--store</code> instead of guessing. If the backend is unreachable it reads the fallback blocks and says so.</p>

<h2>What it does not do</h2>
<p>Inspect never seeds, repairs, or updates a rule. Use <code>/molt/add</code> to write one rule, <code>/molt/review</code> to change a skill after an evaluation, and <code>/molt/sync</code> to flush the fallback queue.</p>

<h2>Output</h2>
<pre><code>skill        active  probation  retired  oldest confirmed
debugging         9          2        1  2026-11-18
code-review       7          1        0  2026-11-30

topics        confidence  updated     review after
hexagonal     0.8         2026-11-22  2027-02-22

flags: debugging D11 has no evidence; 1 unsynced block in ~/.claude/CLAUDE.md</code></pre>
<p>A fresh gist lists every skill as unseeded. That is expected: the first real run creates the skill file from its seed rules.</p>
""",
    },
    "add": {
        "title": "molt add: write one evidence-backed rule",
        "description": "Use /molt/add to append one rule to a skill file in the gist. It seeds a missing file, merges by rule id, writes, and reads back.",
        "tag": "writes the gist",
        "command": "/molt/add <skill> <rule>",
        "claude": "/molt:add <skill> <rule>",
        "body": """
<p><code>/molt/add</code> writes one rule to one skill file in the gist. It is the manual version of the persist step in the evolve loop: evidence first, one change, then a read-back.</p>

<h2>Usage</h2>
<pre><code>/molt/add debugging "Log the failing seed before bisecting a flaky test."
/molt/add code-review "Lead with blocking findings, then nits."
/molt/add topic hexagonal-architecture "Ports and adapters fit when the domain has more than one delivery edge."</code></pre>

<h2>What happens</h2>
<ol>
<li>Reads the <code>STORE:</code> line and the current <code>rules-&lt;skill&gt;.yml</code>.</li>
<li>If the file is missing, seeds it from <code>skills/&lt;skill&gt;/SKILL.md</code> as `probation`.</li>
<li>Merges by rule id. Existing evidence items are kept.</li>
<li>Adds the new rule as `probation` with a dated evidence item and a specific reason.</li>
<li>Writes with <code>store.sh write</code>, reads the file back with <code>store.sh read</code>, and confirms the rule is present.</li>
</ol>

<h2>Topic variant</h2>
<p>Prefix the target with <code>topic</code> to write knowledge instead of procedure. The page is saved as <code>topic-&lt;slug&gt;.md</code> with sources, access dates, confidence, <code>review_after</code>, and a fit check, and its row is added to <code>topics.yml</code>.</p>

<h2>Guardrails</h2>
<ul>
<li>One rule per call. A batch after one bad day is overfitting.</li>
<li>Evidence is a pointer, not a story: date, what happened, why the rule changed.</li>
<li>Never delete a rule. Retire it with a reason.</li>
<li>No secrets, client names, or confidential detail. A secret gist is unlisted, not private.</li>
<li>No read-back, no success. The write is not persisted until the read proves it.</li>
</ul>

<h2>When not to use it</h2>
<p>If the run was not evaluated, do not add anything. If a rule needs to be narrowed, confirmed, or retired, use <code>/molt/review</code>.</p>
""",
    },
    "review": {
        "title": "molt review: confirm, refine, or retire rules",
        "description": "Use /molt/review to score one skill's rules against EVAL.md, flag contradictions and stale rules, and apply changes only after approval.",
        "tag": "proposes changes",
        "command": "/molt/review <skill>",
        "claude": "/molt:review <skill>",
        "body": """
<p><code>/molt/review</code> scores one skill against its <code>EVAL.md</code> and proposes changes to its rules. It is read-only until you approve the diff.</p>

<h2>Usage</h2>
<pre><code>/molt/review debugging
/molt/review code-review</code></pre>

<h2>What it checks</h2>
<ul>
<li><strong>Confirm.</strong> The rule prevented a mistake, with a specific reason.</li>
<li><strong>Refine.</strong> The rule was followed but the result was still wrong, so the scope or wording is off.</li>
<li><strong>Retire.</strong> The rule never applies, contradicts another rule, or stopped being true.</li>
<li><strong>Leave.</strong> No evidence either way. Doing nothing is a valid outcome.</li>
</ul>
<p>It also flags rules with no evidence, <code>active</code> content over the soft budget, contradictions, and stale topic rows.</p>

<h2>Approval flow</h2>
<ol>
<li>Loads the skill file and the topics it touches.</li>
<li>Shows a compact proposed diff: rule id, current status, proposed status, reason.</li>
<li>Waits for your approval.</li>
<li>Fetches the file again, merges by rule id, writes, and reads back.</li>
</ol>

<h2>Rules of the review</h2>
<ul>
<li>Never delete a rule. Retire it with a reason and keep the history.</li>
<li>One change per run unless you explicitly ask for a cleanup.</li>
<li>Confirmation needs a specific reason, not "it went well".</li>
<li>Do not rewrite a topic from memory. A fact needs a source and an access date.</li>
</ul>

<h2>Why approval first</h2>
<p>A review is a judgment call about trade-offs. The point is to see the diff before the store changes, especially when two rules disagree. If the agent writes first, the history hides the decision.</p>
""",
    },
    "sync": {
        "title": "molt sync: flush the offline queue",
        "description": "molt reconciles unsynced fallback blocks automatically at session start. Use /molt/sync to force the merge when you do not want to wait.",
        "tag": "reconciles",
        "command": "/molt/sync",
        "claude": "/molt:sync",
        "body": """
<p>molt merges queued fallback changes at the start of the next session. <code>/molt/sync</code> forces that merge now.</p>

<h2>When a queue exists</h2>
<p>When the gist is unreachable, molt writes a compact <code>molt:&lt;skill&gt;</code> block into harness memory and marks it <code>unsynced: true</code>. That block is a queue, not a second source of truth.</p>
<ul>
<li>You worked offline or without <code>gh</code> auth.</li>
<li>A run changed a rule but could not reach GitHub.</li>
<li>A new machine still has an unsynced block.</li>
</ul>

<h2>What it does</h2>
<ol>
<li>Prunes files the store does not need: anything that is not <code>molt.md</code>, <code>rules-&lt;skill&gt;.yml</code>, <code>topic-*.md</code>, or <code>topics.yml</code> with topics behind it.</li>
<li>Finds every <code>molt:&lt;skill&gt;</code> block marked <code>unsynced: true</code>.</li>
<li>Reads the matching gist file.</li>
<li>Merges by rule id, keeping every evidence item.</li>
<li>Writes the merged file and reads it back.</li>
<li>Marks the block synced or removes it.</li>
</ol>

<h2>Usage</h2>
<pre><code>/molt/sync</code></pre>
<p>It reports what pruned, what merged, what failed, and anything still queued. If GitHub is still unreachable, the queue stays intact and nothing is pruned.</p>

<h2>Automatic path</h2>
<p>The molt block in harness memory tells the agent to reconcile at session start, before it uses any rules. The installer also reports how many unsynced files it found. The command exists for the cases where you want the merge immediately.</p>

<h2>Guardrails</h2>
<ul>
<li>Never drop an evidence item.</li>
<li>Never overwrite a newer gist rule with an older fallback.</li>
<li>If the read-back fails, the block stays unsynced.</li>
<li>Do not create a local rules file as a workaround. That is the failure this command exists to prevent.</li>
</ul>
""",
    },
    "doctor": {
        "title": "molt doctor: check the install",
        "description": "Use /molt/doctor to verify the pack, skill links, command links, store pointer, and gist reachability, with the exact fix for each failure.",
        "tag": "read-only",
        "command": "/molt/doctor",
        "claude": "/molt:doctor",
        "body": """
<p><code>/molt/doctor</code> checks that the pack, the harness links, the store pointer, and the gist all line up. It is read-only and names the exact fix for each failure.</p>

<h2>What it checks</h2>
<ul>
<li><strong>Status.</strong> <code>scripts/status.py</code> reports the version, update state, store, skill count, and rules not changed in 30 days.</li>
<li><strong>Pack.</strong> The install directory exists, is a clone of <code>elpic/molt</code>, and how far it is behind <code>origin/main</code>.</li>
<li><strong>Skills.</strong> Every <code>skills/*/SKILL.md</code>, <code>EVAL.md</code>, and <code>LEARNING.md</code> exists, including local skills.</li>
<li><strong>Links.</strong> Claude Code and OpenCode skills directories contain symlinks into the pack.</li>
<li><strong>Commands.</strong> The <code>molt/</code> command files are linked into both harnesses.</li>
<li><strong>Store.</strong> The <code>STORE:</code> lines in both memory files match and name a known backend.</li>
<li><strong>Backend.</strong> <code>store.sh backend</code> resolves and <code>store.sh list</code> returns the skill and topic files.</li>
<li><strong>File set.</strong> It holds <code>molt.md</code>, <code>rules-&lt;skill&gt;.yml</code>, <code>topic-*.md</code>, and <code>topics.yml</code> when topics exist. Nothing else: no <code>README.md</code>, no <code>topics.yml</code> without topics, no stray exports.</li>
<li><strong>Fallback.</strong> Any <code>unsynced: true</code> blocks are reported.</li>
</ul>

<h2>Usage</h2>
<pre><code>/molt/doctor</code></pre>

<h2>Output</h2>
<pre><code>pack       OK  d96207f
skills     OK  6 skills, all with SKILL.md, EVAL.md, LEARNING.md
links      OK  claude: 6, opencode: 6
commands   OK  claude: 6, opencode: 6
store      OK  gist 2c8a...
gist       OK  6 skill files, 0 topics
result     install looks correct</code></pre>

<h2>Common fixes</h2>
<ul>
<li><strong>Pack behind.</strong> Run <code>git -C ~/.molt pull --ff-only</code> or rerun the installer.</li>
<li><strong>Missing links.</strong> Rerun <code>install.sh</code>. It is idempotent and reuses the store.</li>
<li><strong>Gist unreachable.</strong> Run <code>gh auth status</code>, then <code>gh auth login</code>.</li>
<li><strong>No store.</strong> Rerun with <code>--store &lt;gist-id&gt;</code>. Never invent a store.</li>
<li><strong>Extra files in the gist.</strong> Run <code>bash ~/.molt/scripts/prune-store.sh</code>. A gist keeps a revision per write, so a prune is reversible.</li>
</ul>
""",
    },
    "new": {
        "title": "molt new: scaffold a local skill",
        "description": "Use /molt/new to create a skill in ~/.molt-local/skills from the template, link it into Claude Code and OpenCode, and keep it out of the pack.",
        "tag": "local only",
        "command": "/molt/new <name>",
        "claude": "/molt:new <name>",
        "body": """
<p><code>/molt/new</code> scaffolds a new skill on this machine. Rules are learned and live in the gist; skills are procedures and ship in the pack. A local skill is the middle step before it is contributed upstream.</p>

<h2>Usage</h2>
<pre><code>/molt/new release-notes</code></pre>
<p>Names must use lowercase letters, digits, and hyphens. The command refuses anything else.</p>

<h2>What it does</h2>
<ol>
<li>Copies <code>skills/_template</code> to <code>~/.molt-local/skills/&lt;name&gt;</code>.</li>
<li>Rewrites <code>SKILL.md</code>, <code>EVAL.md</code>, and <code>LEARNING.md</code> for the new skill: trigger, procedure, seed rules marked unverified, and success criteria.</li>
<li>Links it into every installed harness, or tells you to rerun the installer.</li>
<li>Leaves the pack untouched.</li>
</ol>

<h2>Where it lives</h2>
<p>Local skills live in <code>~/.molt-local/skills/</code>. The installer links both the pack and the local directory, so they survive <code>git pull</code>. They are not in the upstream repository and do not appear on another machine.</p>

<h2>First use</h2>
<p>The first real run seeds <code>rules-&lt;name&gt;.yml</code> in the gist from the new skill's seed rules, as `probation`. From then on it learns like any other skill.</p>

<h2>Contributing it</h2>
<p>When the procedure is stable, copy the folder to <code>skills/&lt;name&gt;</code> in the pack and open a pull request. Do not move learned rules into the pack; they stay in the gist.</p>
""",
    },
    "history": {
        "title": "molt history: explain what changed in the store and why",
        "description": "Use /molt/history to read the gist's git revisions, see which rule ids moved, and read the evidence item that justified each change.",
        "tag": "read-only",
        "command": "/molt/history [skill] [--limit N] [--diff]",
        "claude": "/molt:history [skill] [--limit N] [--diff]",
        "body": """
<p><code>/molt/history</code> answers a different question from <code>/molt/inspect</code>. Inspect shows what the store says now; history shows how it got there and why.</p>

<h2>Why a gist has history</h2>
<p>A gist is a git repository. Every write to a rule file or a topic file is a revision, with a timestamp and an author. History reads those revisions instead of the current state.</p>

<h2>What it shows</h2>
<ul>
<li><strong>The revision</strong> and when it was written.</li>
<li><strong>The file</strong> that changed: one <code>rules-&lt;skill&gt;.yml</code> per write.</li>
<li><strong>The rule ids</strong> that moved: added <code>+</code>, refined or confirmed <code>~</code>, retired <code>-</code>, with confidence before and after.</li>
<li><strong>The evidence item</strong> that justified it. This is the "why".</li>
</ul>

<h2>Usage</h2>
<pre><code>/molt/history
/molt/history debugging
/molt/history debugging --limit 5
/molt/history --diff</code></pre>
<p>Scope it to one skill, cap the number of revisions, or add <code>--diff</code> for the raw patch.</p>

<h2>Output</h2>
<pre><code>store 2c8aae63… · 12 revision(s)
cache ~/.cache/molt/2c8aae63…

a3a3b1f  2026-12-06 14:05  debugging: seed from SKILL.md
    rules-debugging.yml
    +  - id: D1
    +    status: probation
    +    confidence: 0.5
    +    rule: Reproduce the failure before changing anything.
    +    evidence:
    +      - date: 2026-12-06
    +        note: 'seed: unverified baseline'</code></pre>

<h2>Empty messages</h2>
<p><code>store.sh write</code> creates a revision with an empty commit message when the backend is a gist. When that happens the command says so and falls back to the diff and the evidence items rather than inventing an intent. Writes made from a clone can use a real message; see <a href="https://github.com/elpic/molt/blob/main/protocol/artifact.md"><code>protocol/artifact.md</code></a>.</p>

<h2>Where the history lives</h2>
<p>For a gist the client clones it once into <code>~/.cache/molt/gist-&lt;id&gt;</code> and pulls it on later runs. A directory backend uses its own git repository. A custom backend reports its own history, or exits <code>2</code> when it has none. Nothing is written to the store.</p>
""",
    },
    "clear": {
        "title": "molt clear: remove seeded or learned rules from the store",
        "description": "Use /molt/clear to delete a skill file, a topic, the seed-only files, or the whole rule set. It lists what goes first, and the gist keeps every revision.",
        "tag": "destructive",
        "command": "/molt/clear <skill|topic|seeds|all>",
        "claude": "/molt:clear <skill|topic|seeds|all>",
        "body": """
<p><code>/molt/clear</code> removes rules from the store. It is the undo for a seeding experiment, a bad import, or a skill you no longer use.</p>

<h2>Scopes</h2>
<ul>
<li><code>skill &lt;name&gt;</code> — remove <code>rules-&lt;name&gt;.yml</code> only.</li>
<li><code>topic &lt;slug&gt;</code> — remove <code>topic-&lt;slug&gt;.md</code> and its entry in <code>topics.yml</code>, when the index exists.</li>
<li><code>seeds</code> — remove files that still contain nothing but seed evidence. This is the one to reach for after an install that seeded everything and you do not want the hypotheses.</li>
<li><code>all</code> — remove every skill and topic file, then <code>topics.yml</code>. Keep <code>molt.md</code>. It returns with the first new topic. The gist survives.</li>
</ul>

<h2>Usage</h2>
<pre><code>/molt/clear seeds
/molt/clear skill debugging
/molt/clear topic hexagonal-architecture
/molt/clear all</code></pre>

<h2>What it guarantees</h2>
<ol>
<li>It reads the <code>STORE:</code> line and confirms the gist id back to you.</li>
<li>It lists the files that will be removed and the ones that will stay.</li>
<li>It requires an explicit confirmation in the same turn before deleting.</li>
<li>It reads the file list back afterwards to prove the removals persisted.</li>
</ol>

<h2>Nothing is lost</h2>
<p>The gist keeps a revision per write, so a cleared rule is still in history. Clone the gist and <code>git revert</code> the revision, or <code>git show &lt;rev&gt;:rules-&lt;skill&gt;.yml</code> to recover a file. Use <code>/molt/history</code> to find the revision first.</p>

<h2>Reseeding</h2>
<p>After a clear, <code>bash ~/.molt/scripts/seed-store.sh</code> writes the missing files again from each <code>SKILL.md</code>, as `probation` with seed evidence. The installer does this on a fresh install unless you pass <code>--no-seed</code>.</p>
""",
    },
    "eval": {
        "title": "molt eval: prove the store is actually evolving",
        "description": "Use /molt/eval to compare the store with its history: evidence added, rules added or retired, confidence moved, stale rules, and topics past review. --strict fails when a skill stalls.",
        "tag": "read-only",
        "command": "/molt/eval [--since N] [--strict] [--json]",
        "claude": "/molt:eval [--since N] [--strict] [--json]",
        "body": """
<p><code>/molt/eval</code> answers one question: are these prompts actually learning, or just sitting there? It reads the store and, when the backend has history, compares the current rules with the newest revision at or before the window start.</p>

<h2>What it measures</h2>
<ul>
<li><strong>Movement.</strong> Rules added, rules retired, rules refined, status changes, evidence items added, and the confidence delta inside the window.</li>
<li><strong>State per skill.</strong> <code>evolving</code>, <code>stagnant</code>, <code>decaying</code>, <code>new</code> (all history is inside the window), <code>unknown</code> (the backend has no history), or <code>unseeded</code>.</li>
<li><strong>Rule health.</strong> Missing evidence, an active rule below 0.30 confidence, a seed with no dated observation, a retirement without a reason, stale evidence, and an active block over the soft budget.</li>
<li><strong>Topic health.</strong> Overdue reviews, index entries with no file, and topic files missing from the index.</li>
</ul>

<h2>Usage</h2>
<pre><code>/molt/eval
/molt/eval --since 90
/molt/eval --strict
/molt/eval --json</code></pre>
<p><code>--strict</code> exits non-zero when a skill is stagnant or decaying, or when health fails. Use it in a periodic check, not on every session.</p>

<h2>Output</h2>
<pre><code>store gist 2c8aae63 · window 30d · 12 revision(s)

skill          rules  active  prob   ret  +add  ret  evid    conf  last         state
debugging         12       9     2     1     1    0     4   +0.15  2026-12-05   evolving
planning           4       2     2     0     0    0     0   +0.00  2026-11-02   stagnant

topics              confidence  updated     review after  state
hexagonal           high        2026-11-22  2027-02-22    ok

verdict: mixed
stuck: planning
next: review one stuck skill and write one evidence-backed change.</code></pre>

<h2>Backends</h2>
<p>It calls <code>store.sh</code>, so the same check works for a gist, a directory, or a custom backend. A backend without history reports <code>unknown</code> instead of pretending the rules are still. Gist history comes from a cached clone; a git-backed directory uses its own log.</p>

<h2>What it does not do</h2>
<p>It never writes. A proposal for a stuck skill belongs in <code>/molt/review</code> or <code>/molt/add</code>, where the evidence and the read-back are explicit.</p>
""",
    },
    "evals": {
        "title": "molt evals: test prompt behavior with input and expected output",
        "description": "Use /molt/evals to run the YAML behavior cases through promptfoo and OpenCode. Every case names an input and the output it expects, and each run is appended to a pass-rate history.",
        "tag": "behavior",
        "command": "/molt/evals [skill] [--filter-pattern <regex>]",
        "claude": "/molt:evals [skill] [--filter-pattern <regex>]",
        "body": """
<p><code>/molt/evals</code> is the behavioral layer. <code>/molt/eval</code> asks whether the store is moving; <code>/molt/evals</code> asks whether the prompt produces the right behavior for a given input.</p>

<h2>The case format</h2>
<p>Cases are plain YAML under <code>evals/suites/&lt;skill&gt;.yaml</code>, run by <a href="https://www.promptfoo.dev/">promptfoo</a>:</p>
<pre><code>- description: 'reproduces before proposing a fix'
  vars:
    skill: debugging
    input: |
      The checkout test fails once in twenty runs...
  assert:
    - type: icontains
      value: reproduc
    - type: icontains
      value: regression</code></pre>
<p><code>vars.input</code> is what the user provides. <code>assert</code> is what the output must satisfy. A case is one entry; adding a case needs no script change.</p>

<h2>What runs</h2>
<p>The provider assembles the skill's <code>SKILL.md</code>, optional store rules, and the case input, then runs it through the OpenCode CLI with tools disabled. The model answers in text, so the assertion tests the prompt rather than a shell environment.</p>

<h2>Evolution</h2>
<p>Every run appends a compact summary to <code>evals/history.jsonl</code>. The report prints pass rate per skill over time, so a prompt change that improves or regresses behavior is visible instead of anecdotal.</p>
<pre><code>at                   label       ref           debugging  planning  overall
2026-12-07T12:49:47Z v0.7.0      v0.7.0        2/2        2/2       12/12</code></pre>
<p>Set <code>MOLT_PROMPT_REF=v0.7.0</code> to run the released prompt, <code>MOLT_EVAL_WITH_STORE=1</code> to include live store rules, and <code>MOLT_EVAL_MODEL</code> to pin a model.</p>

<h2>Rules need cases</h2>
<p>A behavioral rule without a case is an untested instruction. When a run adds or refines a rule, add a case that fails without it, or say why it cannot be tested. <code>/molt/add</code> and <code>/molt/review</code> enforce the check, and the nightly run tells you whether the rule helped.</p>

<h2>Nightly CI</h2>
<p>The <code>Behavior Evals</code> workflow runs at 06:00 UTC and on demand. It runs the latest tag as the baseline and the working tree as the current prompt, then fails only when a skill regresses or a transport error appears. It calls the OpenCode Zen API with the OIDC exchange, so the runner needs no signed-in CLI. Comparison and raw results go to the job summary and a 30-day artifact.</p>

<h2>Requirements</h2>
<p>Node with <code>npx</code>, and an OpenCode model (local CLI, or <code>OPENCODE_API_KEY</code> plus <code>MOLT_EVAL_MODEL</code> for the HTTP transport). <code>python3 scripts/test_eval_suites.py</code> validates the YAML without a model and runs in CI. Every skill needs at least two cases; start from <code>_template.yaml</code>.</p>
""",
    },
}



# One entry per command drives every listing: the docs pages, the commands
# index, the README and install.md tables, llms.txt, the sitemap, and the
# homepage grid. Add a PAGES entry, a summary, and an icon; run this script.
MARK_START = "<!-- molt:commands:start -->"
MARK_END = "<!-- molt:commands:end -->"

SUMMARIES = {'inspect': 'List skills, rule counts, topics, confidence, and flags. Add <code>--open</code> to '
            'open the store in the browser.',
 'add': 'Write one rule with dated evidence, then read it back and prove it persisted.',
 'review': 'Score one skill and propose confirm, refine, or retire changes before writing.',
 'sync': 'Merge unsynced fallback blocks at session start or on demand.',
 'doctor': 'Check the pack, links, store pointer, and backend reachability.',
 'new': 'Scaffold a local skill without touching the shared pack.',
 'history': "Read the store's revisions and the evidence item behind each rule change.",
 'clear': 'Remove a skill, a topic, the seed-only files, or everything. A versioned '
          'backend keeps every revision.',
 'eval': 'Score whether the store is evolving: evidence, additions, retirements, confidence, '
         'stale rules, and topics past review. <code>--strict</code> fails when a skill stalls.',
 'evals': 'Run the YAML behavior cases: input plus expected output, through promptfoo and '
          'OpenCode, with a pass-rate history that shows whether prompts improved.'}

ICONS = {'inspect': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" class="lucide lucide-search h-5 w-5 text-primary" '
            'aria-hidden="true"><path d="m21 21-4.34-4.34"></path><circle cx="11" cy="11" '
            'r="8"></circle></svg>',
 'add': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round" class="lucide lucide-file-check-corner h-5 w-5 text-primary" '
        'aria-hidden="true"><path d="M10.5 22H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 '
        '1.706.706l3.588 3.588A2.4 2.4 0 0 1 20 8v6"></path><path d="M14 2v5a1 1 0 0 0 1 '
        '1h5"></path><path d="m14 20 2 2 4-4"></path></svg>',
 'review': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
           'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" class="lucide lucide-gauge h-5 w-5 text-primary" '
           'aria-hidden="true"><path d="m12 14 4-4"></path><path d="M3.34 19a10 10 0 1 1 17.32 '
           '0"></path></svg>',
 'sync': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
         'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
         'stroke-linejoin="round" class="lucide lucide-refresh-cw h-5 w-5 text-primary" '
         'aria-hidden="true"><path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 '
         '8"></path><path d="M21 3v5h-5"></path><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 '
         '1-6.74-2.74L3 16"></path><path d="M8 16H3v5"></path></svg>',
 'doctor': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
           'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" class="lucide lucide-shield-check h-5 w-5 text-primary" '
           'aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 '
           '18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 '
           '19 5a1 1 0 0 1 1 1z"></path><path d="m9 12 2 2 4-4"></path></svg>',
 'new': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round" class="lucide lucide-pen-line h-5 w-5 text-primary" '
        'aria-hidden="true"><path d="M13 21h8"></path><path d="M21.174 6.812a1 1 0 0 '
        '0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 '
        '2 0 0 0 .83-.497z"></path></svg>',
 'history': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" class="lucide lucide-history h-5 w-5 text-primary" '
            'aria-hidden="true"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 '
            '8"></path><path d="M3 3v5h5"></path><path d="M12 7v5l4 2"></path></svg>',
 'clear': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
          'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round" class="lucide lucide-trash-2 h-5 w-5 text-primary" '
          'aria-hidden="true"><path d="M3 6h18"></path><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 '
          '1-2-2V6"></path><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" '
          'x2="10" y1="11" y2="17"></line><line x1="14" x2="14" y1="11" y2="17"></line></svg>',
 'eval': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
         'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
         'stroke-linejoin="round" class="lucide lucide-trending-up h-5 w-5 text-primary" '
         'aria-hidden="true"><path d="M16 7h6v6"></path><path d="m22 7-8.5 8.5-5-5L2 17"></path></svg>',
 'evals': '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
          'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
          'stroke-linejoin="round" class="lucide lucide-flask-conical h-5 w-5 text-primary" '
          'aria-hidden="true"><path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 '
          '0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"></path><path d="M6.453 15h11.094"></path>'
          '<path d="M8.5 2h7"></path></svg>'}

ARROW = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide '
 'lucide-arrow-up-right h-4 w-4 text-muted-foreground transition-colors group-hover:text-primary" aria-hidden="true"><path d="M7 7h10v10"></path><path d="M7 17 17 7"></path></svg>')

WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six",
         7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten", 11: "Eleven",
         12: "Twelve"}


def plain(text: str) -> str:
    """Strip inline HTML for Markdown and plain-text outputs."""
    text = re.sub(r"<code>(.*?)</code>", r"`\1`", text)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def cell(text: str) -> str:
    """Escape a value for a Markdown table cell."""
    return text.replace("|", "\\|")


def count_word(n: int) -> str:
    return WORDS.get(n, str(n))


def check_complete() -> None:
    missing = [n for n in PAGES if n not in SUMMARIES or n not in ICONS]
    if missing:
        raise SystemExit(f"missing SUMMARIES/ICONS for: {', '.join(missing)}")


def render_items() -> str:
    lines = []
    for name, summary in ((n, SUMMARIES[n]) for n in PAGES):
        lines.append(
            f'    <li><a href="/molt/docs/commands/{name}/">{name}</a>'
            f"<p>{summary}</p></li>"
        )
    return "\n".join(lines)


def render_readme_table() -> str:
    rows = ["| Claude Code | OpenCode | Purpose |", "|---|---|---|"]
    for name, page in PAGES.items():
        rows.append(
            f"| `{cell(page['claude'])}` | `{cell(page['command'])}` | "
            f"{cell(plain(SUMMARIES[name]))} |"
        )
    return "\n".join(rows)


def render_install_table() -> str:
    rows = ["| Command | Claude Code | OpenCode | Purpose |", "|---|---|---|---|"]
    for name, page in PAGES.items():
        rows.append(
            f"| {name} | `{cell(page['claude'])}` | `{cell(page['command'])}` | "
            f"{cell(plain(SUMMARIES[name]))} |"
        )
    return "\n".join(rows)


def render_llms_list() -> str:
    lines = []
    for name in PAGES:
        text = plain(SUMMARIES[name])
        text = text[0].lower() + text[1:]
        lines.append(
            f"- [{name}](https://elpic.github.io/molt/docs/commands/{name}/): {text}"
        )
    return "\n".join(lines)


def render_sitemap() -> str:
    blocks = []
    for name in PAGES:
        blocks.append(
            "  <url>\n"
            f"    <loc>https://elpic.github.io/molt/docs/commands/{name}/</loc>\n"
            f"    <lastmod>{DATE}</lastmod>\n"
            "    <changefreq>monthly</changefreq>\n"
            "    <priority>0.7</priority>\n"
            "  </url>"
        )
    return "\n".join(blocks)


def render_home_cards() -> str:
    cards = []
    for name in PAGES:
        cards.append(
            f'<a href="/molt/docs/commands/{name}/" class="group rounded-xl border '
            'border-border bg-card p-6 transition-colors hover:border-primary/40">'
            '<div class="flex items-center justify-between">'
            f"{ICONS[name]}{ARROW}</div>"
            f'<h3 class="mt-5 font-mono text-base font-semibold">/molt/{name}</h3>'
            f'<p class="mt-2 text-sm leading-relaxed text-muted-foreground">'
            f"{SUMMARIES[name]}</p></a>"
        )
    return ('<div class="mt-12 grid gap-4 md:grid-cols-2 lg:grid-cols-3">'
            + "".join(cards) + "</div>")


def write_between(rel: str, body: str) -> None:
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    start = text.index(MARK_START) + len(MARK_START)
    end = text.index(MARK_END)
    path.write_text(text[:start] + "\n" + body + "\n" + text[end:], encoding="utf-8")
    print(f"updated {rel}")


def build_docs_index() -> None:
    template = (ROOT / "docs" / "commands-index-template.html").read_text(encoding="utf-8")
    n = len(PAGES)
    values = {
        "DESCRIPTION": (
            f"{count_word(n)} molt commands for reading, writing, reviewing, and "
            "syncing the shared rule store. Prompt files, not a runtime."
        ),
        "LEDE": (
            f"{count_word(n)} prompt files for the shared rule store. They use the "
            "GitHub CLI you already have and do not run a server."
        ),
        "ITEMS": render_items(),
    }
    out = template
    for key, value in values.items():
        out = out.replace("{{" + key + "}}", value)
    target = ROOT / "docs" / "commands" / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding="utf-8")
    print(f"wrote {target.relative_to(ROOT)}")


def main() -> None:
    check_complete()
    template = TEMPLATE.read_text(encoding="utf-8")
    for name, page in PAGES.items():
        slug = f"docs/commands/{name}"
        values = {
            "TITLE": html.escape(page["title"]),
            "DESCRIPTION": html.escape(page["description"]),
            "SLUG": slug,
            "DATE": DATE,
            "TAG": html.escape(page["tag"]),
            "H1": html.escape(name),
            "COMMAND": html.escape(page["command"]),
            "CLAUDE_COMMAND": html.escape(page["claude"]),
            "BODY": page["body"].strip(),
        }
        out = template
        for key, value in values.items():
            out = out.replace("{{" + key + "}}", value)
        target = ROOT / "docs" / "commands" / name / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(out, encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")

    build_docs_index()
    write_between("README.md", render_readme_table())
    write_between("install.md", render_install_table())
    write_between("llms.txt", render_llms_list())
    write_between("sitemap.xml", render_sitemap())
    write_between("index.html", render_home_cards())


if __name__ == "__main__":
    main()
