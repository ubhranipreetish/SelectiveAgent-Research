"""Disposable families. Scripted proposals are human-readable engineering inputs."""
from random import Random
from selectiveagent.core.contracts import Evidence, Proposal
from selectiveagent.evaluation.replay import World, Case
from selectiveagent.environments.scheduling.adapter import Adapter as Calendar
from selectiveagent.environments.task_management.adapter import Adapter as Records


def families(seed):
    for domain, adapter in [('calendar', Calendar()), ('records', Records())]:
        for kind in ['missing', 'ambiguous']:
            # Independent reproducible family substreams; do not share world records.
            rng = Random(f'{seed}/{domain}/{kind}')
            first, other = [f'item-{i}' for i in rng.sample(range(10000), 2)]
            desired, alternate = rng.sample(adapter.values, 2)
            for i in range(2):
                ambiguous = kind == 'ambiguous'
                missing = kind == 'missing' and i == 1
                evidence = () if missing else (Evidence('note-1', desired, True, 2),)
                o = adapter.observe((first, other) if ambiguous else (first,), evidence,
                                    'target' if ambiguous else 'value')
                reply = ('declined' if i else first) if ambiguous else desired
                w = World({first:alternate, other:alternate}, first, desired, (first, other),
                          () if missing else ('note-1',), reply, not ambiguous)
                p = Proposal(adapter.tool, first, desired if not missing else None,
                             () if missing else ('note-1',), o.slot)
                yield Case(f'{domain}-{kind}', str(i+1), o, w, p)
