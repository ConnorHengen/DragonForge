"""Check alternate movement scales, drop limits and the sector search."""
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.worlds import generate,names
from dragonforge.sectors import reachable, AIR
for i,name in enumerate(names):
    for seed in (17,0,1):
        q=generate(SimpleNamespace(seed=seed,index=i,jump=2.6,jump_height=.82))
        assert q.pitch<2.6 and q.step<.82 and reachable(q)
        q.block(*q.goal[:2],0,0,-7,q.goal[2],AIR)
        assert not reachable(q)
