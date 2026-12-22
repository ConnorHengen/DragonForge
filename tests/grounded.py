"""Check the actual floor graph and reproducible mesh with a short jump."""
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dragonforge.build import generate,names,surface

for i in (1,3,9,13):
    q=generate(SimpleNamespace(seed=17,index=i,jump=2.6,jump_height=.82))
    faces=surface(q)
    assert q.reached and q.entry!=q.goal
    assert faces==surface(q)
    q.c.jump=4
    assert surface(q)!=faces
