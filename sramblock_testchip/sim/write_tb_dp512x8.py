#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from textwrap import dedent

from pdkmaster.design import circuit as _ckt, library as _lbry
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab, pyspicefab,
    DPSRAMFactory,
)

# For the bigger block we test the block directly to avoid having
# to simulate the shifting in/out of the registers

testlib = _lbry.Library(name="testlib", tech=tech)

dp8t_fab = DPSRAMFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
)

dp8t1_cell = dp8t_fab.block(
    address_groups=(3, 4, 2), word_size=8, we_size=1,
)

vdd = 1.3
clkfreq = 100e6
clkperiod = 1/clkfreq
ttrans = 0.2e-9
tsetup = clkperiod/4

c_load = 10e-15
r_supply = 0.1

tb = pyspicefab.new_pyspicecircuit(
    corner="lvmos_tt", top=dp8t1_cell.circuit, title="Top block test simulation",
)

### Circuits supply signals
#
# vss
# vdd

tb.V("vss", "vss", "0", 0.0)

# ramp up vdd at beginning of the simulation
vdd_data: list[tuple[float, float]] = [
    (0.0, vdd),
]

### Circuit outputs
# Just put cap on outputs q
for n in range(32):
    sig = f"q1[{n}]"
    tb.C(sig, sig, "0", c_load)

    sig = f"q2[{n}]"
    tb.C(sig, sig, "0", c_load)

### Circuit inputs
#
# clk
#
# a
# d
# we

clk_data: list[tuple[float, float]] = [(0.0, 0.0)]

# Use same input for all the bits of each of a, d of each port
# and we for all
a1_data: list[tuple[float, float]] = [(0.0, 0.0)]
d1_data: list[tuple[float, float]] = [(0.0, vdd)]
a2_data: list[tuple[float, float]] = [(0.0, vdd)]
d2_data: list[tuple[float, float]] = [(0.0, 0.0)]
we_data: list[tuple[float, float]] = [(0.0, vdd)]

# start after one clock period
t = clkperiod

# Write $FFFF in address 0 on port 1
# Write 0 in address 511 on port 2
# clk the SRAM; inputs are inialized in the right state
clk_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# Read from 511 on port 1, from 0 on port 2
# set all of a1 to 1
a1_data.extend((
    (t - 0.25*clkperiod, 0.0),
    (t - 0.25*clkperiod + ttrans, vdd),
))
# set all of a2 to 0
a2_data.extend((
    (t - 0.25*clkperiod, vdd),
    (t - 0.25*clkperiod + ttrans, 0.0),
))
# keep same d1/d2
# set all of we to 0
we_data.extend((
    (t - 0.25*clkperiod, vdd),
    (t - 0.25*clkperiod + ttrans, 0.0),
))
# clk the SRAM
clk_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

for sig, data in (
    # supply
    ("vdd", vdd_data),
    # inputs
    ("clk1", clk_data),
    ("clk2", clk_data),
    *(
        (f"a1[{n}]", a1_data)
        for n in range(9)
    ),
    *(
        (f"a2[{n}]", a2_data)
        for n in range(9)
    ),
    *(
        (f"d1[{n}]", d1_data)
        for n in range(32)
    ),
    *(
        (f"d2[{n}]", d2_data)
        for n in range(32)
    ),
    *(
        (f"we1[{n}]", we_data)
        for n in range(4)
    ),
    *(
        (f"we2[{n}]", we_data)
        for n in range(4)
    ),
):
    sig_i = sig + "_i"
    if len(data) == 1:
        tb.V(sig, sig_i, "0", data[0][1])
    else:
        tb.PieceWiseLinearVoltageSource(
            sig, sig_i, "0", values=data,
        )
    tb.R(sig, sig_i, sig, r_supply)

def write_init_nodes(*,
    f, spec: dict[str, tuple[tuple[str, str], ...]], ckt: _ckt.CircuitT, path: str,
):
    for inst in ckt.instances:
        if isinstance(inst, _ckt.CellInstanceT):
            cell = inst.cell
            if cell.name in spec:
                node_vs = spec[cell.name]
                for node, v in node_vs:
                    f.write(f".ic v({path}.x{inst.name}.{node})={v}\n")
            write_init_nodes(f=f, spec=spec, ckt=cell.circuit, path=f"{path}.x{inst.name}")

with open(f"tb_dp512x8.spi", "w") as f:
    f.write(str(tb))

    f.write("\n* Node initialization\n")
    spec = {
        "DP8TCell": (("bit", "0.0"), ("bit_n", str(vdd))),
        "DP8TDec_dff_x1": (("_dff_s", "0.0"),),
        "dff_x1": (("_dff_s", "0.0"),),
        "DP8TColumn_128R8B4M": (
            *((f"bl1[{n}]", str(vdd)) for n in range(32)),
            *((f"bl1_n[{n}]", str(vdd)) for n in range(32)),
            *((f"bl2[{n}]", str(vdd)) for n in range(32)),
            *((f"bl2_n[{n}]", str(vdd)) for n in range(32)),
        )
    }
    write_init_nodes(f=f, spec=spec, ckt=dp8t1_cell.circuit, path="xtop")

    f.write(dedent(f"""
        .save vss vdd
        .save clk1 clk2
        .save "a1[0]" "a1[1]" "a1[2]" "a1[3]" "a1[4]" "a1[5]" "a1[6]" "a1[7]" "a1[8]"
        .save "d1[0]" "d1[1]" "d1[2]" "d1[3]" "d1[4]" "d1[5]" "d1[6]" "d1[7]"
        .save "q1[0]" "q1[1]" "q1[2]" "q1[3]" "q1[4]" "q1[5]" "q1[6]" "q1[7]"
        .save "we1[0]"
        .save "a2[0]" "a2[1]" "a2[2]" "a2[3]" "a2[4]" "a2[5]" "a2[6]" "a2[7]" "a2[8]"
        .save "d2[0]" "d2[1]" "d2[2]" "d2[3]" "d2[4]" "d2[5]" "d2[6]" "d2[7]"
        .save "q2[0]" "q2[1]" "q2[2]" "q2[3]" "q2[4]" "q2[5]" "q2[6]" "q2[7]"
        .save "we2[0]"
        .save "xtop.mux1[0]" "xtop.mux1[1]"
        .save "xtop.mux1[2]" "xtop.mux1[3]"
        .save xtop.columnclk1 xtop.precharge1_n xtop.we_en1
        .save "xtop.wl1[0]" "xtop.wl1[127]"
        .save "xtop.mux2[0]" "xtop.mux2[1]"
        .save "xtop.mux2[2]" "xtop.mux2[3]"
        .save xtop.columnclk2 xtop.precharge2_n xtop.we_en2
        .save "xtop.wl2[0]" "xtop.wl2[127]"
        .save xtop.xrowperiph1.wl_en
        .save "xtop.xrowperiph1.xrowdec.pd[0][0]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][1]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][2]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][3]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][4]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][5]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][6]"
        .save "xtop.xrowperiph1.xrowdec.pd[0][7]"
        .save "xtop.xrowperiph1.xrowdec.page[0]"
        .save "xtop.xrowperiph1.xrowdec.page[1]"
        .save "xtop.xrowperiph1.xrowdec.page[2]"
        .save "xtop.xrowperiph1.xrowdec.page[3]"
        .save "xtop.xrowperiph1.xrowdec.page[4]"
        .save "xtop.xrowperiph1.xrowdec.page[5]"
        .save "xtop.xrowperiph1.xrowdec.page[6]"
        .save "xtop.xrowperiph1.xrowdec.page[7]"
        .save "xtop.xrowperiph1.xrowdec.page[8]"
        .save "xtop.xrowperiph1.xrowdec.page[9]"
        .save "xtop.xrowperiph1.xrowdec.page[10]"
        .save "xtop.xrowperiph1.xrowdec.page[11]"
        .save "xtop.xrowperiph1.xrowdec.page[12]"
        .save "xtop.xrowperiph1.xrowdec.page[13]"
        .save "xtop.xrowperiph1.xrowdec.page[14]"
        .save "xtop.xrowperiph1.xrowdec.page[15]"
        .save xtop.xrowperiph2.wl_en
        .save "xtop.xrowperiph2.xrowdec.pd[0][0]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][1]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][2]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][3]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][4]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][5]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][6]"
        .save "xtop.xrowperiph2.xrowdec.pd[0][7]"
        .save "xtop.xrowperiph2.xrowdec.page[0]"
        .save "xtop.xrowperiph2.xrowdec.page[1]"
        .save "xtop.xrowperiph2.xrowdec.page[2]"
        .save "xtop.xrowperiph2.xrowdec.page[3]"
        .save "xtop.xrowperiph2.xrowdec.page[4]"
        .save "xtop.xrowperiph2.xrowdec.page[5]"
        .save "xtop.xrowperiph2.xrowdec.page[6]"
        .save "xtop.xrowperiph2.xrowdec.page[7]"
        .save "xtop.xrowperiph2.xrowdec.page[8]"
        .save "xtop.xrowperiph2.xrowdec.page[9]"
        .save "xtop.xrowperiph2.xrowdec.page[10]"
        .save "xtop.xrowperiph2.xrowdec.page[11]"
        .save "xtop.xrowperiph2.xrowdec.page[12]"
        .save "xtop.xrowperiph2.xrowdec.page[13]"
        .save "xtop.xrowperiph2.xrowdec.page[14]"
        .save "xtop.xrowperiph2.xrowdec.page[15]"
        .save "xtop.xcolumnblock.xcolumn[0].bl1[0]" "xtop.xcolumnblock.xcolumn[0].bl1_n[0]"
        .save "xtop.xcolumnblock.xcolumn[0].bl1[3]" "xtop.xcolumnblock.xcolumn[0].bl1_n[3]"
        .save "xtop.xcolumnblock.xcolumn[0].bl2[0]" "xtop.xcolumnblock.xcolumn[0].bl2_n[0]"
        .save "xtop.xcolumnblock.xcolumn[0].bl2[3]" "xtop.xcolumnblock.xcolumn[0].bl2_n[3]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.muxbl[0]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.muxbl_n[0]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.xrw[0].bl_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.xrw[0].bln_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.muxbl[0]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.muxbl_n[0]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.xrw[0].bl_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.xrw[0].bln_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].bl1[28]" "xtop.xcolumnblock.xcolumn[3].bl1_n[28]"
        .save "xtop.xcolumnblock.xcolumn[0].bl1[31]" "xtop.xcolumnblock.xcolumn[3].bl1_n[31]"
        .save "xtop.xcolumnblock.xcolumn[0].bl2[28]" "xtop.xcolumnblock.xcolumn[3].bl2_n[28]"
        .save "xtop.xcolumnblock.xcolumn[0].bl2[31]" "xtop.xcolumnblock.xcolumn[3].bl2_n[31]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.muxbl[7]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.muxbl_n[7]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.xrw[7].bl_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph1.xrw[7].bln_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.muxbl[7]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.muxbl_n[7]"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.xrw[7].bl_pd_g"
        .save "xtop.xcolumnblock.xcolumn[0].xperiph2.xrw[7].bln_pd_g"
        .save xtop.xcolumnblock.xcolumn[0].xarray.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.bit
        .save xtop.xcolumnblock.xcolumn[0].xarray.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.xinst0x0.bit_n
        .save xtop.xcolumnblock.xcolumn[0].xarray.xinst1x0.xinst1x0.xinst1x0.xinst0x1.xinst0x1.xinst1x0.xinst0x1.xinst1x0.xinst0x1.xinst1x0.xinst0x1.xinst1x0.bit
        .save xtop.xcolumnblock.xcolumn[0].xarray.xinst1x0.xinst1x0.xinst1x0.xinst0x1.xinst0x1.xinst1x0.xinst0x1.xinst1x0.xinst0x1.xinst1x0.xinst0x1.xinst1x0.bit_n
        .options klu method=gear
        * take signal rise times as timestep
        * take quarter of clock period as max time step
        .tran {ttrans:.6} {t:.6} 0.0 {clkperiod/4:.6} uic
        .end
    """[1:]))
