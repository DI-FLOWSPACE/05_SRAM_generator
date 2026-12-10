from itertools import chain
from textwrap import dedent
from sys import stderr
from pathlib import Path

from config import *
import analysis as _ana

from pdkmaster.io.tasyag import AVTScriptAction


DOIT_CONFIG = {
    "default_tasks": ["task_help"],
}


cwd = Path(__file__).parent


def task_task_help():
    def f():
        print(dedent("""\
            There are two methods used for SRAM block performance modelling.
            One is SPICE simulation based modelling and is based on the tas-yagle tool suite.

            The following tasks are related to SPICE based modelling:
            - gen_tbs
            - run_tb
            - analyze
            The following are related to tas-yagle:
            - gen_blocks
            - char_blocks

            See README.md for more documentation on how to run the tasks
            """
        ), file=stderr)

    return dict(
        doc="Task documentation",
        file_dep=(),
        targets=(),
        uptodate=(False,),
        actions=(f,),
    )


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


spblocks_spice_file = cwd.joinpath("SPBlocks.spi")
spblocks_list_file = cwd.joinpath("SPBlocks_blocks.yml")
dpblocks_spice_file = cwd.joinpath("DPBlocks.spi")
dpblocks_list_file = cwd.joinpath("DPBlocks_blocks.yml")

def task_gen_blocks():
    return dict(
        doc="Generate SRAM blocks",
        file_dep=(
            cwd.joinpath("generate_blocks.py"),
        ),
        targets=(
            spblocks_spice_file, spblocks_list_file,
            dpblocks_spice_file, dpblocks_list_file,
        ),
        actions=("./generate_blocks.py",),
    )


def task_char_blocks():
    import yaml

    from pdkmaster.io.tasyag import AVTScriptAction

    hitas_dir = cwd.joinpath("hitas")

    def avt_script(block: str, corner: str, type_: str):
        from textwrap import dedent

        vddtemp = dict(
            nom=(1.2, 25),
            slow=(1.08, 125.0),
            fast=(1.32, -40),
        )
        vdd, temp = vddtemp[corner]

        libname = f"{block}_{corner}"

        return dedent(f"""\
            avt_config simToolModel hspice
            avt_config avtVddName "vdd:iovdd"
            avt_config avtVssName "vss:iovss"
            avt_config yagNoSupply "yes"
            avt_config avtLibraryDirs "../models"
            avt_LoadFile "../osdi/mosvar.osdi" osdi
            avt_LoadFile "../osdi/psp103.osdi" osdi
            avt_LoadFile "../osdi/psp103_nqs.osdi" osdi
            avt_LoadFile "../osdi/r3_cmc.osdi" osdi
            avt_config tasBefig yes
            avt_config tmaDriveCapaout yes
            avt_config avtPowerCalculation yes
            avt_config simSlope 20e-12
            avt_config simPowerSupply {vdd}
            avt_config simTemperature {temp}
            avt_LoadFile "corner.spi" spice
            avt_LoadFile "../../{type_}Blocks.spi" spice
            avt_config avtVectorize "[]"
            avt_config yagDetectPrecharge yes
            avt_config TasTreatPrecharge yes
            avt_config yagAutomaticRSDetection "mark+legal"

            inf_SetFigureName {block}
            inf_AddFile "../{block}.inf" {block}
            #inf_DefineSlopeRange default [list 25e-12 50e-12 100e-12 200e-12 400e-12 800e-12] custom
            #inf_DefineCapacitanceRange default [list 2.5e-15 5.0e-15 10.0e-15 20.0e-15 40.0e-15 80e-15] custom
            set tas [hitas {block}]
            lappend fig_list [tma_abstract $tas NULL]

            avt_config tmaLibraryName {libname}
            lib_DriveFile $fig_list NULL "../{libname}.lib" both
        """)

    def write_script(*, block: str, corner: str, type_: str):
        tcl_file = hitas_dir.joinpath(corner, f"{block}.tcl")
        with tcl_file.open("w") as f:
            f.write(avt_script(block=block, corner=corner, type_=type_))

    try:
        with spblocks_list_file.open("r") as f:
            spblocks = yaml.safe_load(f)
    except:
        spblocks = []
    try:
        with dpblocks_list_file.open("r") as f:
            dpblocks = yaml.safe_load(f)
    except:
        dpblocks = []
    for type_, blocks in (("SP", spblocks), ("DP", dpblocks)):
        for block in blocks:
            inf_file = hitas_dir.joinpath(f"{block}.inf")
            for corner in ("nom", "slow", "fast"):
                libname = f"{block}_{corner}"
                workdir = hitas_dir.joinpath(corner)

                yield dict(
                    name=libname,
                    file_dep=(
                        spblocks_spice_file, spblocks_list_file, inf_file,
                    ),
                    targets=(
                        hitas_dir.joinpath(f"{libname}.lib"),
                    ),
                    actions=(
                        (write_script, (), dict(block=block, corner=corner, type_=type_)),
                        AVTScriptAction(
                            avt_script=avt_script(block=block, corner=corner, type_=type_), work_dir=workdir,
                        ),
                    )
                )
