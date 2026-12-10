#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""This is the script to generate the layout of the single cell test structures. This file
is planned to be submitted on Nov.'24 tape-out run of IHP SG13G2."""
from typing import Any, cast

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import layout as _lay, library as _lbry, factory as _fab
from pdkmaster.io.klayout import merge, export2db


from c4m.pdk import ihpsg13g2
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab,
    stdcellfab, stdcelllib,
    SPSRAMFactory, DPSRAMFactory,
)
prims = tech.primitives

passiv = cast(_prm.PadOpening, prims["Passiv"])

import pya
pya: Any

from support import *


#
# Some helper code
Metal1 = cast(_prm.MetalWire, prims["Metal1"])
Via1 = cast(_prm.Via, prims["Via1"])
Metal2 = cast(_prm.MetalWire, prims["Metal2"])
Via2 = cast(_prm.Via, prims["Via2"])
Metal3 = cast(_prm.MetalWire, prims["Metal3"])
Via3 = cast(_prm.Via, prims["Via3"])
Metal4 = cast(_prm.MetalWire, prims["Metal4"])
Via4 = cast(_prm.Via, prims["Via4"])
Metal5 = cast(_prm.MetalWire, prims["Metal5"])
TopMetal2 = cast(_prm.MetalWire, prims["TopMetal2"])

incl_sp6t1 = incl_sp6t2 = incl_sp6t3 = incl_dp8t1 = True
# Generation of certain cells can be disabled to speed up debuggin iterations
# incl_sp6t1 = False
# incl_sp6t2 = False
# incl_sp6t3 = False
# incl_dp8t1 = False

#
# Generate library with test structures

testlib = _lbry.Library(name="testlib", tech=tech)

sp6t_fab = SPSRAMFactory(
    lib=testlib, stdcellfab=stdcellfab,
)
dp8t_fab = DPSRAMFactory(
    lib=testlib, stdcellfab=stdcellfab,
)

# some standard cells
buf2_cell = stdcellfab.buf(drive=2)
fill_cell = stdcellfab.fill(width=1)

pad = BondPad()
testlib.cells += pad

# SRAM cell and layout generation
sp6t1_cell = sp6t2_cell = sp6t3_cell = dp8t1_cell = None
sp6t1frame_cell = sp6t2frame_cell = sp6t3frame_cell = dp8t1frame_cell = None

if incl_sp6t1:
    print("Generating SP6T1 block")
    sp6t1_cell = sp6t_fab.timingtestblock(
        words=128, word_size=8, we_size=1,
    )
    sp6t1_cell.layout

    sp6t1frame_cell = SPPadFrame(name="SP01", sp_cell=sp6t1_cell, bondpad=pad)
    sp6t1frame_cell.layout
    testlib.cells += sp6t1frame_cell

if incl_sp6t2:
    print("Generating SP6T2 block")
    sp6t2_cell = sp6t_fab.timingtestblock(
        words=256, word_size=16, we_size=2,
    )
    sp6t2_cell.layout

    sp6t2frame_cell = SPPadFrame(name="SP02", sp_cell=sp6t2_cell, bondpad=pad)
    sp6t2frame_cell.layout
    testlib.cells += sp6t2frame_cell

if incl_sp6t3:
    print("Generating SP6T3 block")
    sp6t3_cell = sp6t_fab.timingtestblock(words=512, word_size=32, we_size=4)
    sp6t3_cell.layout

    sp6t3frame_cell = SPPadFrame(name="SP03", sp_cell=sp6t3_cell, bondpad=pad)
    sp6t3frame_cell.layout
    testlib.cells += sp6t3frame_cell

if incl_dp8t1:
    print("Generating DP8T1 block")
    dp8t1_cell = dp8t_fab.timingtestblock(words=512, word_size=32, we_size=4)
    dp8t1_cell.layout

    dp8t1frame_cell = DPPadFrame(name="DP01", dp_cell=dp8t1_cell, bondpad=pad)
    dp8t1frame_cell.layout
    testlib.cells += dp8t1frame_cell

print("SRAM block generation done")

# Outer dimension of the seal ring
chip_bb = _geo.Rect(left=0.0, bottom=0.0, right=3600.0, top=5000.0)

# Top cell
top_fab = _fab.CellFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
    cell_class=_fab.FactoryCell,
)
top_cell = top_fab.new_cell(name="SRAMBlocksTest")
top_ckt = top_cell.new_circuit()

top_vss = top_ckt.new_net(name="vss", external=True)
top_vdd = top_ckt.new_net(name="vdd", external=True)
top_iovss = top_ckt.new_net(name="iovss", external=True)
top_iovdd = top_ckt.new_net(name="iovdd", external=True)

srin = top_ckt.new_net(name="srin_int", external=True)

top_c2l = top_cell.new_circuit2layout()

# IO ring has 320µm width
io_width = 320.0
io_inner = _geo.Rect(
    left=(chip_bb.left + io_width),
    bottom=(chip_bb.bottom + io_width),
    right=(chip_bb.right - io_width),
    top=(chip_bb.top - io_width),
)
# vss/vdd ring is 2µm from the inner IO
dcring_inner = _geo.Rect.from_rect(
    rect=io_inner, bias=2.0,
)

# we take 30µm extra for routing for placing the inner designs
border_width = 350.0
dsgn_bb = _geo.Rect(
    left=(chip_bb.left + border_width),
    bottom=(chip_bb.bottom + border_width),
    right=(chip_bb.right - border_width),
    top=(chip_bb.top - border_width),
)


xy_io_bot0 = _geo.Point(x=380.0, y=140.0)
xy_io_left0 = _geo.Point(x=140.0, y=420.0)

pad_hpitch = 184.0
pad_vpitch = 272.0
dxy_h = _geo.Point(x=pad_hpitch, y=0.0)
dxy_v = _geo.Point(x=0.0, y=pad_vpitch)
iocell_width = 80.0

ioinpin_shape = _geo.Rect(
    left=39.725, bottom=179.71, right=40.225, top=180.0,
)
iooutpin_shape = _geo.Rect(
    left=38.145, bottom=179.71, right=41.855, top=180.0,
)
ioanapin_shape = _geo.Rect(
    left=26.105, bottom=179.71, right=50.875, top=180.0,
)

ioinpin_shape_bot0 = ioinpin_shape + xy_io_bot0
iooutpin_shape_bot0 = ioinpin_shape + xy_io_bot0
ioanapin_shape_bot0 = ioanapin_shape + xy_io_bot0

rot = _geo.Rotation.MX
top_left = _geo.Point(x=0.0, y=chip_bb.top)
ioinpin_shape_top0 = (
    ioinpin_shape.rotated(rotation=rot) + top_left
    + xy_io_bot0.rotated(rotation=rot)
)
iooutpin_shape_top0 = (
    iooutpin_shape.rotated(rotation=rot) + top_left
    + xy_io_bot0.rotated(rotation=rot)
)
ioanapin_shape_top0 = (
    ioanapin_shape.rotated(rotation=rot) + top_left
    + xy_io_bot0.rotated(rotation=rot)
)

rot = _geo.Rotation.MX90
ioinpin_shape_left0 = (
    ioinpin_shape.rotated(rotation=rot)
    + xy_io_left0
)
iooutpin_shape_left0 = (
    iooutpin_shape.rotated(rotation=rot)
    + xy_io_left0
)
ioanapin_shape_left0 = (
    ioanapin_shape.rotated(rotation=rot)
    + xy_io_left0
)

rot = _geo.Rotation.MY
bottom_right = _geo.Point(x=chip_bb.right, y=0.0)
ioinpin_shape_right0 = (
    ioinpin_shape_left0.rotated(rotation=rot) + bottom_right
)
iooutpin_shape_right0 = (
    iooutpin_shape_left0.rotated(rotation=rot) + bottom_right
)
ioanapin_shape_right0 = (
    ioanapin_shape_left0.rotated(rotation=rot) + bottom_right
)

xy_bp_bot0 = _geo.Point(x=385.0, y=70.0)
xy_bp_left0 = _geo.Point(x=70.0, y=425.0)
xy_bp_top0 = _geo.Point(x=385, y=(chip_bb.top - 70.0 - 70.0))
xy_bp_right0 = _geo.Point(x=(chip_bb.right - 70.0 - 70.0), y=425.0)

bp_shape = _geo.Rect(left=0.0, bottom=0.0, right=70.0, top=70.0)

bp_shape_bot0 = bp_shape + xy_bp_bot0
bp_shape_left0 = bp_shape + xy_bp_left0
bp_shape_top0 = bp_shape + xy_bp_top0
bp_shape_right0 = bp_shape + xy_bp_right0

# use design boundary as cell boundary but don't re-center cell
top_c2l.set_boundary(bnd=dsgn_bb, recenter=None)

#
# Place the SRAM blocks

sp6t1_d = sp6t2_d = sp6t3_d = dp8t1_d = None

sp6t1_vdd = top_ckt.new_net(name="sp6t1_vdd", external=True)
sp6t1_clk = top_ckt.new_net(name="sp6t1_clk_int", external=False)
sp6t1_in_shift = top_ckt.new_net(name="sp6t1_in_shift_int", external=False)
sp6t1_in_latch = top_ckt.new_net(name="sp6t1_in_latch_int", external=False)
sp6t1_in_srout = top_ckt.new_net(name="sp6t1_in_srout_int", external=False)
sp6t1_out_shift = top_ckt.new_net(name="sp6t1_out_shift_int", external=False)
sp6t1_out_latch = top_ckt.new_net(name="sp6t1_out_latch_int", external=False)
sp6t1_out_l2s = top_ckt.new_net(name="sp6t1_out_l2s_int", external=False)
sp6t1_out_srout = top_ckt.new_net(name="sp6t1_out_srout_int", external=False)

sp6t1bp_clk = top_ckt.new_net(name="sp6t1_clk", external=True)
sp6t1bp_in_shift = top_ckt.new_net(name="sp6t1_in_shift", external=True)
sp6t1bp_in_latch = top_ckt.new_net(name="sp6t1_in_latch", external=True)
sp6t1bp_in_srout = top_ckt.new_net(name="sp6t1_in_srout", external=True)
sp6t1bp_out_shift = top_ckt.new_net(name="sp6t1_out_shift", external=True)
sp6t1bp_out_latch = top_ckt.new_net(name="sp6t1_out_latch", external=True)
sp6t1bp_out_l2s = top_ckt.new_net(name="sp6t1_out_l2s", external=True)
sp6t1bp_out_srout = top_ckt.new_net(name="sp6t1_out_srout", external=True)

sp6t1frame_vss = top_ckt.new_net(name="sp6t1_vss_frame", external=True)
sp6t1frame_vdd_periph = top_ckt.new_net(name="sp6t1_vdd_periph_frame", external=True)
sp6t1frame_vdd_block = top_ckt.new_net(name="sp6t1_vdd_block_frame", external=True)
sp6t1frame_clk = top_ckt.new_net(name="sp6t1_clk_frame", external=True)
sp6t1frame_in_shift = top_ckt.new_net(name="sp6t1_in_shift_frame", external=True)
sp6t1frame_in_latch = top_ckt.new_net(name="sp6t1_in_latch_frame", external=True)
sp6t1frame_in_srin = top_ckt.new_net(name="sp6t1_in_srin_frame", external=True)
sp6t1frame_in_srout = top_ckt.new_net(name="sp6t1_in_srout_frame", external=True)
sp6t1frame_out_shift = top_ckt.new_net(name="sp6t1_out_shift_frame", external=True)
sp6t1frame_out_latch = top_ckt.new_net(name="sp6t1_out_latch_frame", external=True)
sp6t1frame_out_l2s = top_ckt.new_net(name="sp6t1_out_l2s_frame", external=True)
sp6t1frame_out_srin = top_ckt.new_net(name="sp6t1_out_srin_frame", external=True)
sp6t1frame_out_srout = top_ckt.new_net(name="sp6t1_out_srout_frame", external=True)

if incl_sp6t1:
    assert sp6t1_cell is not None
    assert sp6t1frame_cell is not None

    sp6t1_d = top_c2l.add_instance(
        cell=sp6t1_cell, inst_name="sp6t1",
        rotation=_geo.Rotation.MX90,
        align=(
            _lay.C2LFixLeft(prim=None, value=dsgn_bb.left),
            _lay.C2LFixBottom(prim=None, value=(dsgn_bb.bottom + 4*pad_vpitch)),
        ),
        connections={
            "vss": top_vss,
            "vdd_periph": top_vdd,
            "vdd_block": sp6t1_vdd,
            "clk": sp6t1_clk,
            "in_shift": sp6t1_in_shift,
            "in_latch": sp6t1_in_latch,
            "in_srin": srin,
            "in_srout": sp6t1_in_srout,
            "out_shift": sp6t1_out_shift,
            "out_latch": sp6t1_out_latch,
            "out_l2s": sp6t1_out_l2s,
            "out_srin": srin,
            "out_srout": sp6t1_out_srout,
        },
    )

    sp6t1frame_d = top_c2l.add_instance(
        cell=sp6t1frame_cell, inst_name="sp6t1frame",
        origin=_geo.Point(x=1200.0, y=1000.0),
        connections={
            "vss": sp6t1frame_vss,
            "vdd_periph": sp6t1frame_vdd_periph,
            "vdd_block": sp6t1frame_vdd_block,
            "clk": sp6t1frame_clk,
            "in_shift": sp6t1frame_in_shift,
            "in_latch": sp6t1frame_in_latch,
            "in_srin": sp6t1frame_in_srin,
            "in_srout": sp6t1frame_in_srout,
            "out_shift": sp6t1frame_out_shift,
            "out_latch": sp6t1frame_out_latch,
            "out_l2s": sp6t1frame_out_l2s,
            "out_srin": sp6t1frame_out_srin,
            "out_srout": sp6t1frame_out_srout,
        },
    )
    for net in (
        sp6t1frame_vss,
        sp6t1frame_vdd_periph,
        sp6t1frame_vdd_block,
        sp6t1frame_clk,
        sp6t1frame_in_shift,
        sp6t1frame_in_latch,
        sp6t1frame_in_srin,
        sp6t1frame_in_srout,
        sp6t1frame_out_shift,
        sp6t1frame_out_latch,
        sp6t1frame_out_l2s,
        sp6t1frame_out_srin,
        sp6t1frame_out_srout,
    ):
        sp6t1frame_d.promote_pin(prim=TopMetal2, net=net)

sp6t2_vdd = top_ckt.new_net(name="sp6t2_vdd", external=True)
sp6t2_clk = top_ckt.new_net(name="sp6t2_clk_int", external=False)
sp6t2_in_shift = top_ckt.new_net(name="sp6t2_in_shift_int", external=False)
sp6t2_in_latch = top_ckt.new_net(name="sp6t2_in_latch_int", external=False)
sp6t2_in_srout = top_ckt.new_net(name="sp6t2_in_srout_int", external=False)
sp6t2_out_shift = top_ckt.new_net(name="sp6t2_out_shift_int", external=False)
sp6t2_out_latch = top_ckt.new_net(name="sp6t2_out_latch_int", external=False)
sp6t2_out_l2s = top_ckt.new_net(name="sp6t2_out_l2s_int", external=False)
sp6t2_out_srout = top_ckt.new_net(name="sp6t2_out_srout_int", external=False)

sp6t2bp_clk = top_ckt.new_net(name="sp6t2_clk", external=True)
sp6t2bp_in_shift = top_ckt.new_net(name="sp6t2_in_shift", external=True)
sp6t2bp_in_latch = top_ckt.new_net(name="sp6t2_in_latch", external=True)
sp6t2bp_in_srout = top_ckt.new_net(name="sp6t2_in_srout", external=True)
sp6t2bp_out_shift = top_ckt.new_net(name="sp6t2_out_shift", external=True)
sp6t2bp_out_latch = top_ckt.new_net(name="sp6t2_out_latch", external=True)
sp6t2bp_out_l2s = top_ckt.new_net(name="sp6t2_out_l2s", external=True)
sp6t2bp_out_srout = top_ckt.new_net(name="sp6t2_out_srout", external=True)

sp6t2frame_vss = top_ckt.new_net(name="sp6t2_vss_frame", external=True)
sp6t2frame_vdd_periph = top_ckt.new_net(name="sp6t2_vdd_periph_frame", external=True)
sp6t2frame_vdd_block = top_ckt.new_net(name="sp6t2_vdd_block_frame", external=True)
sp6t2frame_clk = top_ckt.new_net(name="sp6t2_clk_frame", external=True)
sp6t2frame_in_shift = top_ckt.new_net(name="sp6t2_in_shift_frame", external=True)
sp6t2frame_in_latch = top_ckt.new_net(name="sp6t2_in_latch_frame", external=True)
sp6t2frame_in_srin = top_ckt.new_net(name="sp6t2_in_srin_frame", external=True)
sp6t2frame_in_srout = top_ckt.new_net(name="sp6t2_in_srout_frame", external=True)
sp6t2frame_out_shift = top_ckt.new_net(name="sp6t2_out_shift_frame", external=True)
sp6t2frame_out_latch = top_ckt.new_net(name="sp6t2_out_latch_frame", external=True)
sp6t2frame_out_l2s = top_ckt.new_net(name="sp6t2_out_l2s_frame", external=True)
sp6t2frame_out_srin = top_ckt.new_net(name="sp6t2_out_srin_frame", external=True)
sp6t2frame_out_srout = top_ckt.new_net(name="sp6t2_out_srout_frame", external=True)

if incl_sp6t2:
    assert sp6t2_cell is not None
    assert sp6t2frame_cell is not None

    sp6t2_d = top_c2l.add_instance(
        cell=sp6t2_cell, inst_name="sp6t2",
        align=(
            _lay.C2LFixX(dsgn_bb.center.x - tech.on_grid(0.5*sp6t2_cell.width)),
            _lay.C2LFixBottom(prim=None, value=dsgn_bb.left),
        ),
        connections={
            "vss": top_vss,
            "vdd_periph": top_vdd,
            "vdd_block": sp6t2_vdd,
            "clk": sp6t2_clk,
            "in_shift": sp6t2_in_shift,
            "in_latch": sp6t2_in_latch,
            "in_srin": srin,
            "in_srout": sp6t2_in_srout,
            "out_shift": sp6t2_out_shift,
            "out_latch": sp6t2_out_latch,
            "out_l2s": sp6t2_out_l2s,
            "out_srin": srin,
            "out_srout": sp6t2_out_srout,
        },
    )

    sp6t2frame_d = top_c2l.add_instance(
        cell=sp6t2frame_cell, inst_name="sp6t2frame",
        origin=_geo.Point(x=1800.0, y=1000.0),
        connections={
            "vss": sp6t2frame_vss,
            "vdd_periph": sp6t2frame_vdd_periph,
            "vdd_block": sp6t2frame_vdd_block,
            "clk": sp6t2frame_clk,
            "in_shift": sp6t2frame_in_shift,
            "in_latch": sp6t2frame_in_latch,
            "in_srin": sp6t2frame_in_srin,
            "in_srout": sp6t2frame_in_srout,
            "out_shift": sp6t2frame_out_shift,
            "out_latch": sp6t2frame_out_latch,
            "out_l2s": sp6t2frame_out_l2s,
            "out_srin": sp6t2frame_out_srin,
            "out_srout": sp6t2frame_out_srout,
        },
    )
    for net in (
        sp6t2frame_vss,
        sp6t2frame_vdd_periph,
        sp6t2frame_vdd_block,
        sp6t2frame_clk,
        sp6t2frame_in_shift,
        sp6t2frame_in_latch,
        sp6t2frame_in_srin,
        sp6t2frame_in_srout,
        sp6t2frame_out_shift,
        sp6t2frame_out_latch,
        sp6t2frame_out_l2s,
        sp6t2frame_out_srin,
        sp6t2frame_out_srout,
    ):
        sp6t2frame_d.promote_pin(prim=TopMetal2, net=net)

sp6t3_vdd = top_ckt.new_net(name="sp6t3_vdd", external=True)
sp6t3_clk = top_ckt.new_net(name="sp6t3_clk_int", external=False)
sp6t3_in_shift = top_ckt.new_net(name="sp6t3_in_shift_int", external=False)
sp6t3_in_latch = top_ckt.new_net(name="sp6t3_in_latch_int", external=False)
sp6t3_in_srout = top_ckt.new_net(name="sp6t3_in_srout_int", external=False)
sp6t3_out_shift = top_ckt.new_net(name="sp6t3_out_shift_int", external=False)
sp6t3_out_latch = top_ckt.new_net(name="sp6t3_out_latch_int", external=False)
sp6t3_out_l2s = top_ckt.new_net(name="sp6t3_out_l2s_int", external=False)
sp6t3_out_srout = top_ckt.new_net(name="sp6t3_out_srout_int", external=False)

sp6t3bp_clk = top_ckt.new_net(name="sp6t3_clk", external=True)
sp6t3bp_in_shift = top_ckt.new_net(name="sp6t3_in_shift", external=True)
sp6t3bp_in_latch = top_ckt.new_net(name="sp6t3_in_latch", external=True)
sp6t3bp_in_srout = top_ckt.new_net(name="sp6t3_in_srout", external=True)
sp6t3bp_out_shift = top_ckt.new_net(name="sp6t3_out_shift", external=True)
sp6t3bp_out_latch = top_ckt.new_net(name="sp6t3_out_latch", external=True)
sp6t3bp_out_l2s = top_ckt.new_net(name="sp6t3_out_l2s", external=True)
sp6t3bp_out_srout = top_ckt.new_net(name="sp6t3_out_srout", external=True)

sp6t3frame_vss = top_ckt.new_net(name="sp6t3_vss_frame", external=True)
sp6t3frame_vdd_periph = top_ckt.new_net(name="sp6t3_vdd_periph_frame", external=True)
sp6t3frame_vdd_block = top_ckt.new_net(name="sp6t3_vdd_block_frame", external=True)
sp6t3frame_clk = top_ckt.new_net(name="sp6t3_clk_frame", external=True)
sp6t3frame_in_shift = top_ckt.new_net(name="sp6t3_in_shift_frame", external=True)
sp6t3frame_in_latch = top_ckt.new_net(name="sp6t3_in_latch_frame", external=True)
sp6t3frame_in_srin = top_ckt.new_net(name="sp6t3_in_srin_frame", external=True)
sp6t3frame_in_srout = top_ckt.new_net(name="sp6t3_in_srout_frame", external=True)
sp6t3frame_out_shift = top_ckt.new_net(name="sp6t3_out_shift-frame", external=True)
sp6t3frame_out_latch = top_ckt.new_net(name="sp6t3_out_latch_frame", external=True)
sp6t3frame_out_l2s = top_ckt.new_net(name="sp6t3_out_l2s_frame", external=True)
sp6t3frame_out_srin = top_ckt.new_net(name="sp6t3_out_srin_frame", external=True)
sp6t3frame_out_srout = top_ckt.new_net(name="sp6t3_out_srout_frame", external=True)

if incl_sp6t3:
    assert sp6t3_cell is not None
    assert sp6t3frame_cell is not None

    sp6t3_d = top_c2l.add_instance(
        cell=sp6t3_cell, inst_name="sp6t3",
        rotation=_geo.Rotation.R90,
        align=(
            _lay.C2LFixRight(prim=None, value=dsgn_bb.right),
            _lay.C2LFixBottom(prim=None, value=dsgn_bb.left),
        ),
        connections={
            "vss": top_vss,
            "vdd_periph": top_vdd,
            "vdd_block": sp6t3_vdd,
            "clk": sp6t3_clk,
            "in_shift": sp6t3_in_shift,
            "in_latch": sp6t3_in_latch,
            "in_srin": srin,
            "in_srout": sp6t3_in_srout,
            "out_shift": sp6t3_out_shift,
            "out_latch": sp6t3_out_latch,
            "out_l2s": sp6t3_out_l2s,
            "out_srin": srin,
            "out_srout": sp6t3_out_srout,
        },
    )

    sp6t3frame_d = top_c2l.add_instance(
        cell=sp6t3frame_cell, inst_name="sp6t3frame",
        origin=_geo.Point(x=2400.0, y=1000.0),
        connections={
            "vss": sp6t3frame_vss,
            "vdd_periph": sp6t3frame_vdd_periph,
            "vdd_block": sp6t3frame_vdd_block,
            "clk": sp6t3frame_clk,
            "in_shift": sp6t3frame_in_shift,
            "in_latch": sp6t3frame_in_latch,
            "in_srin": sp6t3frame_in_srin,
            "in_srout": sp6t3frame_in_srout,
            "out_shift": sp6t3frame_out_shift,
            "out_latch": sp6t3frame_out_latch,
            "out_l2s": sp6t3frame_out_l2s,
            "out_srin": sp6t3frame_out_srin,
            "out_srout": sp6t3frame_out_srout,
        },
    )
    for net in (
        sp6t3frame_vss,
        sp6t3frame_vdd_periph,
        sp6t3frame_vdd_block,
        sp6t3frame_clk,
        sp6t3frame_in_shift,
        sp6t3frame_in_latch,
        sp6t3frame_in_srin,
        sp6t3frame_in_srout,
        sp6t3frame_out_shift,
        sp6t3frame_out_latch,
        sp6t3frame_out_l2s,
        sp6t3frame_out_srin,
        sp6t3frame_out_srout,
    ):
        sp6t3frame_d.promote_pin(prim=TopMetal2, net=net)

dp8t1_vdd = top_ckt.new_net(name="dp8t1_vdd", external=True)
dp8t1_clk1 = top_ckt.new_net(name="dp8t1_clk1_int", external=False)
dp8t1_in_shift1 = top_ckt.new_net(name="dp8t1_in_shift1_int", external=False)
dp8t1_in_latch1 = top_ckt.new_net(name="dp8t1_in_latch1_int", external=False)
dp8t1_in_srout1 = top_ckt.new_net(name="dp8t1_in_srout1_int", external=False)
dp8t1_out_shift1 = top_ckt.new_net(name="dp8t1_out_shift1_int", external=False)
dp8t1_out_latch1 = top_ckt.new_net(name="dp8t1_out_latch1_int", external=False)
dp8t1_out_l2s1 = top_ckt.new_net(name="dp8t1_out_l2s1_int", external=False)
dp8t1_out_srout1 = top_ckt.new_net(name="dp8t1_out_srout1_int", external=False)
dp8t1_clk2 = top_ckt.new_net(name="dp8t1_clk2_int", external=False)
dp8t1_in_shift2 = top_ckt.new_net(name="dp8t1_in_shift2_int", external=False)
dp8t1_in_latch2 = top_ckt.new_net(name="dp8t1_in_latch2_int", external=False)
dp8t1_in_srout2 = top_ckt.new_net(name="dp8t1_in_srout2_int", external=False)
dp8t1_out_shift2 = top_ckt.new_net(name="dp8t1_out_shift2_int", external=False)
dp8t1_out_latch2 = top_ckt.new_net(name="dp8t1_out_latch2_int", external=False)
dp8t1_out_l2s2 = top_ckt.new_net(name="dp8t1_out_l2s2_int", external=False)
dp8t1_out_srout2 = top_ckt.new_net(name="dp8t1_out_srout2_int", external=False)

dp8t1bp_clk1 = top_ckt.new_net(name="dp8t1_clk1", external=True)
dp8t1bp_in_shift1 = top_ckt.new_net(name="dp8t1_in_shift1", external=True)
dp8t1bp_in_latch1 = top_ckt.new_net(name="dp8t1_in_latch1", external=True)
dp8t1bp_in_srout1 = top_ckt.new_net(name="dp8t1_in_srout1", external=True)
dp8t1bp_out_shift1 = top_ckt.new_net(name="dp8t1_out_shift1", external=True)
dp8t1bp_out_latch1 = top_ckt.new_net(name="dp8t1_out_latch1", external=True)
dp8t1bp_out_l2s1 = top_ckt.new_net(name="dp8t1_out_l2s1", external=True)
dp8t1bp_out_srout1 = top_ckt.new_net(name="dp8t1_out_srout1", external=True)
dp8t1bp_clk2 = top_ckt.new_net(name="dp8t1_clk2", external=True)
dp8t1bp_in_shift2 = top_ckt.new_net(name="dp8t1_in_shift2", external=True)
dp8t1bp_in_latch2 = top_ckt.new_net(name="dp8t1_in_latch2", external=True)
dp8t1bp_in_srout2 = top_ckt.new_net(name="dp8t1_in_srout2", external=True)
dp8t1bp_out_shift2 = top_ckt.new_net(name="dp8t1_out_shift2", external=True)
dp8t1bp_out_latch2 = top_ckt.new_net(name="dp8t1_out_latch2", external=True)
dp8t1bp_out_l2s2 = top_ckt.new_net(name="dp8t1_out_l2s2", external=True)
dp8t1bp_out_srout2 = top_ckt.new_net(name="dp8t1_out_srout2", external=True)

dp8t1frame_vss = top_ckt.new_net(name="dp8t1_vss_frame", external=True)
dp8t1frame_vdd_periph = top_ckt.new_net(name="dp8t1_vdd_periph_frame", external=True)
dp8t1frame_vdd_block = top_ckt.new_net(name="dp8t1_vdd_block_frame", external=True)
dp8t1frame_clk1 = top_ckt.new_net(name="dp8t1_clk1_frame", external=True)
dp8t1frame_in_shift1 = top_ckt.new_net(name="dp8t1_in_shift1_frame", external=True)
dp8t1frame_in_latch1 = top_ckt.new_net(name="dp8t1_in_latch1_frame", external=True)
dp8t1frame_in_srin = top_ckt.new_net(name="dp8t1_in_srin_frame", external=True)
dp8t1frame_in_srout1 = top_ckt.new_net(name="dp8t1_in_srout1_frame", external=True)
dp8t1frame_out_shift1 = top_ckt.new_net(name="dp8t1_out_shift1_frame", external=True)
dp8t1frame_out_latch1 = top_ckt.new_net(name="dp8t1_out_latch1_frame", external=True)
dp8t1frame_out_l2s = top_ckt.new_net(name="dp8t1_out_l2s_frame", external=True)
dp8t1frame_out_srin = top_ckt.new_net(name="dp8t1_out_srin_frame", external=True)
dp8t1frame_out_srout1 = top_ckt.new_net(name="dp8t1_out_srout1_frame", external=True)
dp8t1frame_clk2 = top_ckt.new_net(name="dp8t1_clk2_frame", external=True)
dp8t1frame_in_shift2 = top_ckt.new_net(name="dp8t1_in_shift2_frame", external=True)
dp8t1frame_in_latch2 = top_ckt.new_net(name="dp8t1_in_latch2_frame", external=True)
dp8t1frame_in_srout2 = top_ckt.new_net(name="dp8t1_in_srout2_frame", external=True)
dp8t1frame_out_shift2 = top_ckt.new_net(name="dp8t1_out_shift2_frame", external=True)
dp8t1frame_out_latch2 = top_ckt.new_net(name="dp8t1_out_latch2_frame", external=True)
dp8t1frame_out_srout2 = top_ckt.new_net(name="dp8t1_out_srout2_frame", external=True)

if incl_dp8t1:
    assert dp8t1_cell is not None
    assert dp8t1frame_cell is not None

    dp8t1_d = top_c2l.add_instance(
        cell=dp8t1_cell, inst_name="dp8t1",
        rotation=_geo.Rotation.MX,
        align=(
            _lay.C2LFixX(dsgn_bb.center.x - tech.on_grid(0.5*dp8t1_cell.width)),
            _lay.C2LFixTop(prim=None, value=dsgn_bb.top),
        ),
        connections={
            "vss": top_vss,
            "vdd_periph": top_vdd,
            "vdd_block": dp8t1_vdd,
            "clk1": dp8t1_clk1,
            "in_shift1": dp8t1_in_shift1,
            "in_latch1": dp8t1_in_latch1,
            "in_srin1": srin,
            "in_srout1": dp8t1_in_srout1,
            "out_shift1": dp8t1_out_shift1,
            "out_latch1": dp8t1_out_latch1,
            "out_l2s1": dp8t1_out_l2s1,
            "out_srin1": srin,
            "out_srout1": dp8t1_out_srout1,
            "clk2": dp8t1_clk2,
            "in_shift2": dp8t1_in_shift2,
            "in_latch2": dp8t1_in_latch2,
            "in_srin2": srin,
            "in_srout2": dp8t1_in_srout2,
            "out_shift2": dp8t1_out_shift2,
            "out_latch2": dp8t1_out_latch2,
            "out_l2s2": dp8t1_out_l2s2,
            "out_srin2": srin,
            "out_srout2": dp8t1_out_srout2,
        },
    )

    dp8t1frame_d = top_c2l.add_instance(
        cell=dp8t1frame_cell, inst_name="dp8t1frame",
        origin=_geo.Point(x=1800.0, y=2750.0),
        connections={
            "vss": dp8t1frame_vss,
            "vdd_periph": dp8t1frame_vdd_periph,
            "vdd_block": dp8t1frame_vdd_block,
            "clk1": dp8t1frame_clk1,
            "in_shift1": dp8t1frame_in_shift1,
            "in_latch1": dp8t1frame_in_latch1,
            "in_srin": dp8t1frame_in_srin,
            "in_srout1": dp8t1frame_in_srout1,
            "out_shift1": dp8t1frame_out_shift1,
            "out_latch1": dp8t1frame_out_latch1,
            "out_l2s": dp8t1frame_out_l2s,
            "out_srin": dp8t1frame_out_srin,
            "out_srout1": dp8t1frame_out_srout1,
            "clk2": dp8t1frame_clk2,
            "in_shift2": dp8t1frame_in_shift2,
            "in_latch2": dp8t1frame_in_latch2,
            "in_srout2": dp8t1frame_in_srout2,
            "out_shift2": dp8t1frame_out_shift2,
            "out_latch2": dp8t1frame_out_latch2,
            "out_srout2": dp8t1frame_out_srout2,
        },
    )
    for net in (
        dp8t1frame_vss,
        dp8t1frame_vdd_periph,
        dp8t1frame_vdd_block,
        dp8t1frame_clk1,
        dp8t1frame_clk2,
        dp8t1frame_in_shift1,
        dp8t1frame_in_shift2,
        dp8t1frame_in_latch1,
        dp8t1frame_in_latch2,
        dp8t1frame_in_srin,
        dp8t1frame_in_srout1,
        dp8t1frame_in_srout2,
        dp8t1frame_out_shift1,
        dp8t1frame_out_shift2,
        dp8t1frame_out_latch1,
        dp8t1frame_out_latch2,
        dp8t1frame_out_l2s,
        dp8t1frame_out_srin,
        dp8t1frame_out_srout1,
        dp8t1frame_out_srout2,
    ):
        dp8t1frame_d.promote_pin(prim=TopMetal2, net=net)

print("SRAM placed")


#
# connecting signals

# srin; 7th IO cell on the right
srin_m2ring = _geo.Ring(
    outer_bound=_geo.Rect.from_rect(rect=io_inner, bias=-1.0),
    ring_width=2.0
)
top_cell.layout.add_shape(
    shape=srin_m2ring, layer=Metal2, net=srin,
)

iopinshape = ioinpin_shape_right0 + 6*dxy_v
bpshape = bp_shape_right0 + 6*dxy_v

srin_io = top_ckt.new_net(name="srin_io", external=False)
bp_srin = top_ckt.new_net(name="srin", external=False)
buf2_d = top_c2l.add_instance(
    cell=buf2_cell, inst_name="srin_buf", rotation=_geo.Rotation.R90,
    connections={
        "i": srin_io,
        "q": srin,
        "vss": top_vss,
        "vdd": top_vdd,
    }
)
m1pin_bb = buf2_d.bounds(prim=Metal1, pin=True, net=srin_io)
buf2_d.align(
    _lay.C2LFixRight(
        prim=None,
        value=(srin_m2ring.outer_bound.right - srin_m2ring.ring_width - 0.5),
    ),
    _lay.C2LFixY(iopinshape.center.y - m1pin_bb.center.y),
)

fill_d1 = top_c2l.add_instance(
    cell=fill_cell, inst_name="srin_fill0", rotation=_geo.Rotation.R90,
    connections={"vss": top_vss, "vdd": top_vdd},
    align=(
        _lay.C2LAlignRight(prim=None, data=buf2_d),
        _lay.C2LAbutOnTop(prim=None, data=buf2_d)
    )
)
fill_d2 = top_c2l.add_instance(
    cell=fill_cell, inst_name="srin_fill1", rotation=_geo.Rotation.R90,
    connections={"vss": top_vss, "vdd": top_vdd},
    align=(
        _lay.C2LAlignRight(prim=None, data=buf2_d),
        _lay.C2LAbutOnBottom(prim=None, data=buf2_d)
    )
)

via1_d = top_c2l.new_wire(
    net=srin_io, wire=Via1, wire_params=dict(
        columns=2, bottom_enclosure="wide", top_enclosure="wide",
    ),
    align=(
        _lay.C2LAlignRight(prim=Metal1, data=buf2_d, data_pin=True),
        _lay.C2LAlignCenterY(prim=Metal1, data=buf2_d, data_pin=True),
    )
)
via2_d = top_c2l.new_wire(
    net=srin_io, wire=Via2, wire_params=dict(
        columns=2, bottom_enclosure="wide", top_enclosure="tall",
    ),
    align=(
        _lay.C2LAlignRight(prim=Metal2, data=via1_d),
        _lay.C2LAlignCenterY(prim=Metal2, data=via1_d),
    )
)
via2_d.assure_area(prim=Metal2, extensions=dict(max_width=None))

shape = _geo.Rect.from_rect(
    rect=iopinshape, left=via2_d.bounds(prim=Metal3).left,
)
top_c2l.new_wire(net=srin_io, wire=Metal3, shape=shape)

via1_d = top_c2l.new_wire(
    net=srin, wire=Via1, wire_params=dict(
        columns=2, bottom_enclosure="wide", top_enclosure="wide",
    ),
    align=(
        _lay.C2LAlignRight(prim=Metal1, data=buf2_d, data_pin=True),
        _lay.C2LAlignCenterY(prim=Metal1, data=buf2_d, data_pin=True),
    )
)
via1_d.extend_bb(prim=Metal2, right=srin_m2ring.outer_bound.right)

top_c2l.new_wire(
    net=bp_srin, wire=TopMetal2, pin=True, shape=bpshape,
)

# top_vss
m1pin_bb = fill_d1.bounds(prim=Metal1, pin=True, net=top_vss)
o = m1pin_bb.center
w = m1pin_bb.width
h = m1pin_bb.height
top_c2l.new_wire(
    net=top_vss, wire=Via1, wire_params=dict(
        bottom_width=w, bottom_height=h,
        top_width=w, top_height=h,
    ), origin=o,
)
via2_d = top_c2l.new_wire(
    net=top_vss, wire=Via2, wire_params=dict(
        bottom_width=w, bottom_height=h,
        top_width=w, top_height=h,
    ), origin=o,
)
via2_d.extend_bb(prim=Metal3, right=dcring_inner.right)

# top_vdd
m1pin_bb = fill_d2.bounds(prim=Metal1, pin=True, net=top_vdd)
o = m1pin_bb.center
w = m1pin_bb.width
h = m1pin_bb.height
top_c2l.new_wire(
    net=top_vdd, wire=Via1, wire_params=dict(
        bottom_width=w, bottom_height=h,
        top_width=w, top_height=h,
    ), origin=o,
)
top_c2l.new_wire(
    net=top_vdd, wire=Via2, wire_params=dict(
        bottom_width=w, bottom_height=h,
        top_width=w, top_height=h,
    ), origin=o,
)
via3_d = top_c2l.new_wire(
    net=top_vdd, wire=Via3, wire_params=dict(
        bottom_width=w, bottom_height=h,
        top_width=w, top_height=h,
    ), origin=o,
)
via3_d.extend_bb(prim=Metal4, right=dcring_inner.right)

if incl_sp6t1:
    assert sp6t1_d is not None

    lrs = set(
        _geo.leftright(left=shape.bounds.left, right=shape.bounds.right)
        for shape in sp6t1_d.filter_shapes(
            prim=Metal2, pin=True, net=srin, split=True,
        )
    )
    assert len(lrs) == 2
    for lr in lrs:
        top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.Rect(
            left=lr.left, bottom=srin_m2ring.outer_bound.bottom,
            right=lr.right, top=sp6t1_d.bottom,
        ))

    # sp6t1_out_shift; 4th IO cell on left
    iopinshape = ioinpin_shape_left0 + 3*dxy_v
    bpshape = bp_shape_left0 + 3*dxy_v

    via2_d = top_c2l.new_wire(
        net=sp6t1_out_shift, wire=Via2, wire_params=dict(
            rows=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=sp6t1_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t1_out_shift,
    )

    top_c2l.new_wire(
        net =sp6t1bp_out_shift, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_out_l2s; 3rd IO cell on left
    iopinshape = ioinpin_shape_left0 + 2*dxy_v
    bpshape = bp_shape_left0 + 2*dxy_v

    via2_d = top_c2l.new_wire(
        net=sp6t1_out_l2s, wire=Via2, wire_params=dict(
            rows=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=sp6t1_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t1_out_l2s,
    )

    top_c2l.new_wire(
        net =sp6t1bp_out_l2s, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_in_shift; 2nd IO cell on left
    iopinshape = ioinpin_shape_left0 + dxy_v
    bpshape = bp_shape_left0 + dxy_v

    via2_d = top_c2l.new_wire(
        net=sp6t1_in_shift, wire=Via2, wire_params=dict(
            rows=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t1_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t1_in_shift,
    )

    top_c2l.new_wire(
        net =sp6t1bp_in_shift, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_in_latch; 1st IO cell on left
    iopinshape = ioinpin_shape_left0
    bpshape = bp_shape_left0

    via2_d = top_c2l.new_wire(
        net=sp6t1_in_latch, wire=Via2, wire_params=dict(
            rows=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t1_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t1_in_latch,
    )

    top_c2l.new_wire(
        net =sp6t1bp_in_latch, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_clk; 5th IO cell on left
    iopinshape = ioinpin_shape_left0 + 4*dxy_v
    bpshape = bp_shape_left0 + 4*dxy_v

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _geo.GoRight(5.0),
        _lay.MPGoToVH(data=sp6t1_d, pin=True),
        prim=Metal3, net=sp6t1_clk,
    )

    top_c2l.new_wire(
        net =sp6t1bp_clk, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_out_latch; 6th IO cell on left
    iopinshape = ioinpin_shape_left0 + 5*dxy_v
    bpshape = bp_shape_left0 + 5*dxy_v
    via2_d1 = top_c2l.new_wire(
        net=sp6t1_out_latch, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide",
            top_height=iopinshape.height, top_enclosure="wide",
        ),
        origin=_geo.Point(
            x=(iopinshape.center.x + 8.0), y=iopinshape.center.y,
        )
    )
    via2_d1.extend_bb(prim=Metal3, left=iopinshape.center.x)
    
    m3pins = tuple(sp6t1_d.filter_shapes(
        net=sp6t1_out_latch, prim=Metal3, pin=True,
    ))
    assert len(m3pins) == 1
    m3pin = m3pins[0]
    assert isinstance(m3pin, _geo.Polygon) and not isinstance(m3pin, _geo.Rect)
    left = sp6t1_d.left
    m3pin_leftpoints = tuple(filter(
        lambda p: p.x < (left + _geo.epsilon),
        m3pin.points,
    ))
    assert len(m3pin_leftpoints) == 2
    h = tech.on_grid(
        abs(m3pin_leftpoints[0].y - m3pin_leftpoints[1].y),
        mult=2,
    )
    y = tech.on_grid(0.5*(m3pin_leftpoints[0].y + m3pin_leftpoints[1].y))

    via2_d2 = top_c2l.new_wire(
        net=sp6t1_out_latch, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide",
            top_height=h, top_enclosure="wide",
        ),
        origin=_geo.Point(
            x=(iopinshape.center.x + 8.0), y=y,
        )
    )
    via2_d2.extend_bb(prim=Metal2, top=via2_d1)
    via2_d2.extend_bb(prim=Metal3, right=sp6t1_d.left)

    top_c2l.new_wire(
        net =sp6t1bp_out_latch, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_out_srout; 7th IO cell on bottom
    iopinshape = iooutpin_shape_left0 + 6*dxy_v
    bpshape = bp_shape_left0 + 6*dxy_v
    via2_d = top_c2l.new_wire(
        net=sp6t1_out_srout, wire=Via2, wire_params=dict(
            rows=3, bottom_enclosure="tall", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t1_d, data_pin=True),
            _lay.C2LFixY(iopinshape.center.y)
        ),
    )
    via2_d.extend_bb(prim=Metal3, left=iopinshape.left)
    via2_d.extend_bb(prim=Metal2, bottom=sp6t1_d.top)

    top_c2l.new_wire(
        net =sp6t1bp_out_srout, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t1_in_srout; 8th IO cell on left
    iopinshape = iooutpin_shape_left0 + 7*dxy_v
    bpshape = bp_shape_left0 + 7*dxy_v
    via2_d = top_c2l.new_wire(
        net=sp6t1_in_srout, wire=Via2, wire_params=dict(
            rows=3, bottom_enclosure="tall", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t1_d, data_pin=True),
            _lay.C2LFixY(iopinshape.center.y)
        ),
    )
    via2_d.extend_bb(prim=Metal3, left=iopinshape.left)
    via2_d.extend_bb(prim=Metal2, bottom=sp6t1_d.top)

    top_c2l.new_wire(
        net =sp6t1bp_in_srout, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # top_vss
    sp6t1_d.extend_bb(
        prim=Metal3, net=top_vss, from_pin=True, left=dcring_inner.left,
    )

    # top_vdd
    m3pin_bb = sp6t1_d.bounds(prim=Metal3, pin=True, net=top_vdd)
    via3_d = top_c2l.new_wire(
        net=top_vdd, wire=Via3, wire_params=dict(
            rows=3, bottom_width=m3pin_bb.width, bottom_enclosure="tall"
        ),
        origin=m3pin_bb.center,
    )
    via3_d.extend_bb(prim=Metal4, left=dcring_inner.left)

    # sp6t1_vdd; 9th IO cell on left
    iopinshape = ioanapin_shape_left0 + 8*dxy_v
    bpshape = bp_shape_left0 + 8*dxy_v
    m3pin_d = top_c2l.new_wire(
        net=sp6t1_vdd, wire=Metal3, shape=iopinshape,
    )
    top_c2l.new_multipath(
        _lay.MPStart(data=m3pin_d, position="left"),
        _lay.MPGoToH(data=sp6t1_d, pin=True),
        _geo.SetWidth(30.0),
        _lay.MPGoToV(data=sp6t1_d, pin=True),
        prim=Metal3, net=sp6t1_vdd,
    )

    top_c2l.new_wire(
        net =sp6t1_vdd, wire=TopMetal2, pin=True, shape=bpshape,
    )

if incl_sp6t2:
    assert sp6t2_d is not None

    bottops = list(set(
        _geo.bottop(bot=shape.bounds.bottom, top=shape.bounds.top)
        for shape in sp6t2_d.filter_shapes(
            prim=Metal2, pin=True, net=srin, split=True,
        )
    ))
    assert len(bottops) == 2
    bottops.sort(key=lambda bt: bt.bot)
    bottop = bottops[1]
    d = top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.MultiPath(
        _geo.Start(
            point=_geo.Point(x=sp6t2_d.left, y=bottop.mid),
            width=bottop.height,
        ),
        _geo.GoLeft(2.0),
        _geo.GoToY(srin_m2ring.bounds.bottom),
        ))
    bottop = bottops[0]
    top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.Rect(
        left=(sp6t2_d.left - 2.0), bottom=bottop.bot,
        right=sp6t2_d.left, top=bottop.top,
    ))

    # top_vss
    sp6t2_d.extend_bb(
        prim=Metal3, net=top_vss, from_pin=True, bottom=dcring_inner.bottom,
    )

    # top_vdd
    m3pin_bb = sp6t2_d.bounds(prim=Metal3, pin=True, net=top_vdd)
    via3_d = top_c2l.new_wire(
        net=top_vdd, wire=Via3, wire_params=dict(
            columns=3, bottom_height=m3pin_bb.height, bottom_enclosure="tall"
        ),
        origin=m3pin_bb.center,
    )
    via3_d.extend_bb(prim=Metal4, bottom=dcring_inner.bottom)

    # sp6t2_vdd; 11th IO cell on bottom
    iopinshape = ioanapin_shape_bot0 + 10*dxy_h
    bpshape = bp_shape_bot0 + 10*dxy_h
    m3pin_d = top_c2l.new_wire(
        net=sp6t2_vdd, wire=Metal3, shape=iopinshape,
    )
    top_c2l.new_multipath(
        _lay.MPStart(data=m3pin_d, position="top"),
        _lay.MPGoToV(data=sp6t2_d, pin=True),
        _geo.SetWidth(30.0),
        _lay.MPGoToH(data=sp6t2_d, pin=True),
        prim=Metal3, net=sp6t2_vdd,
    )

    top_c2l.new_wire(
        net =sp6t2_vdd, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_in_srout; 10th IO cell on bottom
    iopinshape = iooutpin_shape_bot0 + 9*dxy_h
    bpshape = bp_shape_bot0 + 9*dxy_h
    shape = _geo.Rect.from_rect(rect=iopinshape, top=(sp6t2_d.bottom - 8.0))
    m3pin_d = top_c2l.new_wire(
        net=sp6t2_in_srout, wire=Metal3, shape=shape,
    )
    via2_d = top_c2l.new_wire(
        net=sp6t2_in_srout, wire=Via2, wire_params=dict(
            columns=3, bottom_enclosure="wide", top_enclosure="tall",
        ),
        origin=_geo.Point(x=iopinshape.center.x, y=(sp6t2_d.bottom - 8.0)),
    )
    top_c2l.new_multipath(
        _lay.MPStart(data=sp6t2_d, pin=True, position="right"),
        _geo.GoRight(8.0),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal2, net=sp6t2_in_srout,
    )

    top_c2l.new_wire(
        net =sp6t2bp_in_srout, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_out_srout; 9th IO cell on bottom
    iopinshape = iooutpin_shape_bot0 + 8*dxy_h
    bpshape = bp_shape_bot0 + 8*dxy_h
    shape = _geo.Rect.from_rect(rect=iopinshape, top=(sp6t2_d.bottom - 5.0))
    m3pin_d = top_c2l.new_wire(
        net=sp6t2_out_srout, wire=Metal3, shape=shape,
    )
    via2_d = top_c2l.new_wire(
        net=sp6t2_out_srout, wire=Via2, wire_params=dict(
            columns=3, bottom_enclosure="wide", top_enclosure="tall",
        ),
        origin=_geo.Point(x=iopinshape.center.x, y=(sp6t2_d.bottom - 5.0)),
    )
    top_c2l.new_multipath(
        _lay.MPStart(data=sp6t2_d, pin=True, position="right"),
        _geo.GoRight(5.0),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal2, net=sp6t2_out_srout,
    )

    top_c2l.new_wire(
        net =sp6t2bp_out_srout, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_out_latch; 8th IO cell on botom
    iopinshape = ioinpin_shape_bot0 + 7*dxy_h
    bpshape = bp_shape_bot0 + 7*dxy_h

    m3pins = tuple(sp6t2_d.filter_shapes(
        net=sp6t2_out_latch, prim=Metal3, pin=True,
    ))
    assert len(m3pins) == 1
    m3pin = m3pins[0]
    assert isinstance(m3pin, _geo.Polygon) and not isinstance(m3pin, _geo.Rect)
    bottom = sp6t2_d.bottom
    m3pin_botpoints = tuple(filter(
        lambda p: p.y < (bottom + _geo.epsilon),
        m3pin.points,
    ))
    assert len(m3pin_botpoints) == 2
    m3pin_edge = _geo.Line(
        point1=m3pin_botpoints[0],
        point2=m3pin_botpoints[1],
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoUp(2.0),
        _lay.MPGoToHV(edge=m3pin_edge),
        prim=Metal3, net=sp6t2_out_latch,
    )

    top_c2l.new_wire(
        net =sp6t2bp_out_latch, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_clk; 7th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 6*dxy_h
    bpshape = bp_shape_bot0 + 6*dxy_h

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoUp(5.0),
        _lay.MPGoToHV(data=sp6t2_d, pin=True),
        prim=Metal3, net=sp6t2_clk,
    )

    top_c2l.new_wire(
        net =sp6t2bp_clk, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_out_shift; 6th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 5*dxy_h
    bpshape = bp_shape_bot0 + 5*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t2_out_shift, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=sp6t2_d, data_pin=True),
            _lay.C2LAlignTop(prim=Metal2, data=sp6t2_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=sp6t2_out_shift,
    )

    top_c2l.new_wire(
        net =sp6t2bp_out_shift, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_out_l2s; 5th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 4*dxy_h
    bpshape = bp_shape_bot0 + 4*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t2_out_l2s, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=sp6t2_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t2_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=sp6t2_out_l2s,
    )

    top_c2l.new_wire(
        net =sp6t2bp_out_l2s, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_in_shift; 4th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 3*dxy_h
    bpshape = bp_shape_bot0 + 3*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t2_in_shift, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=sp6t2_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=sp6t2_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=sp6t2_in_shift,
    )

    top_c2l.new_wire(
        net =sp6t2bp_in_shift, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t2_in_latch; 3th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 2*dxy_h
    bpshape = bp_shape_bot0 + 2*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t2_in_latch, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=sp6t2_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=sp6t2_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=sp6t2_in_latch,
    )

    top_c2l.new_wire(
        net =sp6t2bp_in_latch, wire=TopMetal2, pin=True, shape=bpshape,
    )

if incl_sp6t3:
    assert sp6t3_d is not None

    lrs = set(
        _geo.leftright(left=shape.bounds.left, right=shape.bounds.right)
        for shape in sp6t3_d.filter_shapes(
            prim=Metal2, pin=True, net=srin, split=True,
        )
    )
    assert len(lrs) == 2
    for lr in lrs:
        top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.Rect(
            left=lr.left, bottom=srin_m2ring.outer_bound.bottom,
            right=lr.right, top=sp6t3_d.bottom,
        ))

    # sp6t3_in_latch; 14th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 13*dxy_h
    bpshape = bp_shape_bot0 + 13*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t3_in_latch, wire=Via2, wire_params=dict(
            rows=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t3_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t3_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoUp(9.0),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t3_in_latch,
    )

    top_c2l.new_wire(
        net =sp6t3bp_in_latch, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_in_shift; 15th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 14*dxy_h
    bpshape = bp_shape_bot0 + 14*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t3_in_shift, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t3_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t3_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoUp(6.0),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t3_in_shift,
    )

    top_c2l.new_wire(
        net =sp6t3bp_in_shift, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_out_l2s; 16th IO cell on bottom
    iopinshape = ioinpin_shape_bot0 + 15*dxy_h
    bpshape = bp_shape_bot0 + 15*dxy_h

    via2_d = top_c2l.new_wire(
        net=sp6t3_out_l2s, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=sp6t3_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=sp6t3_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoUp(3.0),
        _lay.MPGoToHV(data=via2_d),
        prim=Metal3, net=sp6t3_out_l2s,
    )

    top_c2l.new_wire(
        net =sp6t3bp_out_l2s, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_out_shift; 3rd IO cell on right
    iopinshape = ioinpin_shape_right0 + 2*dxy_v
    bpshape = bp_shape_right0 + 2*dxy_v

    via2_d = top_c2l.new_wire(
        net=sp6t3_out_shift, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="tall", top_enclosure="tall",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=sp6t3_d, data_pin=True),
            _lay.C2LFixY(iopinshape.center.y),
        )
    )
    via2_d.extend_bb(prim=Metal3, right=iopinshape.center.x)
    via2_d.extend_bb(prim=Metal2, bottom=sp6t3_d.top)

    top_c2l.new_wire(
        net =sp6t3bp_out_shift, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_clk; 1st IO cell on right
    iopinshape = ioinpin_shape_right0
    bpshape = bp_shape_right0

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoLeft(3.0),
        _lay.MPGoToVH(data=sp6t3_d, pin=True),
        prim=Metal3, net=sp6t3_clk,
    )

    top_c2l.new_wire(
        net =sp6t3bp_clk, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_out_latch; 2nd IO cell on right
    iopinshape = ioinpin_shape_right0 + dxy_v
    bpshape = bp_shape_right0 + dxy_v

    m3pins = tuple(sp6t3_d.filter_shapes(
        net=sp6t3_out_latch, prim=Metal3, pin=True,
    ))
    assert len(m3pins) == 1
    m3pin = m3pins[0]
    assert isinstance(m3pin, _geo.Polygon) and not isinstance(m3pin, _geo.Rect)
    right = sp6t3_d.right
    m3pin_rightpoints = tuple(filter(
        lambda p: p.x > (right - _geo.epsilon),
        m3pin.points,
    ))
    assert len(m3pin_rightpoints) == 2
    m3pin_edge = _geo.Line(
        point1=m3pin_rightpoints[0],
        point2=m3pin_rightpoints[1],
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoLeft(6.0),
        _lay.MPGoToVH(edge=m3pin_edge),
        prim=Metal3, net=sp6t3_out_latch,
    )

    top_c2l.new_wire(
        net =sp6t3bp_out_latch, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_out_srout; 4th IO cell on bottom
    iopinshape = iooutpin_shape_right0 + 3*dxy_v
    bpshape = bp_shape_right0 + 3*dxy_v

    via2_d = top_c2l.new_wire(
        net=sp6t3_out_srout, wire=Via2, wire_params=dict(
            bottom_enclosure="tall",
            top_height=iopinshape.height, top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t3_d, data_pin=True),
            _lay.C2LFixY(iopinshape.center.y),
        ),
    )
    via2_d.extend_bb(prim=Metal2, bottom=sp6t3_d.top)
    via2_d.extend_bb(prim=Metal3, right=iopinshape.center.x)

    top_c2l.new_wire(
        net =sp6t3bp_out_srout, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # sp6t3_in_srout; 5th IO cell on right
    iopinshape = iooutpin_shape_right0 + 4*dxy_v
    bpshape = bp_shape_right0 + 4*dxy_v

    via2_d = top_c2l.new_wire(
        net=sp6t3_in_srout, wire=Via2, wire_params=dict(
            bottom_enclosure="tall",
            top_height=iopinshape.height, top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal2, data=sp6t3_d, data_pin=True),
            _lay.C2LFixY(iopinshape.center.y),
        ),
    )
    via2_d.extend_bb(prim=Metal2, bottom=sp6t3_d.top)
    via2_d.extend_bb(prim=Metal3, right=iopinshape.center.x)

    top_c2l.new_wire(
        net =sp6t3bp_in_srout, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # top_vss
    sp6t3_d.extend_bb(
        prim=Metal3, net=top_vss, from_pin=True, right=dcring_inner.right,
    )

    # top_vdd
    m3pin_bb = sp6t3_d.bounds(prim=Metal3, pin=True, net=top_vdd)
    via3_d = top_c2l.new_wire(
        net=top_vdd, wire=Via3, wire_params=dict(
            rows=3, bottom_width=m3pin_bb.width, bottom_enclosure="tall"
        ),
        origin=m3pin_bb.center,
    )
    via3_d.extend_bb(prim=Metal4, right=dcring_inner.right)

    # sp6t3_vdd; 6th IO cell on right
    iopinshape = ioanapin_shape_right0 + 5*dxy_v
    bpshape = bp_shape_right0 + 5*dxy_v
    m3pin_d = top_c2l.new_wire(
        net=sp6t3_vdd, wire=Metal3, shape=iopinshape,
    )
    top_c2l.new_multipath(
        _lay.MPStart(data=m3pin_d, position="right"),
        _lay.MPGoToH(data=sp6t3_d, pin=True),
        _geo.SetWidth(30.0),
        _lay.MPGoToV(data=sp6t3_d, pin=True),
        prim=Metal3, net=sp6t3_vdd,
    )

    top_c2l.new_wire(
        net =sp6t3_vdd, wire=TopMetal2, pin=True, shape=bpshape,
    )

if incl_dp8t1:
    assert dp8t1_d is not None

    bottops_left = set()
    bottops_right = set()

    # srin
    for shape in dp8t1_d.filter_shapes(
        prim=Metal2, pin=True, net=srin, split=True,
    ):
        if shape.bounds.left < (dp8t1_d.left + _geo.epsilon):
            bottops_left.add(_geo.bottop(
                bot=shape.bounds.bottom, top=shape.bounds.top,
            ))
        if shape.bounds.right > (dp8t1_d.right - _geo.epsilon):
            bottops_right.add(_geo.bottop(
                bot=shape.bounds.bottom, top=shape.bounds.top,
            ))
    bottops_left = list(bottops_left)
    bottops_left.sort(key=lambda bt: bt.bot)
    bottops_right = list(bottops_right)
    bottops_right.sort(key=lambda bt: bt.bot)

    assert len(bottops_left) == 2
    assert len(bottops_right) == 2

    bottop = bottops_left[0]
    top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.MultiPath(
        _geo.Start(
            point=_geo.Point(x=dp8t1_d.left, y=bottop.mid),
            width=bottop.height,
        ),
        _geo.GoLeft(2.0),
        _geo.GoToY(srin_m2ring.bounds.top),
    ))
    bottop = bottops_left[1]
    top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.MultiPath(
        _geo.Start(
            point=_geo.Point(x=dp8t1_d.left, y=bottop.mid),
            width=bottop.height,
        ),
        _geo.GoLeft(2.0),
    ))

    bottop = bottops_right[0]
    top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.MultiPath(
        _geo.Start(
            point=_geo.Point(x=dp8t1_d.right, y=bottop.mid),
            width=bottop.height,
        ),
        _geo.GoRight(2.0),
        _geo.GoToY(srin_m2ring.bounds.top),
    ))
    bottop = bottops_right[1]
    top_c2l.new_wire(net=srin, wire=Metal2, shape=_geo.MultiPath(
        _geo.Start(
            point=_geo.Point(x=dp8t1_d.right, y=bottop.mid),
            width=bottop.height,
        ),
        _geo.GoRight(2.0),
        _geo.GoToY(srin_m2ring.bounds.top),
    ))

    # top_vdd
    dp8t1_d.extend_bb(
        prim=Metal4, net=top_vdd, from_pin=True, top=dcring_inner.top,
    )

    # dp8t1_vdd; 9th IO cell on top
    iopinshape = ioanapin_shape_top0 + 8*dxy_h
    bpshape = bp_shape_top0 + 8*dxy_h
    iopinedge = _geo.Line(
        point1=_geo.Point(x=iopinshape.left, y=iopinshape.bottom),
        point2=_geo.Point(x=iopinshape.right, y=iopinshape.bottom),
    )
    m4pin_bb = dp8t1_d.bounds(prim=Metal4, pin=True, net=dp8t1_vdd)

    via3_d = top_c2l.new_wire(
        net=dp8t1_vdd, wire=Via3, wire_params=dict(
            rows=10, top_width=m4pin_bb.width, space=0.29,
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal4, data=dp8t1_d, data_pin=True),
            _lay.C2LMinBottom(prim=Metal4, value=dp8t1_d.top),
            _lay.C2LMaxTop(prim=Metal4, value=dcring_inner.top),
        )
    )
    via3_d.extend_bb(prim=Metal4, bottom=dp8t1_d)
    top_c2l.new_multipath(
        _lay.MPStart(data=via3_d, position="left"),
        _lay.MPGoToHV(edge=iopinedge),
        prim=Metal3, net=dp8t1_vdd,
    )

    top_c2l.new_wire(
        net =dp8t1_vdd, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # top_vss
    m4pin_bb = dp8t1_d.bounds(prim=Metal4, pin=True, net=top_vss)

    via3_d = top_c2l.new_wire(
        net=top_vss, wire=Via3, wire_params=dict(
            rows=10, top_width=m4pin_bb.width, space=0.29,
        ),
        align=(
            _lay.C2LAlignCenterX(prim=Metal4, data=dp8t1_d, data_pin=True),
            _lay.C2LMinSpaceOnBottom(
                prim=Metal3, ref_data=via3_d, space=2*tech.computed.min_space(
                    primitive1=Metal3, width=15.0,
                ),
            ),
        )
    )
    via3_d.extend_bb(prim=Metal4, bottom=dp8t1_d)
    via3_d.extend_bb(prim=Metal3, top=dcring_inner.top)

    # dp8t1_out_latch1; 8th IO cell on top
    iopinshape = ioinpin_shape_top0 + 7*dxy_h
    bpshape = bp_shape_top0 + 7*dxy_h

    m3pins = tuple(dp8t1_d.filter_shapes(
        net=dp8t1_out_latch1, prim=Metal3, pin=True,
    ))
    assert len(m3pins) == 1
    m3pin = m3pins[0]
    assert isinstance(m3pin, _geo.Polygon) and not isinstance(m3pin, _geo.Rect)
    top = dp8t1_d.top
    m3pin_toppoints = tuple(filter(
        lambda p: p.y > (top - _geo.epsilon),
        m3pin.points,
    ))
    assert len(m3pin_toppoints) == 2
    m3pin_edge = _geo.Line(
        point1=m3pin_toppoints[0],
        point2=m3pin_toppoints[1],
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoDown(3.0),
        _lay.MPGoToHV(edge=m3pin_edge),
        prim=Metal3, net=dp8t1_out_latch1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_latch1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_clk1; 7th IO cell on top
    iopinshape = ioinpin_shape_top0 + 6*dxy_h
    bpshape = bp_shape_top0 + 6*dxy_h

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _geo.GoDown(6.0),
        _lay.MPGoToHV(data=dp8t1_d, pin=True),
        prim=Metal3, net=dp8t1_clk1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_clk1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_shift1; 10 IO cell on top
    iopinshape = ioinpin_shape_top0 + 9*dxy_h
    bpshape = bp_shape_top0 + 9*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_out_shift1, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="tall",
        ),
        align=(
            _lay.C2LFixX(iopinshape.center.x),
            _lay.C2LAlignBottom(prim=Metal2, data=dp8t1_d, data_pin=True),
        ),
    )
    via2_d.extend_bb(prim=Metal3, top=iopinshape.bottom)

    top_c2l.new_wire(
        net =dp8t1bp_out_shift1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_l2s1; 6th IO cell on top
    iopinshape = ioinpin_shape_top0 + 5*dxy_h
    bpshape = bp_shape_top0 + 5*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_out_l2s1, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignTop(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_out_l2s1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_l2s1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_in_shift1; 5th IO cell on top
    iopinshape = ioinpin_shape_top0 + 4*dxy_h
    bpshape = bp_shape_top0 + 4*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_in_shift1, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_in_shift1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_in_shift1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_in_latch1; 4th IO cell on top
    iopinshape = ioinpin_shape_top0 + 3*dxy_h
    bpshape = bp_shape_top0 + 3*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_in_latch1, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_in_latch1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_in_latch1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_srout1; 11 IO cell on top
    iopinshape = iooutpin_shape_top0 + 10*dxy_h
    bpshape = bp_shape_top0 + 10*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_out_srout1, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignTop(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_out_srout1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_srout1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_in_srout1; 12 IO cell on top
    iopinshape = iooutpin_shape_top0 + 11*dxy_h
    bpshape = bp_shape_top0 + 11*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_in_srout1, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_in_srout1,
    )

    top_c2l.new_wire(
        net =dp8t1bp_in_srout1, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_in_srout2; 3nd IO cell on top
    iopinshape = iooutpin_shape_top0 + 2*dxy_h
    bpshape = bp_shape_top0 + 2*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_in_srout2, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_in_srout2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_in_srout2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_srout2; 2nd IO cell on top
    iopinshape = iooutpin_shape_top0 + dxy_h
    bpshape = bp_shape_top0 + dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_out_srout2, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignLeft(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignTop(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_out_srout2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_srout2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_latch2; 15th IO cell on left
    iopinshape = ioinpin_shape_left0 + 14*dxy_v
    bpshape = bp_shape_left0 + 14*dxy_v

    m3pins = tuple(dp8t1_d.filter_shapes(
        net=dp8t1_out_latch2, prim=Metal3, pin=True,
    ))
    assert len(m3pins) == 1
    m3pin = m3pins[0]
    assert isinstance(m3pin, _geo.Polygon) and not isinstance(m3pin, _geo.Rect)
    bottom = dp8t1_d.bottom
    m3pin_bottompoints = tuple(filter(
        lambda p: p.y < (bottom + _geo.epsilon),
        m3pin.points,
    ))
    assert len(m3pin_bottompoints) == 2
    m3pin_edge = _geo.Line(
        point1=m3pin_bottompoints[0],
        point2=m3pin_bottompoints[1],
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _lay.MPGoToHV(edge=m3pin_edge),
        prim=Metal3, net=dp8t1_out_latch2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_latch2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_in_latch2; 13th IO cell on top
    iopinshape = ioinpin_shape_top0 + 12*dxy_h
    bpshape = bp_shape_top0 + 12*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_in_latch2, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_in_latch2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_in_latch2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_in_shift2; 14th IO cell on top
    iopinshape = ioinpin_shape_top0 + 13*dxy_h
    bpshape = bp_shape_top0 + 13*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_in_shift2, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignCenterY(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_in_shift2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_in_shift2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_l2s2; 15th IO cell on top
    iopinshape = ioinpin_shape_top0 + 14*dxy_h
    bpshape = bp_shape_top0 + 14*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_out_l2s2, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignBottom(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_out_l2s2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_l2s2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_out_shift2; 16th IO cell on top
    iopinshape = ioinpin_shape_top0 + 15*dxy_h
    bpshape = bp_shape_top0 + 15*dxy_h

    via2_d = top_c2l.new_wire(
        net=dp8t1_out_shift2, wire=Via2, wire_params=dict(
            columns=2, bottom_enclosure="wide", top_enclosure="wide",
        ),
        align=(
            _lay.C2LAlignRight(prim=Metal2, data=dp8t1_d, data_pin=True),
            _lay.C2LAlignTop(prim=Metal2, data=dp8t1_d, data_pin=True),
        )
    )

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.width),
        _lay.MPGoToVH(data=via2_d),
        prim=Metal3, net=dp8t1_out_shift2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_out_shift2, wire=TopMetal2, pin=True, shape=bpshape,
    )

    # dp8t1_clk2; 15th IO cell on right
    iopinshape = ioinpin_shape_right0 + 14*dxy_v
    bpshape = bp_shape_right0 + 14*dxy_v

    top_c2l.new_multipath(
        _geo.Start(point=iopinshape.center, width=iopinshape.height),
        _lay.MPGoToHV(data=dp8t1_d),
        prim=Metal3, net=dp8t1_clk2,
    )

    top_c2l.new_wire(
        net =dp8t1bp_clk2, wire=TopMetal2, pin=True, shape=bpshape,
    )

# top_vss
for bpshape in (
    bp_shape_bot0 + 11*dxy_h, # 12th on bottom
    bp_shape_left0 + 12*dxy_v, # 13th on left
    bp_shape_right0 + 10*dxy_v, # 11th on right
    bp_shape_right0 + 12*dxy_v, # 13th on right
):
    top_c2l.new_wire(
        net=top_vss, wire=TopMetal2, pin=True,
        shape=bpshape,
    )

# top_vdd
for bpshape in (
    bp_shape_bot0 + 12*dxy_h, # 13th on bottom
    bp_shape_left0 + 11*dxy_v, # 12th on left
    bp_shape_right0 + 9*dxy_v, # 10th on right
    bp_shape_right0 + 11*dxy_v, # 12th on right
):
    top_c2l.new_wire(
        net=top_vdd, wire=TopMetal2, pin=True,
        shape=bpshape,
    )

# top_iovss
for bpshape in (
    bp_shape_bot0 + dxy_h, # 2nd on bottom
    bp_shape_left0 + 9*dxy_v, # 10th on left
    bp_shape_left0 + 13*dxy_v, # 14th on left
    bp_shape_left0 + 15*dxy_v, # 16th on left
    bp_shape_right0 + 7*dxy_v, # 8th on right
    bp_shape_right0 + 13*dxy_v, # 14th on right
):
    top_c2l.new_wire(
        net=top_iovss, wire=TopMetal2, pin=True,
        shape=bpshape,
    )

# top_iovdd
for bpshape in (
    bp_shape_bot0, # 1st on bottom
    bp_shape_left0 + 10*dxy_v, # 11th on left
    bp_shape_top0, # 1st on top
    bp_shape_right0 + 8*dxy_v, # 9th on right
    bp_shape_right0 + 15*dxy_v, # 16th on right
):
    top_c2l.new_wire(
        net=top_iovdd, wire=TopMetal2, pin=True,
        shape=bpshape,
    )

#
# merge shapes

print("Merging shapes")

# We merge before doing interconnect to avoid triggering klayout bug
# first be sure all layout were generated
for cell in testlib.cells:
    cell.layout
merge(testlib)
merge(stdcelllib)


#
# post processing using klayout and export as gds
um = 1000

kltech = pya.Technology.technology_by_name("C4M.IHPSG13G2")
klsaveopt = kltech.save_layout_options.dup()
klsaveopt.write_context_info = False

# test structures with labels
kldb = export2db(
    testlib, gds_layers=ihpsg13g2.gds_layers,
    add_metalwire_label=True, add_pin_label=True,
    textgds_layers=ihpsg13g2.textgds_layers,
)

top_cell = kldb.cell("SRAMBlocksTest")

# Add padring
pads_lib = CellAdder(
    libname="padslib", filename="SRAMBlocksTest_Pads.oas", target_layout=kldb,
)
pads_idx = pads_lib["SRAMBlocksTest_Pads"]
top_cell.insert(pya.CellInstArray(pads_idx, pya.Trans(0, 0)))

# write gds
kldb.write("SRAMBlocksTest_labels.oas", klsaveopt)

# write netlist
with open("RadHardSRAMTest_labels_nopadring.spi", "w") as f:
    def postprocess() -> Iterable[str]:
        disable = False
        for line in ihpsg13g2.netlistfab.export_library(
            testlib, incl_dummysubcircuits=True,
        ).splitlines():
            if not disable:
                if not line.startswith((".subckt rsil", ".subckt rppd")):
                    yield line
                else:
                    yield "* " + line
                    disable = True
            else:
                yield "* " + line
                disable = not line.startswith(".ends")

    f.write("\n".join(postprocess()))

print("Design with labels exported")

# test structures
kldb = export2db(
    testlib, gds_layers=ihpsg13g2.gds_layers,
    add_pin_label=True,
    textgds_layers=ihpsg13g2.textgds_layers,
)

top_cell = kldb.cell("SRAMBlocksTest")

# Add padring
pads_lib = CellAdder(
    libname="padslib", filename="SRAMBlocksTest_Pads.oas", target_layout=kldb,
)
pads_idx = pads_lib["SRAMBlocksTest_Pads"]
top_cell.insert(pya.CellInstArray(pads_idx, pya.Trans(0, 0)))

# write gds
kldb.write("SRAMBlocksTest.oas", klsaveopt)

print("Design without labels exported")
