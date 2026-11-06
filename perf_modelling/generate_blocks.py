#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
import yaml
from pathlib import Path
from itertools import product, chain
from textwrap import dedent, indent
from collections.abc import Iterable
from typing import Any

from pdkmaster import design as _dsgn
from pdkmaster.io.klayout import merge, export2db
from c4m.flexmem import SP6TCellT, SP6TBlockT, DP8TCellT, DP8TBlockT
from c4m.pdk import ihpsg13g2

import pya
pya: Any

splibname = "SPBlocks"
splib = ihpsg13g2.Library(name=splibname)
sp6tfab = ihpsg13g2.SPSRAMFactory(lib=splib)

dplibname = "DPBlocks"
dplib = ihpsg13g2.Library(name=dplibname)
dp8tfab = ihpsg13g2.DPSRAMFactory(lib=dplib)


###
print("Generating blocks")
###
spblocks: list[SP6TBlockT] = []
dpblocks: list[DP8TBlockT] = []
for words, word_size in product((128, 256, 512), (8, 16, 64)):
    print(f"  {words}x{word_size}")

    block = sp6tfab.block(words=words, word_size=word_size, we_size=1, cell_name=f"Block_{words}x{word_size}")
    spblocks.append(block)
    block.circuit # Generate layout; generates all subcells

    block = dp8tfab.block(words=words, word_size=word_size, we_size=1, cell_name=f"Block_{words}x{word_size}")
    dpblocks.append(block)
    block.circuit # Generate layout; generates all subcells


# ###
# print("Merging shapes")
# ###
# # We merge before doing interconnect to avoid triggering klayout bug
# # first be sure all layout were generated
# for cell in chain(splib.cells, dplib.cells):
#     cell.layout
# merge(splib)


###
print("Writing block list")
###
with Path("SPBlocks_blocks.yml").open("w") as f:
    yaml.dump(list(block.name for block in spblocks), f)
with Path("DPBlocks_blocks.yml").open("w") as f:
    yaml.dump(list(block.name for block in dpblocks), f)


###
print("Writing netlist")
###
with open(f"{splibname}.spi", "w") as f:
    f.write(ihpsg13g2.netlistfab.export_library(splib, incl_dummysubcircuits=False))
with open(f"{dplibname}.spi", "w") as f:
    f.write(ihpsg13g2.netlistfab.export_library(dplib, incl_dummysubcircuits=False))


# ###
# print("Writing layout")
# ###
# kltech = pya.Technology.technology_by_name("C4M.IHPSG13G2")
# klsaveopt = kltech.save_layout_options.dup()
# klsaveopt.write_context_info = False

# # test structures with labels
# kldb = export2db(
#     splib, gds_layers=ihpsg13g2.gds_layers,
#     add_metalwire_label=True, add_pin_label=True,
#     textgds_layers=ihpsg13g2.textgds_layers,
# )
# kldb.write(f"{splibname}.oas", klsaveopt)


###
print("Writing .inf files")
###
hitas_dir = Path("hitas")
def iter_bitcell_paths(*, path: tuple[_dsgn.CellInstanceT, ...], insts: _dsgn.InstancesT) -> Iterable[str]:
    for inst in insts:
        if isinstance(inst, _dsgn.CellInstanceT):
            path2 = path + (inst,)
            if isinstance(inst.cell, (SP6TCellT, DP8TCellT)):
                yield ".".join(inst2.name for inst2 in path2)
            else:
                yield from iter_bitcell_paths(path=path2, insts=inst.cell.circuit.instances)
for block in chain(spblocks, dpblocks):
    is_sp = isinstance(block, SP6TBlockT)
    s = dedent(f"""\
        Name {block.name};

        SlopeIN
        Begin
            "default" : (25, 50, 100, 200, 400, 800) ;
        End;

        CapaOut
        Begin
            "default" : (2.5, 5, 10, 20, 40, 80) ;
        End;

        Memsym
        Begin
    """)
    for path in iter_bitcell_paths(path=(), insts=block.circuit.instances):
        s += f'    "{path}.bit" : "{path}.bit_n" ;\n'
    s += dedent(f"""\
        End;

        FalsePath
        Begin
    """)
    for n in range(block.word_size):
        if is_sp:
            s += indent(
                dedent(f"""\
                    "clk" <down> "q[{n}]";
                """),
                "   ",
            )
        else:
            s += indent(
                dedent(f"""\
                    "clk1" <down> "q1[{n}]";
                    "clk1" "q2[{n}]";
                    "clk2" <down> "q2[{n}]";
                    "clk2" "q1[{n}]";
                """),
                "   ",
            )
    if is_sp:
        s += dedent("""\
            End;

            Clock Connectors
            Begin
                "clk" : Up 500.0; Down 0.0; Period 1000.0;
            End;

            Asynchronous Clock Groups
            Begin
                "clk" : "clk";
            End;
        """)
    else:
        s += dedent("""\
            End;

            Clock Connectors
            Begin
                "clk1" : Up 500.0; Down 0.0; Period 1000.0;
                "clk2" : Up 550.0; Down 0.0; Period 1100.0;
            End;

            Asynchronous Clock Groups
            Begin
                "clk1" : "clk1";
                "clk2" : "clk2";
            End;
        """)
    with hitas_dir.joinpath(f"{block.name}.inf").open("w") as f:
        f.write(s)
