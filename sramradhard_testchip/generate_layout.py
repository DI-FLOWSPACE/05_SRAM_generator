#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""This is the script to generate the layout of the single cell test structures. This file
is planned to be submitted on Nov.'24 tape-out run of IHP SG13G2."""
from pathlib import Path
from typing import Iterable, Any, cast

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import layout as _lay, cell as _cel, library as _lbry, factory as _fab
from pdkmaster.io.klayout import merge, export2db

from c4m.flexmem import NMOSSpecification, PMOSSpecification, SP6TCellSpecification

from c4m.pdk import ihpsg13g2
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab,
    stdcellfab, stdcelllib,
    sramtech, sramlayoutfab,
    SPSRAMFactory, SPDICESRAMFactory,
)
prims = tech.primitives
sramprims = sramtech.primitives

passiv = cast(_prm.PadOpening, prims["Passiv"])

import pya
pya: Any

from support import *
from support import _Cell


incl_sp6t1 = incl_sp6t2 = incl_sp6t3 = incl_dice = incl_sp6t_tmr = incl_dice_tmr = True
# incl_sp6t1 = False
# incl_sp6t2 = False
# incl_sp6t3 = False
# incl_dice = False
# incl_sp6t_tmr = False
# incl_dice_tmr = False


#
work_dir = Path(__file__).parent
pdk_dir = work_dir.parent.joinpath("deps", "c4m-pdk-ihpsg13g2", "deps", "IHP-Open-PDK", "ihp-sg13g2")
assert pdk_dir.exists()

#
# Some helper code
prbound = cast(_prm.Auxiliary, prims["prBoundary"])
Metal1 = cast(_prm.MetalWire, prims["Metal1"])
Via1 = cast(_prm.Via, prims["Via1"])
Metal2 = cast(_prm.MetalWire, prims["Metal2"])
Via2 = cast(_prm.Via, prims["Via2"])
Metal3 = cast(_prm.MetalWire, prims["Metal3"])
Via3 = cast(_prm.Via, prims["Via3"])
Metal4 = cast(_prm.MetalWire, prims["Metal4"])
Via4 = cast(_prm.Via, prims["Via4"])
Metal5 = cast(_prm.MetalWire, prims["Metal5"])
TopMetal1 = cast(_prm.MetalWire, prims["TopMetal1"])
TopMetal2 = cast(_prm.MetalWire, prims["TopMetal2"])

#
# Generate library with test structures

testlib = _lbry.Library(name="testlib", tech=tech)

# Default SRAM generator
sp6t1_fab = SPSRAMFactory(
    lib=testlib, stdcellfab=stdcellfab, name_prefix="SP6T1",
)

# Bigger SRAM cell equal w NMOS & PMOS
sp6t2_fab = SPSRAMFactory(
    cell_spec=SP6TCellSpecification(
        pu_spec=PMOSSpecification(w=0.55), pd_spec=NMOSSpecification(w=0.55),
        pg_spec=NMOSSpecification(w=0.30),
        thin_layout=True, with_bulkconn=False, rows_between_bulkconn=16,
        bulkconn_min_height=1.14,
        layoutfab=sramlayoutfab, marker=cast(_prm.Auxiliary, sramprims["SRAM"]),
    ),
    lib=testlib, stdcellfab=stdcellfab, name_prefix="SP6T2",
)

# Bigger SRAM cell max w NMOS
sp6t3_fab = SPSRAMFactory(
    cell_spec=SP6TCellSpecification(
        pu_spec=PMOSSpecification(w=0.20), pd_spec=NMOSSpecification(w=0.90),
        pg_spec=NMOSSpecification(w=0.20),
        thin_layout=True, with_bulkconn=False, rows_between_bulkconn=16,
        bulkconn_min_height=1.14,
        layoutfab=sramlayoutfab, marker=cast(_prm.Auxiliary, sramprims["SRAM"]),
    ),
    lib=testlib, stdcellfab=stdcellfab, name_prefix="SP6T3",
)

spdice_fab = SPDICESRAMFactory(
    lib=testlib, stdcellfab=stdcellfab,
)

# some standard cells
buf2_cell = stdcellfab.buf(drive=2)
fill_cell = stdcellfab.fill(width=1)

pad = BondPad()
ioin = sg13g2_IOPadIn()
ioout = sg13g2_IOPadOut30mA()
ioana = sg13g2_IOPadAnalog()
iocorner = sg13g2_Corner()
iovss = sg13g2_IOPadVss()
iovdd = sg13g2_IOPadVdd()
ioiovss = sg13g2_IOPadIOVss()
ioiovdd = sg13g2_IOPadIOVdd()

iofill10um = sg13g2_Filler(width=10.0)
iofill20um = sg13g2_Filler(width=20.0)
iofill50um = sg13g2_Filler(width=50.0)

iofill100um = cast(sg13g2_Filler, _Cell(name="sg13g2_Filler20000"))
iofill100um._w = 20000
iofill100um_ckt = iofill100um.new_circuit()
iofill100um_c2l = iofill100um.new_circuit2layout()

d = iofill100um_c2l.add_instance(
    cell=iofill50um, inst_name="fill1", origin=_geo.origin, connections={},
)
d2 = iofill100um_c2l.add_instance(
    cell=iofill50um, inst_name="fill2", align=(
        _lay.C2LAbutOnLeft(prim=None, data=d),
        _lay.C2LAlignBottom(prim=None, data=d),
    ), connections={},
)
iofill100um_c2l.set_boundary(
    bnd=_geo.Rect(left=0.0, bottom=0.0, right=d2.right, top=d2.top), extra_layer=prbound,
)

# iodcio10um = sg13g2_DCIO(
#     iovss=iovss, iovdd=iovdd, ioiovss=ioiovss, ioiovdd=ioiovdd,
#     iofill=iofill10um, bondpad=pad,
# )
# iodcio20um = sg13g2_DCIO(
#     iovss=iovss, iovdd=iovdd, ioiovss=ioiovss, ioiovdd=ioiovdd,
#     iofill=iofill20um, bondpad=pad,
# )
iodcio50um = sg13g2_DCIO(
    iovss=iovss, iovdd=iovdd, ioiovss=ioiovss, ioiovdd=ioiovdd,
    iofill=iofill50um, bondpad=pad,
)
# iodcio100um = sg13g2_DCIO(
#     iovss=iovss, iovdd=iovdd, ioiovss=ioiovss, ioiovdd=ioiovdd,
#     iofill=iofill100um, bondpad=pad,
# )

testlib.cells += (
    pad, ioin, ioout, ioana, iocorner,
    iofill10um, iofill20um, iofill50um, iofill100um,
    iovss, iovdd, ioiovss, ioiovdd,
    # iodcio10um, iodcio20um, iodcio50um, iodcio100um,
    iodcio50um,
)

sp6t1frame_cell = sp6t1io_cell = None
if incl_sp6t1:
    # SRAM cell and layout generation
    print("Generating SP6T1 block")
    sp6t1_cell = sp6t1_fab.timingtestblock(
        words=512, word_size=32, we_size=4,
    )
    sp6t1_cell.layout

    sp6t1frame_cell = SPPadFrame(name="SP01", sp_cell=sp6t1_cell, bondpad=pad)
    sp6t1frame_cell.layout

    sp6t1io_cell = SPIOConn(
        name="sp6t1_io", sp_cell=sp6t1_cell, bondpad=pad,
        ioin=ioin, ioout=ioout, ioana=ioana, iofiller=iofill20um,
    )
    sp6t1io_cell.layout

    testlib.cells += (sp6t1frame_cell, sp6t1io_cell)

sp6t2frame_cell = sp6t2io_cell = None
if incl_sp6t2:
    print("Generating SP6T2 block")
    sp6t2_cell = sp6t2_fab.timingtestblock(
        words=512, word_size=32, we_size=4,
    )
    sp6t2_cell.layout

    sp6t2frame_cell = SPPadFrame(name="SP02", sp_cell=sp6t2_cell, bondpad=pad)
    sp6t2frame_cell.layout

    sp6t2io_cell = SPIOConn(
        name="sp6t2_io", sp_cell=sp6t2_cell, bondpad=pad,
        ioin=ioin, ioout=ioout, ioana=ioana, iofiller=iofill20um,
    )
    sp6t2io_cell.layout

    testlib.cells += (sp6t2frame_cell, sp6t2io_cell)

sp6t3frame_cell = sp6t3io_cell = None
if incl_sp6t3:
    print("Generating SP6T3 block")
    sp6t3_cell = sp6t3_fab.timingtestblock(
        words=512, word_size=32, we_size=4,
    )
    sp6t3_cell.layout

    sp6t3frame_cell = SPPadFrame(name="SP03", sp_cell=sp6t3_cell, bondpad=pad)
    sp6t3frame_cell.layout

    sp6t3io_cell = SPIOConn(
        name="sp6t3_io", sp_cell=sp6t3_cell, bondpad=pad,
        ioin=ioin, ioout=ioout, ioana=ioana, iofiller=iofill50um,
    )
    sp6t3io_cell.layout

    testlib.cells += (sp6t3frame_cell, sp6t3io_cell)

sp6ttmrframe_cell = sp6ttmrio_cell = None
if incl_sp6t_tmr:
    print("Generating TMRR block")
    sp6ttmr_cell = sp6t2_fab.timingtestblock(
        words=512, word_size=32, we_size=4, tmr_spec=True,
    )
    sp6ttmr_cell.layout

    sp6ttmrframe_cell = SPPadFrame(name="TMRR", sp_cell=sp6ttmr_cell, bondpad=pad)
    sp6ttmrframe_cell.layout

    sp6ttmrio_cell = SPIOConn(
        name="sp6ttmr_io", sp_cell=sp6ttmr_cell, bondpad=pad,
        ioin=ioin, ioout=ioout, ioana=ioana, iofiller=iofill50um,
    )
    sp6ttmrio_cell.layout

    testlib.cells += (sp6ttmrframe_cell, sp6ttmrio_cell)

spdice1frame_cell = spdice1io_cell = None
if incl_dice:
    print("Generating SPDICE block")
    spdice1_cell = spdice_fab.timingtestblock(
        words=512, word_size=32, we_size=4,
    )
    spdice1_cell.layout

    spdice1frame_cell = SPPadFrame(name="DICE", sp_cell=spdice1_cell, bondpad=pad)
    spdice1frame_cell.layout

    spdice1io_cell = SPIOConn(
        name="spdice_io", sp_cell=spdice1_cell, bondpad=pad,
        ioin=ioin, ioout=ioout, ioana=ioana, iofiller=iofill50um,
    )
    spdice1io_cell.layout

    testlib.cells += (spdice1frame_cell, spdice1io_cell)

spdicetmrframe_cell = spdicetmrio_cell = None
if incl_dice_tmr:
    print("Generating TMRD block")
    spdicetmr_cell = spdice_fab.timingtestblock(
        words=512, word_size=32, we_size=4, tmr_spec=True,
    )
    spdicetmr_cell.layout

    spdicetmrframe_cell = SPPadFrame(name="TMRD", sp_cell=spdicetmr_cell, bondpad=pad)
    spdicetmrframe_cell.layout

    spdicetmrio_cell = SPIOConn(
        name="spdicetmr_io", sp_cell=spdicetmr_cell, bondpad=pad,
        ioin=ioin, ioout=ioout, ioana=ioana, iofiller=iofill50um,
    )
    spdicetmrio_cell.layout

    testlib.cells += (spdicetmrframe_cell, spdicetmrio_cell)

print("SRAM block generation done")

# Outer dimension of the seal ring
chip_width = 4220.0
chip_height = 2900.0
bp2border_distance = 70.0
bp_width = pad.layout.boundary.width
ioring_width = 180.0

chip_bb = _geo.Rect(left=0.0, bottom=0.0, right=chip_width, top=chip_height)
ioring_bb = _geo.Rect.from_rect(rect=chip_bb, bias=-bp2border_distance)
ioring_innerbb = _geo.Rect.from_rect(rect=ioring_bb, bias=-(bp_width + ioring_width))

dcio_ds = []

top_fab = _fab.CellFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
    cell_class=_fab.FactoryCell,
)

# Top cell
top_cell = top_fab.new_cell(name="RadHardSRAMTest")
top_ckt = top_cell.new_circuit()

top_vss = top_ckt.new_net(name="vss", external=True)
top_vdd = top_ckt.new_net(name="vdd", external=True)
top_iovss = top_ckt.new_net(name="iovss", external=True)
top_iovdd = top_ckt.new_net(name="iovdd", external=True)

top_c2l = top_cell.new_circuit2layout()
top_c2l.set_boundary(bnd=chip_bb, recenter=None)

# place the corner cells
top_c2l.add_instance(
    cell=iocorner, inst_name="swcorner", align=(
        _lay.C2LFixRight(prim=None, value=ioring_innerbb.left),
        _lay.C2LFixTop(prim=None, value=ioring_innerbb.bottom),
    ), connections={},
)
top_c2l.add_instance(
    cell=iocorner, inst_name="secorner", rotation=_geo.Rotation.R90,
    align=(
        _lay.C2LFixLeft(prim=None, value=ioring_innerbb.right),
        _lay.C2LFixTop(prim=None, value=ioring_innerbb.bottom),
    ), connections={},
)
top_c2l.add_instance(
    cell=iocorner, inst_name="necorner", rotation=_geo.Rotation.R180,
    align=(
        _lay.C2LFixLeft(prim=None, value=ioring_innerbb.right),
        _lay.C2LFixBottom(prim=None, value=ioring_innerbb.top),
    ), connections={},
)
top_c2l.add_instance(
    cell=iocorner, inst_name="nwcorner", rotation=_geo.Rotation.R270,
    align=(
        _lay.C2LFixRight(prim=None, value=ioring_innerbb.left),
        _lay.C2LFixBottom(prim=None, value=ioring_innerbb.top),
    ), connections={},
)

#
# Place the SRAM blocks

if incl_sp6t1:
    # SP6T1 through IO
    assert sp6t1io_cell is not None

    sp6t1io_vdd_block = top_ckt.new_net(name="sp6t1_vdd_block_io", external=True)
    sp6t1io_clk = top_ckt.new_net(name="sp6t1_clk_io", external=True)
    sp6t1io_in_shift = top_ckt.new_net(name="sp6t1_in_shift_io", external=True)
    sp6t1io_in_latch = top_ckt.new_net(name="sp6t1_in_latch_io", external=True)
    sp6t1io_in_srin = top_ckt.new_net(name="sp6t1_in_srin_io", external=True)
    sp6t1io_in_srout = top_ckt.new_net(name="sp6t1_in_srout_io", external=True)
    sp6t1io_out_shift = top_ckt.new_net(name="sp6t1_out_shift_io", external=True)
    sp6t1io_out_latch = top_ckt.new_net(name="sp6t1_out_latch_io", external=True)
    sp6t1io_out_l2s = top_ckt.new_net(name="sp6t1_out_l2s_io", external=True)
    sp6t1io_out_srin = top_ckt.new_net(name="sp6t1_out_srin_io", external=True)
    sp6t1io_out_srout = top_ckt.new_net(name="sp6t1_out_srout_io", external=True)

    d = top_c2l.add_instance(
        cell=iodcio50um, inst_name="lldcio", rotation=_geo.Rotation.R270, align=(
            _lay.C2LFixLeft(prim=None, value=ioring_bb.left),
            _lay.C2LFixBottom(prim=None, value=ioring_innerbb.bottom),
        ), connections={
            "vss": top_vss, "vdd": top_vdd, "iovss": top_iovss, "iovdd": top_iovdd,
        },
    )
    dcio_ds.append(d)

    sp6t1io_d = top_c2l.add_instance(
        cell=sp6t1io_cell, inst_name="sp6t1_io",
        rotation=_geo.Rotation.R270,
        align=(
            _lay.C2LFixLeft(prim=None, value=ioring_bb.left),
            _lay.C2LAbutOnBottom(prim=None, data=d),
        ),
        connections={
            "vdd_block": sp6t1io_vdd_block,
            "clk": sp6t1io_clk,
            "in_shift": sp6t1io_in_shift,
            "in_latch": sp6t1io_in_latch,
            "in_srin": sp6t1io_in_srin,
            "in_srout": sp6t1io_in_srout,
            "out_shift": sp6t1io_out_shift,
            "out_latch": sp6t1io_out_latch,
            "out_l2s": sp6t1io_out_l2s,
            "out_srin": sp6t1io_out_srin,
            "out_srout": sp6t1io_out_srout,
        },
    )
    for net in (
        sp6t1io_vdd_block,
        sp6t1io_clk,
        sp6t1io_in_shift,
        sp6t1io_in_latch,
        sp6t1io_in_srin,
        sp6t1io_in_srout,
        sp6t1io_out_shift,
        sp6t1io_out_latch,
        sp6t1io_out_l2s,
        sp6t1io_out_srin,
        sp6t1io_out_srout,
    ):
        sp6t1io_d.promote_pin(prim=TopMetal2, net=net)

    d = top_c2l.add_instance(
        cell=iofill20um, inst_name="tlfill", rotation=_geo.Rotation.R270, align=(
            _lay.C2LFixRight(prim=None, value=ioring_innerbb.left),
            _lay.C2LAbutOnBottom(prim=None, data=sp6t1io_d),
        ), connections={},
    )

    d = top_c2l.add_instance(
        cell=iodcio50um, inst_name="tldcio", rotation=_geo.Rotation.R270, align=(
            _lay.C2LFixLeft(prim=None, value=ioring_bb.left),
            _lay.C2LAbutOnBottom(prim=None, data=d),
        ), connections={
            "vss": top_vss, "vdd": top_vdd, "iovss": top_iovss, "iovdd": top_iovdd,
        },
    )
    dcio_ds.append(d)

    # SP6T1 in padframe
    assert sp6t1frame_cell is not None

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

    sp6t1frame_d = top_c2l.add_instance(
        cell=sp6t1frame_cell, inst_name="sp6t1frame",
        origin=_geo.Point(x=800.0, y=700.0),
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

if incl_sp6t2:
    # SP6T2 through IO
    assert sp6t2io_cell is not None

    sp6t2io_vdd_block = top_ckt.new_net(name="sp6t2_vdd_block_io", external=True)
    sp6t2io_clk = top_ckt.new_net(name="sp6t2_clk_io", external=True)
    sp6t2io_in_shift = top_ckt.new_net(name="sp6t2_in_shift_io", external=True)
    sp6t2io_in_latch = top_ckt.new_net(name="sp6t2_in_latch_io", external=True)
    sp6t2io_in_srin = top_ckt.new_net(name="sp6t2_in_srin_io", external=True)
    sp6t2io_in_srout = top_ckt.new_net(name="sp6t2_in_srout_io", external=True)
    sp6t2io_out_shift = top_ckt.new_net(name="sp6t2_out_shift_io", external=True)
    sp6t2io_out_latch = top_ckt.new_net(name="sp6t2_out_latch_io", external=True)
    sp6t2io_out_l2s = top_ckt.new_net(name="sp6t2_out_l2s_io", external=True)
    sp6t2io_out_srin = top_ckt.new_net(name="sp6t2_out_srin_io", external=True)
    sp6t2io_out_srout = top_ckt.new_net(name="sp6t2_out_srout_io", external=True)

    d = top_c2l.add_instance(
        cell=iodcio50um, inst_name="lrdcio", rotation=_geo.Rotation.R90, align=(
            _lay.C2LFixRight(prim=None, value=ioring_bb.right),
            _lay.C2LFixBottom(prim=None, value=ioring_innerbb.bottom),
        ), connections={
            "vss": top_vss, "vdd": top_vdd, "iovss": top_iovss, "iovdd": top_iovdd,
        },
    )
    dcio_ds.append(d)

    sp6t2io_d = top_c2l.add_instance(
        cell=sp6t2io_cell, rotation=_geo.Rotation.R90, inst_name="sp6t2_io",
        align=(
            _lay.C2LFixRight(prim=None, value=ioring_bb.right),
            _lay.C2LAbutOnBottom(prim=None, data=d),
        ),
        connections={
            "vdd_block": sp6t2io_vdd_block,
            "clk": sp6t2io_clk,
            "in_shift": sp6t2io_in_shift,
            "in_latch": sp6t2io_in_latch,
            "in_srin": sp6t2io_in_srin,
            "in_srout": sp6t2io_in_srout,
            "out_shift": sp6t2io_out_shift,
            "out_latch": sp6t2io_out_latch,
            "out_l2s": sp6t2io_out_l2s,
            "out_srin": sp6t2io_out_srin,
            "out_srout": sp6t2io_out_srout,
        },
    )
    for net in (
        sp6t2io_vdd_block,
        sp6t2io_clk,
        sp6t2io_in_shift,
        sp6t2io_in_latch,
        sp6t2io_in_srin,
        sp6t2io_in_srout,
        sp6t2io_out_shift,
        sp6t2io_out_latch,
        sp6t2io_out_l2s,
        sp6t2io_out_srin,
        sp6t2io_out_srout,
    ):
        sp6t2io_d.promote_pin(prim=TopMetal2, net=net)

    d = top_c2l.add_instance(
        cell=iofill20um, inst_name="trfill", rotation=_geo.Rotation.R90, align=(
            _lay.C2LFixLeft(prim=None, value=ioring_innerbb.right),
            _lay.C2LAbutOnBottom(prim=None, data=sp6t2io_d),
        ), connections={},
    )

    d = top_c2l.add_instance(
        cell=iodcio50um, inst_name="trdcio", rotation=_geo.Rotation.R90, align=(
            _lay.C2LFixRight(prim=None, value=ioring_bb.right),
            _lay.C2LAbutOnBottom(prim=None, data=d),
        ), connections={
            "vss": top_vss, "vdd": top_vdd, "iovss": top_iovss, "iovdd": top_iovdd,
        },
    )
    dcio_ds.append(d)

    # SP6T2 in padframe
    assert sp6t2frame_cell is not None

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

    sp6t2frame_d = top_c2l.add_instance(
        cell=sp6t2frame_cell, inst_name="sp6t2frame",
        origin=_geo.Point(x=1260.0, y=700.0),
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

if incl_sp6t3:
    # SP6T3 through IO
    assert sp6t3io_cell is not None

    sp6t3io_vdd_block = top_ckt.new_net(name="sp6t3_vdd_block_io", external=True)
    sp6t3io_clk = top_ckt.new_net(name="sp6t3_clk_io", external=True)
    sp6t3io_in_shift = top_ckt.new_net(name="sp6t3_in_shift_io", external=True)
    sp6t3io_in_latch = top_ckt.new_net(name="sp6t3_in_latch_io", external=True)
    sp6t3io_in_srin = top_ckt.new_net(name="sp6t3_in_srin_io", external=True)
    sp6t3io_in_srout = top_ckt.new_net(name="sp6t3_in_srout_io", external=True)
    sp6t3io_out_shift = top_ckt.new_net(name="sp6t3_out_shift_io", external=True)
    sp6t3io_out_latch = top_ckt.new_net(name="sp6t3_out_latch_io", external=True)
    sp6t3io_out_l2s = top_ckt.new_net(name="sp6t3_out_l2s_io", external=True)
    sp6t3io_out_srin = top_ckt.new_net(name="sp6t3_out_srin_io", external=True)
    sp6t3io_out_srout = top_ckt.new_net(name="sp6t3_out_srout_io", external=True)

    sp6t3io_d = top_c2l.add_instance(
        cell=sp6t3io_cell, inst_name="sp6t3_io", align=(
            _lay.C2LFixLeft(prim=None, value=ioring_innerbb.left),
            _lay.C2LFixBottom(prim=None, value=(ioring_bb.bottom)),
        ),
        connections={
            "vdd_block": sp6t3io_vdd_block,
            "clk": sp6t3io_clk,
            "in_shift": sp6t3io_in_shift,
            "in_latch": sp6t3io_in_latch,
            "in_srin": sp6t3io_in_srin,
            "in_srout": sp6t3io_in_srout,
            "out_shift": sp6t3io_out_shift,
            "out_latch": sp6t3io_out_latch,
            "out_l2s": sp6t3io_out_l2s,
            "out_srin": sp6t3io_out_srin,
            "out_srout": sp6t3io_out_srout,
        },
    )
    for net in (
        sp6t3io_vdd_block,
        sp6t3io_clk,
        sp6t3io_in_shift,
        sp6t3io_in_latch,
        sp6t3io_in_srin,
        sp6t3io_in_srout,
        sp6t3io_out_shift,
        sp6t3io_out_latch,
        sp6t3io_out_l2s,
        sp6t3io_out_srin,
        sp6t3io_out_srout,
    ):
        sp6t3io_d.promote_pin(prim=TopMetal2, net=net)

    d = top_c2l.add_instance(
        cell=iofill20um, inst_name="botfill1", align=(
            _lay.C2LAbutOnLeft(prim=None, data=sp6t3io_d),
            _lay.C2LFixTop(prim=None, value=ioring_innerbb.bottom),
        ), connections={},
    )
    d = top_c2l.add_instance(
        cell=iofill100um, inst_name="botfill2", align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixTop(prim=None, value=ioring_innerbb.bottom),
        ), connections={},
    )

    d = top_c2l.add_instance(
        cell=iodcio50um, inst_name="botdcio", align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixBottom(prim=None, value=ioring_bb.bottom),
        ), connections={
            "vss": top_vss, "vdd": top_vdd, "iovss": top_iovss, "iovdd": top_iovdd,
        },
    )
    dcio_ds.append(d)

    d = top_c2l.add_instance(
        cell=iofill10um, inst_name="botfill3", align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixTop(prim=None, value=ioring_innerbb.bottom),
        ), connections={},
    )
    d = top_c2l.add_instance(
        cell=iofill100um, inst_name="botfill4", align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixTop(prim=None, value=ioring_innerbb.bottom),
        ), connections={},
    )

    # SP6T3 in padframe
    assert sp6t3frame_cell is not None

    sp6t3frame_vss = top_ckt.new_net(name="sp6t3_vss_frame", external=True)
    sp6t3frame_vdd_periph = top_ckt.new_net(name="sp6t3_vdd_periph_frame", external=True)
    sp6t3frame_vdd_block = top_ckt.new_net(name="sp6t3_vdd_block_frame", external=True)
    sp6t3frame_clk = top_ckt.new_net(name="sp6t3_clk_frame", external=True)
    sp6t3frame_in_shift = top_ckt.new_net(name="sp6t3_in_shift_frame", external=True)
    sp6t3frame_in_latch = top_ckt.new_net(name="sp6t3_in_latch_frame", external=True)
    sp6t3frame_in_srin = top_ckt.new_net(name="sp6t3_in_srin_frame", external=True)
    sp6t3frame_in_srout = top_ckt.new_net(name="sp6t3_in_srout_frame", external=True)
    sp6t3frame_out_shift = top_ckt.new_net(name="sp6t3_out_shift_frame", external=True)
    sp6t3frame_out_latch = top_ckt.new_net(name="sp6t3_out_latch_frame", external=True)
    sp6t3frame_out_l2s = top_ckt.new_net(name="sp6t3_out_l2s_frame", external=True)
    sp6t3frame_out_srin = top_ckt.new_net(name="sp6t3_out_srin_frame", external=True)
    sp6t3frame_out_srout = top_ckt.new_net(name="sp6t3_out_srout_frame", external=True)

    sp6t3frame_d = top_c2l.add_instance(
        cell=sp6t3frame_cell, inst_name="sp6t3frame",
        origin=_geo.Point(x=1720.0, y=700.0),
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

if incl_dice:
    # SPDICE through IO
    assert spdice1io_cell is not None

    spdice1io_vdd_block = top_ckt.new_net(name="spdice1_vdd_block_io", external=True)
    spdice1io_clk = top_ckt.new_net(name="spdice1_clk_io", external=True)
    spdice1io_in_shift = top_ckt.new_net(name="spdice1_in_shift_io", external=True)
    spdice1io_in_latch = top_ckt.new_net(name="spdice1_in_latch_io", external=True)
    spdice1io_in_srin = top_ckt.new_net(name="spdice1_in_srin_io", external=True)
    spdice1io_in_srout = top_ckt.new_net(name="spdice1_in_srout_io", external=True)
    spdice1io_out_shift = top_ckt.new_net(name="spdice1_out_shift_io", external=True)
    spdice1io_out_latch = top_ckt.new_net(name="spdice1_out_latch_io", external=True)
    spdice1io_out_l2s = top_ckt.new_net(name="spdice1_out_l2s_io", external=True)
    spdice1io_out_srin = top_ckt.new_net(name="spdice1_out_srin_io", external=True)
    spdice1io_out_srout = top_ckt.new_net(name="spdice1_out_srout_io", external=True)

    spdice1io_d = top_c2l.add_instance(
        cell=spdice1io_cell, inst_name="spdice1_io", rotation=_geo.Rotation.MX, align=(
            _lay.C2LFixLeft(prim=None, value=ioring_innerbb.left),
            _lay.C2LFixTop(prim=None, value=(ioring_bb.top)),
        ),
        connections={
            "vdd_block": spdice1io_vdd_block,
            "clk": spdice1io_clk,
            "in_shift": spdice1io_in_shift,
            "in_latch": spdice1io_in_latch,
            "in_srin": spdice1io_in_srin,
            "in_srout": spdice1io_in_srout,
            "out_shift": spdice1io_out_shift,
            "out_latch": spdice1io_out_latch,
            "out_l2s": spdice1io_out_l2s,
            "out_srin": spdice1io_out_srin,
            "out_srout": spdice1io_out_srout,
        },
    )
    for net in (
        spdice1io_vdd_block,
        spdice1io_clk,
        spdice1io_in_shift,
        spdice1io_in_latch,
        spdice1io_in_srin,
        spdice1io_in_srout,
        spdice1io_out_shift,
        spdice1io_out_latch,
        spdice1io_out_l2s,
        spdice1io_out_srin,
        spdice1io_out_srout,
    ):
        spdice1io_d.promote_pin(prim=TopMetal2, net=net)

    d = top_c2l.add_instance(
        cell=iofill20um, inst_name="topfill1", rotation=_geo.Rotation.MX, align=(
            _lay.C2LAbutOnLeft(prim=None, data=spdice1io_d),
            _lay.C2LFixBottom(prim=None, value=ioring_innerbb.top),
        ), connections={},
    )
    d = top_c2l.add_instance(
        cell=iofill100um, inst_name="topfill2", rotation=_geo.Rotation.MX, align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixBottom(prim=None, value=ioring_innerbb.top),
        ), connections={},
    )

    d = top_c2l.add_instance(
        cell=iodcio50um, inst_name="topdcio", rotation=_geo.Rotation.MX, align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixTop(prim=None, value=ioring_bb.top),
        ), connections={
            "vss": top_vss, "vdd": top_vdd, "iovss": top_iovss, "iovdd": top_iovdd,
        },
    )
    dcio_ds.append(d)

    d = top_c2l.add_instance(
        cell=iofill10um, inst_name="topfill3", rotation=_geo.Rotation.MX, align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixBottom(prim=None, value=ioring_innerbb.top),
        ), connections={},
    )
    d = top_c2l.add_instance(
        cell=iofill100um, inst_name="topfill4", rotation=_geo.Rotation.MX, align=(
            _lay.C2LAbutOnLeft(prim=None, data=d),
            _lay.C2LFixBottom(prim=None, value=ioring_innerbb.top),
        ), connections={},
    )

    # SPDICE in padframe
    assert spdice1frame_cell is not None

    spdice1_vdd = top_ckt.new_net(name="spdice1_vdd", external=True)
    spdice1_clk = top_ckt.new_net(name="spdice1_clk_int", external=False)
    spdice1_in_shift = top_ckt.new_net(name="spdice1_in_shift_int", external=False)
    spdice1_in_latch = top_ckt.new_net(name="spdice1_in_latch_int", external=False)
    spdice1_in_srout = top_ckt.new_net(name="spdice1_in_srout_int", external=False)
    spdice1_out_shift = top_ckt.new_net(name="spdice1_out_shift_int", external=False)
    spdice1_out_latch = top_ckt.new_net(name="spdice1_out_latch_int", external=False)
    spdice1_out_l2s = top_ckt.new_net(name="spdice1_out_l2s_int", external=False)
    spdice1_out_srout = top_ckt.new_net(name="spdice1_out_srout_int", external=False)

    spdice1frame_vss = top_ckt.new_net(name="spdice1_vss_frame", external=True)
    spdice1frame_vdd_periph = top_ckt.new_net(name="spdice1_vdd_periph_frame", external=True)
    spdice1frame_vdd_block = top_ckt.new_net(name="spdice1_vdd_block_frame", external=True)
    spdice1frame_clk = top_ckt.new_net(name="spdice1_clk_frame", external=True)
    spdice1frame_in_shift = top_ckt.new_net(name="spdice1_in_shift_frame", external=True)
    spdice1frame_in_latch = top_ckt.new_net(name="spdice1_in_latch_frame", external=True)
    spdice1frame_in_srin = top_ckt.new_net(name="spdice1_in_srin_frame", external=True)
    spdice1frame_in_srout = top_ckt.new_net(name="spdice1_in_srout_frame", external=True)
    spdice1frame_out_shift = top_ckt.new_net(name="spdice1_out_shift_frame", external=True)
    spdice1frame_out_latch = top_ckt.new_net(name="spdice1_out_latch_frame", external=True)
    spdice1frame_out_l2s = top_ckt.new_net(name="spdice1_out_l2s_frame", external=True)
    spdice1frame_out_srin = top_ckt.new_net(name="spdice1_out_srin_frame", external=True)
    spdice1frame_out_srout = top_ckt.new_net(name="spdice1_out_srout_frame", external=True)

    spdice1frame_d = top_c2l.add_instance(
        cell=spdice1frame_cell, inst_name="spdice1frame",
        origin=_geo.Point(x=2310.0, y=700.0),
        connections={
            "vss": spdice1frame_vss,
            "vdd_periph": spdice1frame_vdd_periph,
            "vdd_block": spdice1frame_vdd_block,
            "clk": spdice1frame_clk,
            "in_shift": spdice1frame_in_shift,
            "in_latch": spdice1frame_in_latch,
            "in_srin": spdice1frame_in_srin,
            "in_srout": spdice1frame_in_srout,
            "out_shift": spdice1frame_out_shift,
            "out_latch": spdice1frame_out_latch,
            "out_l2s": spdice1frame_out_l2s,
            "out_srin": spdice1frame_out_srin,
            "out_srout": spdice1frame_out_srout,
        },
    )
    for net in (
        spdice1frame_vss,
        spdice1frame_vdd_periph,
        spdice1frame_vdd_block,
        spdice1frame_clk,
        spdice1frame_in_shift,
        spdice1frame_in_latch,
        spdice1frame_in_srin,
        spdice1frame_in_srout,
        spdice1frame_out_shift,
        spdice1frame_out_latch,
        spdice1frame_out_l2s,
        spdice1frame_out_srin,
        spdice1frame_out_srout,
    ):
        spdice1frame_d.promote_pin(prim=TopMetal2, net=net)

if incl_sp6t_tmr:
    # SP6T TMR through IO
    assert sp6ttmrio_cell is not None

    sp6ttmrio_vdd_block = top_ckt.new_net(name="sp6ttmr_vdd_block_io", external=True)
    sp6ttmrio_clk = top_ckt.new_net(name="sp6ttmr_clk_io", external=True)
    sp6ttmrio_in_shift = top_ckt.new_net(name="sp6ttmr_in_shift_io", external=True)
    sp6ttmrio_in_latch = top_ckt.new_net(name="sp6ttmr_in_latch_io", external=True)
    sp6ttmrio_in_srin = top_ckt.new_net(name="sp6ttmr_in_srin_io", external=True)
    sp6ttmrio_in_srout = top_ckt.new_net(name="sp6ttmr_in_srout_io", external=True)
    sp6ttmrio_out_shift = top_ckt.new_net(name="sp6ttmr_out_shift_io", external=True)
    sp6ttmrio_out_latch = top_ckt.new_net(name="sp6ttmr_out_latch_io", external=True)
    sp6ttmrio_out_l2s = top_ckt.new_net(name="sp6ttmr_out_l2s_io", external=True)
    sp6ttmrio_out_srin = top_ckt.new_net(name="sp6ttmr_out_srin_io", external=True)
    sp6ttmrio_out_srout = top_ckt.new_net(name="sp6ttmr_out_srout_io", external=True)

    sp6ttmrio_d = top_c2l.add_instance(
        cell=sp6ttmrio_cell, inst_name="sp6ttmr_io", align=(
            _lay.C2LFixRight(prim=None, value=ioring_innerbb.right),
            _lay.C2LFixBottom(prim=None, value=(ioring_bb.bottom)),
        ),
        connections={
            "vdd_block": sp6ttmrio_vdd_block,
            "clk": sp6ttmrio_clk,
            "in_shift": sp6ttmrio_in_shift,
            "in_latch": sp6ttmrio_in_latch,
            "in_srin": sp6ttmrio_in_srin,
            "in_srout": sp6ttmrio_in_srout,
            "out_shift": sp6ttmrio_out_shift,
            "out_latch": sp6ttmrio_out_latch,
            "out_l2s": sp6ttmrio_out_l2s,
            "out_srin": sp6ttmrio_out_srin,
            "out_srout": sp6ttmrio_out_srout,
        },
    )
    for net in (
        sp6ttmrio_vdd_block,
        sp6ttmrio_clk,
        sp6ttmrio_in_shift,
        sp6ttmrio_in_latch,
        sp6ttmrio_in_srin,
        sp6ttmrio_in_srout,
        sp6ttmrio_out_shift,
        sp6ttmrio_out_latch,
        sp6ttmrio_out_l2s,
        sp6ttmrio_out_srin,
        sp6ttmrio_out_srout,
    ):
        sp6ttmrio_d.promote_pin(prim=TopMetal2, net=net)

    # SP6T TMR in padframe
    assert sp6ttmrframe_cell is not None

    sp6ttmrframe_vss = top_ckt.new_net(name="sp6ttmr_vss_frame", external=True)
    sp6ttmrframe_vdd_periph = top_ckt.new_net(name="sp6ttmr_vdd_periph_frame", external=True)
    sp6ttmrframe_vdd_block = top_ckt.new_net(name="sp6ttmr_vdd_block_frame", external=True)
    sp6ttmrframe_clk = top_ckt.new_net(name="sp6ttmr_clk_frame", external=True)
    sp6ttmrframe_in_shift = top_ckt.new_net(name="sp6ttmr_in_shift_frame", external=True)
    sp6ttmrframe_in_latch = top_ckt.new_net(name="sp6ttmr_in_latch_frame", external=True)
    sp6ttmrframe_in_srin = top_ckt.new_net(name="sp6ttmr_in_srin_frame", external=True)
    sp6ttmrframe_in_srout = top_ckt.new_net(name="sp6ttmr_in_srout_frame", external=True)
    sp6ttmrframe_out_shift = top_ckt.new_net(name="sp6ttmr_out_shift_frame", external=True)
    sp6ttmrframe_out_latch = top_ckt.new_net(name="sp6ttmr_out_latch_frame", external=True)
    sp6ttmrframe_out_l2s = top_ckt.new_net(name="sp6ttmr_out_l2s_frame", external=True)
    sp6ttmrframe_out_srin = top_ckt.new_net(name="sp6ttmr_out_srin_frame", external=True)
    sp6ttmrframe_out_srout = top_ckt.new_net(name="sp6ttmr_out_srout_frame", external=True)

    sp6ttmrframe_d = top_c2l.add_instance(
        cell=sp6ttmrframe_cell, inst_name="sp6ttmrframe",
        origin=_geo.Point(x=2830.0, y=700.0),
        connections={
            "vss": sp6ttmrframe_vss,
            "vdd_periph": sp6ttmrframe_vdd_periph,
            "vdd_block": sp6ttmrframe_vdd_block,
            "clk": sp6ttmrframe_clk,
            "in_shift": sp6ttmrframe_in_shift,
            "in_latch": sp6ttmrframe_in_latch,
            "in_srin": sp6ttmrframe_in_srin,
            "in_srout": sp6ttmrframe_in_srout,
            "out_shift": sp6ttmrframe_out_shift,
            "out_latch": sp6ttmrframe_out_latch,
            "out_l2s": sp6ttmrframe_out_l2s,
            "out_srin": sp6ttmrframe_out_srin,
            "out_srout": sp6ttmrframe_out_srout,
        },
    )
    for net in (
        sp6ttmrframe_vss,
        sp6ttmrframe_vdd_periph,
        sp6ttmrframe_vdd_block,
        sp6ttmrframe_clk,
        sp6ttmrframe_in_shift,
        sp6ttmrframe_in_latch,
        sp6ttmrframe_in_srin,
        sp6ttmrframe_in_srout,
        sp6ttmrframe_out_shift,
        sp6ttmrframe_out_latch,
        sp6ttmrframe_out_l2s,
        sp6ttmrframe_out_srin,
        sp6ttmrframe_out_srout,
    ):
        sp6ttmrframe_d.promote_pin(prim=TopMetal2, net=net)

if incl_dice_tmr:
    # DICE TMR through IO
    assert spdicetmrio_cell is not None

    spdicetmrio_vdd_block = top_ckt.new_net(name="spdicetmr_vdd_block_io", external=True)
    spdicetmrio_clk = top_ckt.new_net(name="spdicetmr_clk_io", external=True)
    spdicetmrio_in_shift = top_ckt.new_net(name="spdicetmr_in_shift_io", external=True)
    spdicetmrio_in_latch = top_ckt.new_net(name="spdicetmr_in_latch_io", external=True)
    spdicetmrio_in_srin = top_ckt.new_net(name="spdicetmr_in_srin_io", external=True)
    spdicetmrio_in_srout = top_ckt.new_net(name="spdicetmr_in_srout_io", external=True)
    spdicetmrio_out_shift = top_ckt.new_net(name="spdicetmr_out_shift_io", external=True)
    spdicetmrio_out_latch = top_ckt.new_net(name="spdicetmr_out_latch_io", external=True)
    spdicetmrio_out_l2s = top_ckt.new_net(name="spdicetmr_out_l2s_io", external=True)
    spdicetmrio_out_srin = top_ckt.new_net(name="spdicetmr_out_srin_io", external=True)
    spdicetmrio_out_srout = top_ckt.new_net(name="spdicetmr_out_srout_io", external=True)

    spdicetmrio_d = top_c2l.add_instance(
        cell=spdicetmrio_cell, inst_name="spdicetmr_io", rotation=_geo.Rotation.MX, align=(
            _lay.C2LFixRight(prim=None, value=ioring_innerbb.right),
            _lay.C2LFixTop(prim=None, value=(ioring_bb.top)),
        ),
        connections={
            "vdd_block": spdicetmrio_vdd_block,
            "clk": spdicetmrio_clk,
            "in_shift": spdicetmrio_in_shift,
            "in_latch": spdicetmrio_in_latch,
            "in_srin": spdicetmrio_in_srin,
            "in_srout": spdicetmrio_in_srout,
            "out_shift": spdicetmrio_out_shift,
            "out_latch": spdicetmrio_out_latch,
            "out_l2s": spdicetmrio_out_l2s,
            "out_srin": spdicetmrio_out_srin,
            "out_srout": spdicetmrio_out_srout,
        },
    )
    for net in (
        spdicetmrio_vdd_block,
        spdicetmrio_clk,
        spdicetmrio_in_shift,
        spdicetmrio_in_latch,
        spdicetmrio_in_srin,
        spdicetmrio_in_srout,
        spdicetmrio_out_shift,
        spdicetmrio_out_latch,
        spdicetmrio_out_l2s,
        spdicetmrio_out_srin,
        spdicetmrio_out_srout,
    ):
        spdicetmrio_d.promote_pin(prim=TopMetal2, net=net)

    # DICE TMR in padframe
    assert spdicetmrframe_cell is not None

    spdicetmrframe_vss = top_ckt.new_net(name="spdicetmr_vss_frame", external=True)
    spdicetmrframe_vdd_periph = top_ckt.new_net(name="spdicetmr_vdd_periph_frame", external=True)
    spdicetmrframe_vdd_block = top_ckt.new_net(name="spdicetmr_vdd_block_frame", external=True)
    spdicetmrframe_clk = top_ckt.new_net(name="spdicetmr_clk_frame", external=True)
    spdicetmrframe_in_shift = top_ckt.new_net(name="spdicetmr_in_shift_frame", external=True)
    spdicetmrframe_in_latch = top_ckt.new_net(name="spdicetmr_in_latch_frame", external=True)
    spdicetmrframe_in_srin = top_ckt.new_net(name="spdicetmr_in_srin_frame", external=True)
    spdicetmrframe_in_srout = top_ckt.new_net(name="spdicetmr_in_srout_frame", external=True)
    spdicetmrframe_out_shift = top_ckt.new_net(name="spdicetmr_out_shift_frame", external=True)
    spdicetmrframe_out_latch = top_ckt.new_net(name="spdicetmr_out_latch_frame", external=True)
    spdicetmrframe_out_l2s = top_ckt.new_net(name="spdicetmr_out_l2s_frame", external=True)
    spdicetmrframe_out_srin = top_ckt.new_net(name="spdicetmr_out_srin_frame", external=True)
    spdicetmrframe_out_srout = top_ckt.new_net(name="spdicetmr_out_srout_frame", external=True)

    spdicetmrframe_d = top_c2l.add_instance(
        cell=spdicetmrframe_cell, inst_name="spdicetmrframe",
        origin=_geo.Point(x=3420.0, y=700.0),
        connections={
            "vss": spdicetmrframe_vss,
            "vdd_periph": spdicetmrframe_vdd_periph,
            "vdd_block": spdicetmrframe_vdd_block,
            "clk": spdicetmrframe_clk,
            "in_shift": spdicetmrframe_in_shift,
            "in_latch": spdicetmrframe_in_latch,
            "in_srin": spdicetmrframe_in_srin,
            "in_srout": spdicetmrframe_in_srout,
            "out_shift": spdicetmrframe_out_shift,
            "out_latch": spdicetmrframe_out_latch,
            "out_l2s": spdicetmrframe_out_l2s,
            "out_srin": spdicetmrframe_out_srin,
            "out_srout": spdicetmrframe_out_srout,
        },
    )
    for net in (
        spdicetmrframe_vss,
        spdicetmrframe_vdd_periph,
        spdicetmrframe_vdd_block,
        spdicetmrframe_clk,
        spdicetmrframe_in_shift,
        spdicetmrframe_in_latch,
        spdicetmrframe_in_srin,
        spdicetmrframe_in_srout,
        spdicetmrframe_out_shift,
        spdicetmrframe_out_latch,
        spdicetmrframe_out_l2s,
        spdicetmrframe_out_srin,
        spdicetmrframe_out_srout,
    ):
        spdicetmrframe_d.promote_pin(prim=TopMetal2, net=net)

# Pins for DCIOs
for d in dcio_ds:
    d.promote_pin(prim=TopMetal2, net=top_vss)
    d.promote_pin(prim=TopMetal2, net=top_vdd)
    d.promote_pin(prim=TopMetal2, net=top_iovss)
    d.promote_pin(prim=TopMetal2, net=top_iovdd)

print("SRAM placed")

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

def add_ioring(kldb):
    top_cell = kldb.cell("RadHardSRAMTest")

    cell_names = tuple(cell.name for cell in kldb.each_cell())

    # Replace IO cells
    iodb = pya.Layout()
    iodb.read(str(pdk_dir.joinpath("libs.ref", "sg13g2_io", "gds", "sg13g2_io.gds")))

    for cell_name in (
        "sg13g2_IOPadIn", "sg13g2_IOPadOut30mA", "sg13g2_IOPadAnalog",
        "sg13g2_IOPadVss", "sg13g2_IOPadVdd", "sg13g2_IOPadIOVss", "sg13g2_IOPadIOVdd",
        "sg13g2_Corner",
        *(f"sg13g2_Filler{w}" for w in (200, 400, 1000, 2000, 4000, 10000)),
    ):
        if cell_name not in cell_names:
            continue
        cell = kldb.cell(cell_name)
        iocell = iodb.cell(cell_name)

        cell.copy_tree(iocell)

    # Add seal ring
    sealring_lib = CellAdder(
        libname="sealring", filename="sealring.gds.gz", target_layout=kldb,
    )
    sealring_idx = sealring_lib["sealring_top"]
    top_cell.insert(pya.CellInstArray(sealring_idx, pya.Trans(0, 0)))

    # Replace the IO cells
# test structures with labels
kldb = export2db(
    testlib, gds_layers=ihpsg13g2.gds_layers,
    add_metalwire_label=True, add_pin_label=True,
    textgds_layers=ihpsg13g2.textgds_layers,
)

add_ioring(kldb)

# write gds
kldb.write("RadHardSRAMTest_labels.oas", klsaveopt)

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

add_ioring(kldb)

# write gds
kldb.write("RadHardSRAMTest.oas", klsaveopt)

print("Design without labels exported")
