"""Q-234's synthetic inputs for `tests/test_survey_parts.py` and `tests/survey_parts_child.py`: every random draw a
child of the survey build's tests' role (`survey_seeds`' `survey_topstep_tests`, its toy keys in part SV-T, the
`plant` kind at history 1), never a literal seed. The bars are `extended/synthetic_bars.py`'s over Q-215's toy span
(a roll and the US clock change inside); S1 and the void calendar are Q-215's stand-ins (`survey_route_world`).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from extended import synthetic_bars as SB
from extended import survey_seeds as SVS

import survey_route_world as RW

#: the streams of the tests' role this world draws (each a `plant` key's plant index)
BARS, SHIFT = 0, 1


def derived(stream: int, i: int = 0) -> int:
    """A numpy seed derived from the tests' role: SeedSequence of its key (history 1, plant `stream`, replicate i)."""
    key = SVS.seed_key(SVS.issue("survey_topstep_tests"), "plant", part=SVS.PARTS["SV-T"], history=1,
                       plant=int(stream),
                     replicate=int(i))
    return int(np.random.SeedSequence([int(k) for k in key]).generate_state(1)[0])


#: a longer span for the replay's lever cases (passes, payouts and funded losses need months of trading)
LONG_END = RW.END.replace(month=12, day=30)


def bars(long: bool = False) -> pd.DataFrame:
    return SB.generate(SB.Spec(start=RW.START, end=LONG_END if long else RW.END, seed=derived(BARS)))
