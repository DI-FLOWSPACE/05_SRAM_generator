from itertools import chain
from pathlib import Path

from config import *
import analysis as _ana


cwd = Path(__file__).parent


def task_gen_tbs():
    spice_files = tuple(chain(
        *(
            (f"testbenches/{tb}_lvmos_tt.spi", f"testbenches/{tb}_lvmos_ss.spi", f"testbenches/{tb}_lvmos_ff.spi")
            for tb in chain(*tbs.values())
        )
    ))

    return dict(
        doc="Generate SPICE simulation test benches",
        file_dep=(cwd.joinpath("generate_structures.py"),),
        targets=spice_files,
        actions=(
            "./generate_structures.py",
        ),
    )


def task_run_tb():
    for tb in chain(*tbs.values()):
        yield dict(
            name=tb,
            file_dep=(f"testbenches/{tb}_lvmos_tt.spi", f"testbenches/{tb}_lvmos_ss.spi", f"testbenches/{tb}_lvmos_ff.spi"),
            targets=(f"raw/{tb}_lvmos_tt.raw", f"raw/{tb}_lvmos_ss.raw", f"raw/{tb}_lvmos_ff.raw"),
            actions=(
                f"./run_tb.sh {tb}",
            ),
        )


def task_analyze():
    for data in ("nonovl", "rowdec", "wldriver", "colperiph", "bllength"):
        raw_files = tuple(chain(*(
            (f"raw/{tb}_lvmos_tt.raw", f"raw/{tb}_lvmos_ss.raw", f"raw/{tb}_lvmos_ff.raw")
            for tb in tbs[data]
        )))
        pkl_file = f"data/{data}.pkl"
        yield dict(
            name=data,
            file_dep=raw_files,
            targets=(pkl_file,),
            actions=(_ana.analyze_all[data],),
        )
