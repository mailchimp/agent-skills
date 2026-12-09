# Tests

There are two kinds of test, because there are two kinds of thing to get
wrong.

| | Checks | Where | Runs | Cost |
| --- | --- | --- | --- | --- |
| Tooling tests | The validator and manifest generator catch what they should | `tests/test_tooling.py` | Every pull request | Free |
| Behaviour evals | An agent with the skill does the task correctly | `plugins/<plugin>/evals/` | On demand | Model calls |

## Tooling tests

```bash
python3 -m unittest discover -s tests -v
```

Each test copies the repository to a scratch directory, breaks one thing (a
skill name that doesn't match its folder, a relative link, a version that
wasn't synced), and asserts that `scripts/validate.py` reports it. Python
standard library only.

When you add a check to `scripts/validate.py`, add a test that trips it.

## Behaviour evals

A skill is a set of instructions for a model, so the only real test is to
give a model a task and look at what it does. The evals use Claude Code's
[plugin evals](https://code.claude.com/docs/en/plugin-evals), which run each
case twice, once with the plugin and once without, and report the
difference. A skill that doesn't change the outcome isn't earning its place.

```bash
tests/run-evals.sh mailchimp-marketing
```

This needs Claude Code 2.1.269 or later. Every run is a real model call on
your own credential.

### Where cases live

`claude plugin eval` only reads cases from a directory inside the plugin, so
they live beside the skills rather than in this folder:

```
plugins/<plugin>/evals/
  <skill-name>-<what-it-checks>/
    prompt.md            the task, as a developer would ask it
    graders/
      <name>.md          one pass/fail check per file
```

Name each case after the skill it exercises. `scripts/validate.py` warns
about any skill with no case.

To scaffold a blank case:

```bash
cd plugins/<plugin> && claude plugin eval init --bare <skill-name>-<what-it-checks>
```

### Writing a case

Write the prompt the way a developer would ask, without naming the skill.
"Add a newsletter signup form to this Express app" tests whether the skill
activates and whether it helps. "Use the set-consent-correctly skill" tests
neither.

Grade the outcome, not the wording. The grader types are `regex`,
`tool_used`, `tool_order`, `file_exists`, `llm`, and `baseline`. Prefer the
deterministic ones. For example, a case for a consent skill could check with
`regex` that the generated request sets `status` to `pending` and not
`subscribed`, and with `tool_used` that the `Skill` tool fired.

Evals run in a temporary directory with `Bash`, `Write`, `Edit`, and web
access removed unless a case grants them. Don't write a case that needs a
Mailchimp account or API key: nothing here should call the live API.

### In continuous integration

[`.github/workflows/evals.yml`](../.github/workflows/evals.yml) is a draft.
It runs only when started by hand, and needs an `ANTHROPIC_API_KEY`
repository secret that has not been created. Evals don't run on pull
requests: they cost money, they take minutes, and a pull request from a fork
can't read the secret anyway.

Results are written to `plugins/<plugin>/evals/results/`, which is ignored
by git.
