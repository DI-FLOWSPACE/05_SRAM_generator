#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""This is the script to generate the layout of the single cell test structures. This file
is planned to be submitted on Nov.'24 tape-out run of IHP SG13G2."""
from typing import Any, cast

from pdkmaster.technology import primitive as _prm
from pdkmaster.design import library as _lbry, factory as _fab
from pdkmaster.io.klayout import merge, export2db


from c4m.pdk import ihpsg13g2
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab,
)
prims = tech.primitives

passiv = cast(_prm.PadOpening, prims["Passiv"])

import pya
pya: Any

from support import *


#
# Generate library with test structures

testlib = _lbry.Library(name="testlib", tech=tech)

# pad = BondPad()
# testlib.cells += pad

# pad_frame = PadFrame(label="SRAM1", bondpad=pad)

# Top cell
top_fab = _fab.CellFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
    cell_class=_fab.FactoryCell,
)
top_cell = top_fab.new_cell(name="SRAMBlocksTest")
top_ckt = top_cell.new_circuit()

top_c2l = top_cell.new_circuit2layout()

#
# merge shapes

# first be sure all layout were generated
for cell in testlib.cells:
    cell.layout
merge(testlib)

#
# post processing using klayout and export as gds
um = 1000

# test structures
kldb = export2db(
    testlib, gds_layers=ihpsg13g2.gds_layers,
    add_pin_label=True, textgds_layers=ihpsg13g2.textgds_layers,
)

top_cell = kldb.cell("SRAMBlocksTest")

# Add padring
pads_lib = CellAdder(
    libname="padslib", filename="SRAMBlocksTest_Pads.oas", target_layout=kldb,
)
pads_idx = pads_lib["SRAMBlocksTest_Pads"]
top_cell.insert(pya.CellInstArray(pads_idx, pya.Trans(0, 0)))

# write gds
kltech = pya.Technology.technology_by_name("C4M.IHPSG13G2")
klsaveopt = kltech.save_layout_options.dup()
klsaveopt.write_context_info = False
kldb.write("SRAMBlocksTest.oas", klsaveopt)

#
# Write spice netlist
# with open("SingleCell_TestStructures.spi", "w") as f:
#     f.write(ihpsg13g2.netlistfab.export_library(lib=testlib, incl_dummysubcircuits=True))
