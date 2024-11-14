#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""This is the script to generate the layout of the single cell test structures. This file
is planned to be submitted on Nov.'24 tape-out run of IHP SG13G2."""
from dataclasses import dataclass
from typing import List, Union, Any, cast

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster import design as _dsgn
from pdkmaster.design import library as _lbry, factory as _fab
from pdkmaster.io.klayout import merge, export2db

from c4m.flexmem import SP6TSpecification, SP6TFactory, DP8TSpecification, DP8TFactory

from c4m.pdk import ihpsg13g2
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab,
    sramtech, sramcktfab, sramlayoutfab,
    oldsramtech, oldsramcktfab, oldsramlayoutfab,
)
prims = tech.primitives
sramprims = sramtech.primitives
oldsramprims = oldsramtech.primitives

passiv = cast(_prm.PadOpening, prims["Passiv"])

import pya
pya: Any

from support import *
from oldsram import *


#
# Generate library with test structures

testlib = _lbry.Library(name="testlib", tech=tech)
sramtestlib = _lbry.Library(name="sramtestlib", tech=sramtech)
oldsramtestlib = _lbry.Library(name="oldsramtestlib", tech=oldsramtech)

pad = BondPad()
testlib.cells += pad

nmos = cast(_prm.MOSFET, prims["sg13g2_lv_nmos"])
pmos = cast(_prm.MOSFET, prims["sg13g2_lv_pmos"])
prbound = cast(_prm.Auxiliary, prims["prBoundary"])

sramnmos = cast(_prm.MOSFET, sramprims["sg13g2_lv_nmos"])
srampmos = cast(_prm.MOSFET, sramprims["sg13g2_lv_pmos"])
sramprbound = cast(_prm.Auxiliary, sramprims["prBoundary"])
sramsram = cast(_prm.Auxiliary, sramprims["SRAM"])

oldsramnmos = cast(_prm.MOSFET, oldsramprims["sg13g2_lv_nmos"])
oldsrampmos = cast(_prm.MOSFET, oldsramprims["sg13g2_lv_pmos"])
oldsramprbound = cast(_prm.Auxiliary, sramprims["prBoundary"])
oldsramsram = cast(_prm.Auxiliary, sramprims["SRAM"])

sp6t_teststructframes: List[SP6TTestStructFrame] = []
dp8t_teststructframes: List[DP8TTestStructFrame] = []

spvar = 0
dpvar = 0
def get_sp_texts():
    global spvar
    name = f"SP6TVar{spvar}"
    label = f"SP{spvar:02d}"
    spvar += 1
    print(f"Generating {name}")
    return (name, label)
def get_dp_texts():
    global dpvar
    name = f"DP8TVar{dpvar}"
    label = f"DP{dpvar:02d}"
    dpvar += 1
    print(f"Generating {name}")
    return (name, label)

@dataclass
class variation:
    pd_w: float
    pg_w: float
    pu_w: float

variations = (
    #         pd_w  pg_w  pu_w
    variation(0.30, 0.30, 0.30),
    variation(0.30, 0.30, 0.20),
    variation(0.30, 0.30, 0.15),
    variation(0.30, 0.20, 0.20),
    variation(0.30, 0.20, 0.15),
    variation(0.20, 0.20, 0.20),
    variation(0.20, 0.20, 0.15),
)

#
# Thin layout variation with regular design rules
for var in variations:
    pd_w = var.pd_w
    pg_w = var.pg_w
    pu_w = var.pu_w

    sp6t_name, sp6t_label = get_sp_texts()

    sp6t_spec = SP6TSpecification(
        name_prefix=sp6t_name, thin_layout=True,
        nmos=nmos, pmos=pmos,
        stdcelllib=ihpsg13g2.stdcelllib,
        pu_l=0.13, pu_w=pu_w, pd_l=0.13, pd_w=pd_w, pg_l=0.13, pg_w=pg_w,
        bulkconn_in_bitcell=False, cell_toppolyconn=True,
        precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        prbound=prbound,
        rows_between_bulkconn=16,
    )
    sp6t_fab = SP6TFactory(
        lib=testlib, cktfab=cktfab, layoutfab=layoutfab, spec=sp6t_spec,
    )

    sp6t_frame = PadFrame(label=sp6t_label, bondpad=pad)
    sp6t_tsframe = SP6TTestStructFrame(
        name=sp6t_name, padframe=sp6t_frame, fab=sp6t_fab, rows=16, columns=8,
    )
    # Generate the layout
    sp6t_tsframe.layout

    testlib.cells += (sp6t_frame, sp6t_tsframe)
    sp6t_teststructframes.append(sp6t_tsframe)

    dp8t_name, dp8t_label = get_dp_texts()

    dp8t_spec = DP8TSpecification(
        name_prefix=dp8t_name, thin_layout=True,
        nmos=nmos, pmos=pmos,
        stdcelllib=ihpsg13g2.stdcelllib,
        pu_l=0.13, pu_w=pu_w, pd_l=0.13, pd_w=pd_w, pg_l=0.13, pg_w=pg_w,
        bulkconn_in_bitcell=False,
        precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        prbound=prbound,
        rows_between_bulkconn=16,
    )
    dp8t_fab = DP8TFactory(
        lib=testlib, cktfab=cktfab, layoutfab=layoutfab, spec=dp8t_spec,
    )

    dp8t_frame = PadFrame(label=dp8t_label, bondpad=pad)
    dp8t_tsframe = DP8TTestStructFrame(
        name=dp8t_name, padframe=dp8t_frame, fab=dp8t_fab, rows=16, columns=8,
    )
    # Generate the layout
    dp8t_tsframe.layout

    testlib.cells += (dp8t_frame, dp8t_tsframe)
    dp8t_teststructframes.append(dp8t_tsframe)

#
# Thin layout variation with SRAM design rules
with_SRAM_layer = True
def add_sram_layer(fab: Union[SP6TFactory, DP8TFactory], sramlayer):
    if with_SRAM_layer:
        cells = (fab.bitcell(), fab.bitcell_connect_out(), fab.bulkconn())
        if isinstance(fab, DP8TFactory):
            cells += (
                fab.bitcell_sharedwl(shared_wl=1),
                fab.bitcell_sharedwl(shared_wl=2),
            )
        for cell in cells:
            layout = cell.layout
            bb = layout.bounds()
            layout.add_shape(shape=bb, layer=sramlayer, net=None)

for var in variations:
    pd_w = var.pd_w
    pg_w = var.pg_w
    pu_w = var.pu_w

    sp6t_name, sp6t_label = get_sp_texts()

    sp6t_spec = SP6TSpecification(
        name_prefix=sp6t_name, thin_layout=True,
        nmos=sramnmos, pmos=srampmos,
        stdcelllib=ihpsg13g2.stdcelllib,
        pu_l=0.13, pu_w=pu_w, pd_l=0.13, pd_w=pd_w, pg_l=0.13, pg_w=pg_w,
        bulkconn_in_bitcell=False, cell_toppolyconn=True,
        precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        prbound=sramprbound,
        rows_between_bulkconn=16,
    )
    sp6t_fab = SP6TFactory(
        lib=sramtestlib, cktfab=sramcktfab, layoutfab=sramlayoutfab, spec=sp6t_spec,
    )
    add_sram_layer(sp6t_fab, sramsram)

    cell = sp6t_fab.bitcell()
    sp6t_frame = PadFrame(label=sp6t_label, bondpad=pad)
    sp6t_tsframe = SP6TTestStructFrame(
        name=sp6t_name, padframe=sp6t_frame, fab=sp6t_fab, rows=16, columns=8,
    )
    # Generate the layout
    sp6t_tsframe.layout

    sramtestlib.cells += (sp6t_frame, sp6t_tsframe)
    sp6t_teststructframes.append(sp6t_tsframe)

    dp8t_name, dp8t_label = get_dp_texts()

    dp8t_spec = DP8TSpecification(
        name_prefix=dp8t_name, thin_layout=True,
        nmos=sramnmos, pmos=srampmos,
        stdcelllib=ihpsg13g2.stdcelllib,
        pu_l=0.13, pu_w=pu_w, pd_l=0.13, pd_w=pd_w, pg_l=0.13, pg_w=pg_w,
        bulkconn_in_bitcell=False,
        precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        prbound=sramprbound,
        rows_between_bulkconn=16,
    )
    dp8t_fab = DP8TFactory(
        lib=sramtestlib, cktfab=sramcktfab, layoutfab=sramlayoutfab, spec=dp8t_spec,
    )
    add_sram_layer(dp8t_fab, sramsram)

    dp8t_frame = PadFrame(label=dp8t_label, bondpad=pad)
    dp8t_tsframe = DP8TTestStructFrame(
        name=dp8t_name, padframe=dp8t_frame, fab=dp8t_fab, rows=16, columns=8,
    )
    # Generate the layout
    dp8t_tsframe.layout

    sramtestlib.cells += (dp8t_frame, dp8t_tsframe)
    dp8t_teststructframes.append(dp8t_tsframe)

#
# Thin layout variation with old SRAM design rules
for var in variations:
    pd_w = var.pd_w
    pg_w = var.pg_w
    pu_w = var.pu_w

    sp6t_name, sp6t_label = get_sp_texts()

    sp6t_spec = SP6TSpecification(
        name_prefix=sp6t_name, thin_layout=True,
        nmos=oldsramnmos, pmos=oldsrampmos,
        stdcelllib=ihpsg13g2.stdcelllib,
        pu_l=0.13, pu_w=pu_w, pd_l=0.13, pd_w=pd_w, pg_l=0.13, pg_w=pg_w,
        bulkconn_in_bitcell=False, cell_toppolyconn=True,
        precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        prbound=oldsramprbound,
        rows_between_bulkconn=16,
    )
    sp6t_fab = SP6TFactory(
        lib=oldsramtestlib, cktfab=oldsramcktfab, layoutfab=oldsramlayoutfab, spec=sp6t_spec,
    )
    add_sram_layer(sp6t_fab, oldsramsram)

    cell = sp6t_fab.bitcell()
    sp6t_frame = PadFrame(label=sp6t_label, bondpad=pad)
    sp6t_tsframe = SP6TTestStructFrame(
        name=sp6t_name, padframe=sp6t_frame, fab=sp6t_fab, rows=16, columns=8,
    )
    # Generate the layout
    sp6t_tsframe.layout

    oldsramtestlib.cells += (sp6t_frame, sp6t_tsframe)
    sp6t_teststructframes.append(sp6t_tsframe)

    dp8t_name, dp8t_label = get_dp_texts()

    dp8t_spec = DP8TSpecification(
        name_prefix=dp8t_name, thin_layout=True,
        nmos=oldsramnmos, pmos=oldsrampmos,
        stdcelllib=ihpsg13g2.stdcelllib,
        pu_l=0.13, pu_w=pu_w, pd_l=0.13, pd_w=pd_w, pg_l=0.13, pg_w=pg_w,
        bulkconn_in_bitcell=False,
        precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        prbound=oldsramprbound,
        rows_between_bulkconn=16,
    )
    dp8t_fab = DP8TFactory(
        lib=oldsramtestlib, cktfab=oldsramcktfab, layoutfab=oldsramlayoutfab, spec=dp8t_spec,
    )
    add_sram_layer(dp8t_fab, oldsramsram)

    dp8t_frame = PadFrame(label=dp8t_label, bondpad=pad)
    dp8t_tsframe = DP8TTestStructFrame(
        name=dp8t_name, padframe=dp8t_frame, fab=dp8t_fab, rows=16, columns=8,
    )
    # Generate the layout
    dp8t_tsframe.layout

    oldsramtestlib.cells += (dp8t_frame, dp8t_tsframe)
    dp8t_teststructframes.append(dp8t_tsframe)

#
# old cell
sp6t_name, sp6t_label = get_sp_texts()

sp6t_fab = OldSP6TFactory(lib=sramtestlib)

oldbitcell_bb = sp6t_fab.bitcell().layout.boundary
assert oldbitcell_bb is not None
oldbulkconn_bb = sp6t_fab.bulkconn().layout.boundary
assert oldbulkconn_bb is not None

sp6t_frame = PadFrame(label=sp6t_label, bondpad=pad)
sp6t_tsframe = SP6TTestStructFrame(
    name=sp6t_name, padframe=sp6t_frame, fab=sp6t_fab, rows=16, columns=8,
)

sramtestlib.cells += (sp6t_frame, sp6t_tsframe)
sp6t_teststructframes.append(sp6t_tsframe)

#
# Classic layout cell
sp6t_name, sp6t_label = get_sp_texts()

sp6t_spec = SP6TSpecification(
    name_prefix=sp6t_name, thin_layout=False,
    nmos=nmos, pmos=pmos,
    stdcelllib=ihpsg13g2.stdcelllib,
    pu_l=0.13, pu_w=0.30, pd_l=0.13, pd_w=0.30, pg_l=0.13, pg_w=0.30,
    bulkconn_in_bitcell=True, cell_toppolyconn=True,
    precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
    wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
    prbound=prbound,
)
sp6t_fab = SP6TFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab, spec=sp6t_spec,
)

sp6t_frame = PadFrame(label=sp6t_label, bondpad=pad)
sp6t_tsframe = SP6TTestStructFrame(
    name=sp6t_name, padframe=sp6t_frame, fab=sp6t_fab, rows=8, columns=16,
)

testlib.cells += (sp6t_frame, sp6t_tsframe)
sp6t_teststructframes.append(sp6t_tsframe)

# Top cell
top_fab = _fab.CellFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
    cell_class=_fab.FactoryCell,
)
top_cell = top_fab.new_cell(name="SingleCell_TestStructures")
top_ckt = top_cell.new_circuit()

top_vss = top_ckt.new_net(name="vss", external=True)

def connect_ports(*, name: str, inst: _dsgn.CellInstanceT):
    for port in inst.ports:
        if port.name == "vss":
            top_vss.childports += port
        else:
            top_ckt.new_net(
                name=f"{name}_{port.name}", external=True, childports=port,
            )

s = (
    "# Overview table of test structure variations\n"
    "\n"
    "| Struct | Type | w pull-down | w pull-up | w pass-gate | SRAM rules | bit cell area |\n"
    "|--------|------|------------|----------|------------|------------|--------------|\n"
)
for tsframe in (*sp6t_teststructframes, *dp8t_teststructframes):
    name = tsframe.name.lower()
    inst = top_ckt.instantiate(tsframe, name=name)
    connect_ports(name=name, inst=inst)

    fab = tsframe.fab
    lib = fab.lib
    spec = fab.spec

    label = tsframe.padframe.label
    type_ = (
        "Old SP6T" if isinstance(fab, OldSP6TFactory)
        else "SP6T" if isinstance(fab, SP6TFactory)
        else "DP8T"
    )
    if not spec.thin_layout:
        type_ += "Classic"
    pd_w = spec.pd_w
    pg_w = spec.pg_w
    pu_w = spec.pu_w
    rules = (
        "regular" if lib.name=="testlib"
        else "this" if (lib.name=="sramtestlib") and not isinstance(fab, OldSP6TFactory)
        else "old"
    )
    bb = fab.bitcell().layout.boundary
    assert bb is not None
    area = bb.area

    s += f"| {label} | {type_} | {pd_w:.02f}µm | {pu_w:.02f}µm | {pg_w:.02f}µm | {rules} | {area:.04f}µm² |\n"
s += (
    "\n"
    "Columns in the table:\n"
    "* Struct: label at top of bond pad frame\n"
    "* Type: SRAM type and layout variation, values:\n"
    "  * SP6T: single port cell, thin layout\n"
    "  * Old SP6T: single port cell of existing SRAM blocks\n"
    "  * SP6TClassic: single port cell, classic layout\n"
    "  * DP8T: dual port cell, thin layout\n"
    "* w pull-down, w pull-up, w pass-gate:\n"
    "  width of resp. the pull-down, pull-up and pass-gate transistor; for all transistors\n"
    "  the minimum length of 0.13µm has been used.\n"
    "* SRAM rules: which rules that have been used. values:\n"
    "  * regular: the regular rules without not using denser SRAM rules\n"
    "  * this: proposed rules for new layout\n"
    "  * old: rules used for cell in existing SRAM blocks\n"
    "* bitcell area: area of the bit cell"
)
with open("TestStructures_table.md", "w") as f:
    f.write(s)


frame_pitchx = 250.0
top_c2l = top_cell.new_circuit2layout()

def promote_ports(*, name: str, d: _dsgn.DeviceDataT):
    inst = cast(_dsgn.CellInstanceT, d.instance)
    for port in inst.ports:
        net_name = "vss" if port.name == "vss" else f"{name}_{port.name}"
        net = top_ckt.nets[net_name]
        for shape in d.filter_shapes(prim=passiv.pin, net=net, depth=1, split=True):
            top_c2l.add_wire(net=net, wire=passiv, shape=shape, pin=True)

for i, tsframe in enumerate(sp6t_teststructframes):
    name = tsframe.name.lower()
    d = top_c2l.instlayout_data[name]
    d.place(origin=_geo.Point(x=i*frame_pitchx, y=0.0))
    promote_ports(name=name, d=d)

for i, tsframe in enumerate(dp8t_teststructframes):
    name = tsframe.name.lower()
    d = top_c2l.instlayout_data[name]
    d.place(origin=_geo.Point(x=i*frame_pitchx, y=1300.0))
    promote_ports(name=name, d=d)

#
# merge shapes

# first be sure all layout were generated
for lib in (testlib, sramtestlib, oldsramtestlib):
    for cell in lib.cells:
        cell.layout
    merge(lib)

#
# post processing using klayout and export as gds
um = 1000

# test structures
kldb = export2db(
    testlib, gds_layers=ihpsg13g2.gds_layers,
    add_pin_label=True, textgds_layers=ihpsg13g2.textgds_layers,
)

# sealring
sealring_lib = CellAdder("sealring_lib", "sealring.gds.gz", kldb)
sealring_idx = sealring_lib["sealring_top"]

top_cell = kldb.cell("SingleCell_TestStructures")
top_cell.insert(pya.CellInstArray(sealring_idx, pya.Trans(-70*um, -70*um)))

# insert old SRAM cells in wrappers
oldcells_lib = CellAdder("oldcells_lib", "old_sram_cells.gds", kldb)

bitcell = kldb.cell("OldSP6TCell")
oldbitcell_idx = oldcells_lib["RM_IHPSG13_1P_BITKIT_CELL"]
bitcell.insert(pya.CellInstArray(
    oldbitcell_idx, pya.Trans(oldbitcell_bb.center.x*um, oldbitcell_bb.center.y*um),
))

bitcellco = kldb.cell("OldSP6TCellConnectOut")
oldbitcellnowl_idx = oldcells_lib["RM_IHPSG13_1P_BITKIT_CELL_NOWL"]
bitcellco.insert(pya.CellInstArray(
    oldbitcellnowl_idx, pya.Trans(oldbitcell_bb.center.x*um, oldbitcell_bb.center.y*um),
))

bulkconn = kldb.cell("OldSP6TBulkConn")
oldbulkconn_idx = oldcells_lib["RM_IHPSG13_1P_BITKIT_TAP"]
bulkconn.insert(pya.CellInstArray(
    oldbulkconn_idx, pya.Trans(oldbulkconn_bb.center.x*um, oldbulkconn_bb.center.y*um),
))


# write gds
kltech = pya.Technology.technology_by_name("C4M.IHPSG13G2")
klsaveopt = kltech.save_layout_options.dup()
klsaveopt.write_context_info = False
kldb.write("SingleCell_TestStructures.gds", klsaveopt)

#
# Write spice netlist
with open("SingleCell_TestStructures.spi", "w") as f:
    f.write(ihpsg13g2.netlistfab.export_library(lib=testlib, incl_dummysubcircuits=True))
