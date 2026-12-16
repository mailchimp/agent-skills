# Tests

Tooling tests check the scripts in `scripts/`. Behavior evals check that the skills change what an agent does.

| | Checks | Where | Runs | Cost |
| --- | --- | --- | --- | --- |
| Tooling tests | The validator and manifest generator catch what they should | `tests/test_tooling.py` | Every pull request | Free |
| Behavior evals | An agent with the skill does the task correctly | `plugins/<plugin>/evals/` | On demand | Model calls |

## Tooling Tests

```bash
python3 -m unittest discover -s tests -v
```

Each test copies the repository to a scratch directory, breaks one thing (a skill name that doesn't match its folder, a relative link, a version that wasn't synced), and asserts that `scripts/validate.py` reports it. The tests use only the Python standard library.

When you add a check to `scripts/validate.py`, add a test that trips it.

## Behavior Evals

A skill is a set of instructions for a model, so the only real test is to give a model a task and look at what it does. The evals use Claude Code's [plugin evals](https://code.claude.com/docs/en/plugin-evals), which run each case twice, once with the plugin and once without, and report the difference. A skill that doesn't change the outcome isn't earning its place.

```bash
tests/run-evals.sh mailchimp-marketing-api
```

This needs Claude Code 2.1.269 or later. Every run is a real model call on your own credential.

### Where Cases Live

`claude plugin eval` only reads cases from a directory inside the plugin, so they live beside the skills rather than in this folder:

```
plugins/<plugin>/evals/
  <skill-name>-<what-it-checks>/
    prompt.md            the task, as a developer would ask it
    graders/
      <name>.md          one pass/fail check per file
```

Name each case after the skill it exercises. `scripts/validate.py` warns about any skill with no case.

To scaffold a blank case:

```bash
cd plugins/<plugin> && claude plugin eval init --bare <skill-name>-<what-it-checks>
```

### Writing a Case

Write the prompt the way a developer would ask, without naming the skill. "Add a newsletter signup form to this Express app" tests whether the skill activates and whether it helps. "Use the set-consent-correctly skill" tests neither.

Grade the outcome, not the wording. The grader types are `regex`, `tool_used`, `tool_order`, `file_exists`, `llm`, and `baseline`. Prefer the deterministic ones. For example, a case for a consent skill could check with `regex` that the generated request sets `status` to `pending` and not `subscribed`, and with `tool_used` that the `Skill` tool fired.

Evals run in a temporary directory with `Bash`, `Write`, `Edit`, and web access removed. Listing one of those tools under `allowed_tools` in a case isn't enough; grant it for the run with `--allow-tools`. The `review-api-design-report-file` case writes a file, so run it with `tests/run-evals.sh mailchimp-api-design --case 'review-api-design*' --allow-tools Write Edit`. The eval sandbox gives the agent no shell, so that case exercises the Markdown report file, and the HTML report isn't covered by an eval. Don't write a case that needs a Mailchimp account or API key: nothing here should call the live API.

### Not in Continuous Integration

Evals run on your machine only. They make model calls, which cost money and take minutes, so no workflow runs them. Run them before you open a pull request that adds or changes a skill, and say in the pull request what the result was.

Results are written to `plugins/<plugin>/evals/results/`, which Git ignores.
