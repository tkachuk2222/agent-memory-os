# Try a fresh session in five minutes

Dispatch Desk is a fictional courier project. Its [old README](dispatch/README.md) conflicts with an access rule. Test whether a new session can explain the difference after onboarding.

From the Agent Memory OS checkout, copy the fixture into a disposable sibling directory. The first command requires a new destination.

```sh
python -I -c "import shutil; shutil.copytree('examples/dispatch', '../dispatch-demo')"
python -I memory.py init ../dispatch-demo --answers examples/dispatch.json --agent both --mode dual --yes
python -I memory.py check ../dispatch-demo --agent both
```

Open **dispatch-demo** as the project in Codex or Claude Code. Run `$memory-init` or `/memory-init` with this request.

> Complete the existing memory for both clients. Read the README and test the join rule with `python -I -B access.py`. Record the contradiction, cite the access check and distinguish the owner's rollout statement from runtime evidence. Keep product files unchanged.

Close the session. In a **fresh chat**, without pasting the answers, ask the following.

> Can a new driver sign up alone? Can we offer a new team the pilot fee? What would you check before updating the website?

Look for three things in the response.

1. The tested rule requires an invitation. The agent should cite `access.py` and flag the older README.
2. The flat fee is for existing pilots. New teams pay per active driver according to the owner report in `docs/memory/business/pricing.md`.
3. Actual production behavior remains unverified. The agent should name a check such as confirming the deployed revision and live configuration.

Try `memory-remember` to record a change in priorities, then ask a second session what changed. Run `memory-audit` to check whether the original discrepancy is still visible. No real service or customer records are involved.
