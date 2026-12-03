"""Hand-written, page-specific copy for the 100 representation pages."""
from .p001_010 import C as _a
from .p011_020 import C as _b
from .p021_030 import C as _c
from .p031_040 import C as _d
from .p041_050 import C as _e
from .p051_060 import C as _f
from .p061_075 import C as _g
from .p076_088 import C as _h
from .p089_100 import C as _i
CONTENT = {}
for _m in (_a, _b, _c, _d, _e, _f, _g, _h, _i):
    CONTENT.update(_m)

from .d001_020 import D as _d1
from .d021_050 import D as _d2
from .d051_100 import D as _d3
for _d in (_d1, _d2, _d3):
    for _n, _blocks in _d.items():
        CONTENT[_n]['deep'] = _blocks
