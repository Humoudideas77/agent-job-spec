# agent-job-spec

اكتب وصف الوظيفة قبل ما الوكيل يوصل للإنتاج.

Write the job description before the agent gets production access.

Boundaries first. Measurement second. Autonomy last.

A small command-line tool that forces an agent job spec into existence, then fails CI if the required lists are empty. No dependencies. No network. Python 3 standard library.

## Why this exists

Most production agent failures are boundary failures, not model failures. Week-one agents often look successful while they spend, wander, and wait for a human who was never named.

This is the document you write *before* the first production run: what it may decide, what needs a human, when it must stop, and what you will measure from day one.

Treat every new agent like a junior hire.

## Run it (two commands)

```bash
python3 agent_job.py init
# edit AGENT_JOB.md and AGENT_JOB.json — same lists, both files
python3 agent_job.py check
```

`check` exits `0` when the five required lists are non-empty and the markdown matches the JSON. Empty template fails. Wire it as a CI step before the agent gets production access.

Filled example (no files to invent):

```bash
python3 agent_job.py check examples
```

## Required fields

| Field | Meaning |
| --- | --- |
| `may_decide` | Decisions the agent may make without a human |
| `needs_human` | Decisions that always need a human |
| `exception_register` | One line per exception: `exception -> owner: Name; deadline: when; fallback: manual path`. No named owner, no production — سجل الاستثناءات: سمِّ صاحب القرار ومهلته والمسار البديل قبل البدء |
| `stop_conditions` | Kill criteria: spend, error rate, out-of-scope action |
| `measure_from_day_one` | Metrics from the first production run, including cost-per-outcome, exception rate, and median exception-owner decision time |

`freeze_permissions` is optional and recommended for week one: permissions that stay frozen until the measurements exist.

## Use it as a library

```python
from agent_job import load_json, missing_fields
from pathlib import Path

spec = load_json(Path("AGENT_JOB.json"))
assert not missing_fields(spec)
```

## Who it is for

GCC founders and operators putting agents into production. If you cannot name the kill criteria, the agent is not ready.

## License

MIT — see [LICENSE](LICENSE).

---

More free tools + guides: [humoudalmunawer.vercel.app](https://humoudalmunawer.vercel.app/en/#tools)
