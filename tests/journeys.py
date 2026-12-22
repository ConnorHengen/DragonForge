"""Verify repeatability and seed diversity of the actual solid sectors."""
import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.worlds import generate,names
for index,name in enumerate(names):
    seen=set()
    for seed in (17,42,0,1,2):
        cfg=SimpleNamespace(seed=seed,index=index)
        q=generate(cfg)
        assert q.reached
        if seed==17:assert np.array_equal(q.vol,generate(cfg).vol)
        seen.add((q.vol>=0).tobytes())
    print(name,len(seen),flush=True)
    assert len(seen)>=4
