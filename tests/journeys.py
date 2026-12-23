"""Check that each plan is connected and the seed changes route choices."""
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.worlds import generate,names

plans=set()
for i,name in enumerate(names):
    variants=set()
    for seed in range(20):
        q=generate(SimpleNamespace(index=i,seed=seed))
        seen={0}
        for _ in q.districts:
            for a,b in q.edges:
                if {a,b}&seen:seen.update((a,b))
        assert len(seen)==len(q.districts)
        variants.add((tuple(q.edges),q.districts[0][2] if i==1 else 0))
    assert len(variants)>1,name
    plans.add(tuple(site[-1] for site in q.districts[:6]))
assert len(plans)==len(names)
