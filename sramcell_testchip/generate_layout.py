#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""This is the script to generate the layout of the single cell test structures. This file
is planned to be submitted on Nov.'24 tape-out run of IHP SG13G2."""
from typing import Any, cast
import os

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster import design as _dsgn
from pdkmaster.design import library as _lbry, factory as _fab
from pdkmaster.io.klayout import merge, export2db

from c4m.flexmem import SP6TSpecification, SP6TFactory, DP8TSpecification, DP8TFactory

from c4m.pdk import ihpsg13g2
prims = ihpsg13g2.tech.primitives

passiv = cast(_prm.PadOpening, prims["Passiv"])

import pya
pya: Any

from support import *


#
# Generate library with test structures

testlib = _lbry.Library(name="testlib", tech=ihpsg13g2.tech)

pad = BondPad()
testlib.cells += pad

nmos = cast(_prm.MOSFET, prims["sg13g2_lv_nmos"])
pmos = cast(_prm.MOSFET, prims["sg13g2_lv_pmos"])
prbound = cast(_prm.Auxiliary, prims["prBoundary"])

# Nominal variation
sp6tvar0_spec = SP6TSpecification(
    name_prefix="SP6TVar0", thin_layout=True,
    nmos=nmos, pmos=pmos,
    stdcelllib=ihpsg13g2.stdcelllib,
    pu_l=0.13, pu_w=0.30, pd_l=0.13, pd_w=0.30, pg_l=0.13, pg_w=0.30,
    bulkconn_in_bitcell=False, cell_toppolyconn=True,
    precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
    wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
    prbound=prbound,
    rows_between_bulkconn=16,
)
sp6tvar0_fab = SP6TFactory(
    lib=testlib, cktfab=ihpsg13g2.cktfab, layoutfab=ihpsg13g2.layoutfab, spec=sp6tvar0_spec,
)

sp6tvar0_frame = PadFrame(label="SP00", bondpad=pad)
sp6tvar0 = SP6TTestStructFrame(
    name="SP6TVar0", padframe=sp6tvar0_frame, sp6tfab=sp6tvar0_fab, rows=16, columns=8,
)
testlib.cells += (sp6tvar0_frame, sp6tvar0)

dp8tvar0_spec = DP8TSpecification(
    name_prefix="DP8TVar0", thin_layout=True,
    nmos=nmos, pmos=pmos,
    stdcelllib=ihpsg13g2.stdcelllib,
    pu_l=0.13, pu_w=0.30, pd_l=0.13, pd_w=0.30, pg_l=0.13, pg_w=0.30,
    bulkconn_in_bitcell=False,
    precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
    wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
    prbound=prbound,
    rows_between_bulkconn=16,
)
dp8tvar0_fab = DP8TFactory(
    lib=testlib, cktfab=ihpsg13g2.cktfab, layoutfab=ihpsg13g2.layoutfab, spec=dp8tvar0_spec,
)

dp8tvar0_frame = PadFrame(label="DP00", bondpad=pad)
dp8tvar0 = DP8TTestStructFrame(
    name="DP8TVar0", padframe=dp8tvar0_frame, dp8tfab=dp8tvar0_fab, rows=16, columns=8,
)
testlib.cells += (dp8tvar0_frame, dp8tvar0)

# Classic layout cell
sp6tvar1_spec = SP6TSpecification(
    name_prefix="SP6TVar1", thin_layout=False,
    nmos=nmos, pmos=pmos,
    stdcelllib=ihpsg13g2.stdcelllib,
    pu_l=0.13, pu_w=0.30, pd_l=0.13, pd_w=0.30, pg_l=0.13, pg_w=0.30,
    bulkconn_in_bitcell=True, cell_toppolyconn=True,
    precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
    wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
    prbound=prbound,
)
sp6tvar1_fab = SP6TFactory(
    lib=testlib, cktfab=ihpsg13g2.cktfab, layoutfab=ihpsg13g2.layoutfab, spec=sp6tvar1_spec,
)

sp6tvar1_frame = PadFrame(label="SP01", bondpad=pad)
sp6tvar1 = SP6TTestStructFrame(
    name="SP6TVar1", padframe=sp6tvar1_frame, sp6tfab=sp6tvar1_fab, rows=8, columns=16,
)
testlib.cells += (sp6tvar1_frame, sp6tvar1)

# Top cell
top_fab = _fab.CellFactory(
    lib=testlib, cktfab=ihpsg13g2.cktfab, layoutfab=ihpsg13g2.layoutfab,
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

inst = top_ckt.instantiate(sp6tvar0, name="sp6tvar0")
connect_ports(name="sp6tvar0", inst=inst)

inst = top_ckt.instantiate(dp8tvar0, name="dp8tvar0")
connect_ports(name="dp8tvar0", inst=inst)

inst = top_ckt.instantiate(sp6tvar1, name="sp6tvar1")
connect_ports(name="sp6tvar1", inst=inst)

frame_pitchx = 250.0
top_c2l = top_cell.new_circuit2layout()

def promote_ports(*, name: str, d: _dsgn.DeviceDataT):
    inst = cast(_dsgn.CellInstanceT, d.instance)
    for port in inst.ports:
        net_name = "vss" if port.name == "vss" else f"{name}_{port.name}"
        net = top_ckt.nets[net_name]
        for shape in d.filter_shapes(prim=passiv.pin, net=net, depth=1, split=True):
            top_c2l.add_wire(net=net, wire=passiv, shape=shape, pin=True)

d = top_c2l.instlayout_data["sp6tvar0"]
d.place(origin=_geo.origin)
promote_ports(name="sp6tvar0", d=d)

d = top_c2l.instlayout_data["dp8tvar0"]
d.place(origin=_geo.Point(x=frame_pitchx, y=0.0))
promote_ports(name="dp8tvar0", d=d)

d = top_c2l.instlayout_data["sp6tvar1"]
d.place(origin=_geo.Point(x=2*frame_pitchx, y=0.0))
promote_ports(name="sp6tvar1", d=d)

#
# merge shapes

# first be sure all layout were generated
for cell in testlib.cells:
    cell.layout
merge(testlib)

#
# Write the file using klayout

kltech = pya.Technology.technology_by_name("C4M.IHPSG13G2")
klsaveopt = kltech.save_layout_options.dup()
klsaveopt.write_context_info = False

kldb = export2db(
    testlib, gds_layers=ihpsg13g2.gds_layers,
    add_pin_label=True, textgds_layers=ihpsg13g2.textgds_layers,
)
kldb.write("SingleCell_TestStructures.gds", klsaveopt)
os.system("ls -l SingleCell_TestStructures.gds")

#
# Write spice netlist
with open("SingleCell_TestStructures.spi", "w") as f:
    f.write(ihpsg13g2.netlistfab.export_circuits(circuits=top_ckt, add_subcircuits=True))
os.system("ls -l SingleCell_TestStructures.spi")
