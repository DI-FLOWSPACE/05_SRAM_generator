#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from textwrap import dedent

from pdkmaster.design import circuit as _ckt, library as _lbry
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab, pyspicefab,
    IHPSG13G2SP6TFactory,
)

# For the bigger block we test the block directly to avoid having
# to simulate the shifting in/out of the registers

testlib = _lbry.Library(name="testlib", tech=tech)

sp6t_fab = IHPSG13G2SP6TFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
)

sp6t1_cell = sp6t_fab.block(
    address_groups=(3, 4, 2), word_size=32, we_size=4,
)

vdd = 1.3
clkfreq = 200e6
clkperiod = 1/clkfreq
ttrans = 0.2e-9
tsetup = clkperiod/4

c_load = 10e-15
r_supply = 0.1

tb = pyspicefab.new_pyspicecircuit(
    corner="lvmos_tt", top=sp6t1_cell.circuit, title="Top block test simulation",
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
    sig = f"q[{n}]"
    tb.C(sig, sig, "0", c_load)

### Circuit inputs
#
# clk
#
# a
# d
# we

clk_data: list[tuple[float, float]] = [(0.0, 0.0)]

# Use same input for all the bits of each of a, d, we
a_data: list[tuple[float, float]] = [(0.0, 0.0)]
d_data: list[tuple[float, float]] = [(0.0, 0.0)]
we_data: list[tuple[float, float]] = [(0.0, vdd)]

# start after one clock period
t = clkperiod

# Write 0 in address 0
# inputs are already in the right state, just do a clock cycle
clk_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# Write 0 in address 255
# set all of a to 1
a_data.extend((
    (t - 0.25*clkperiod, 0.0),
    (t - 0.25*clkperiod + ttrans, vdd),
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
    ("clk", clk_data),
    *(
        (f"a[{n}]", a_data)
        for n in range(9)
    ),
    *(
        (f"d[{n}]", d_data)
        for n in range(32)
    ),
    *(
        (f"we[{n}]", we_data)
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

with open(f"tb_sp512x32.spi", "w") as f:
    f.write(str(tb))

    f.write("\n* Node initialization\n")
    spec = {
        "SP6TCell": (("bit", "0.0"), ("bit_n", str(vdd))),
        "SP6TDec_dff_x1": (("_dff_s", "0.0"),),
        "dff_x1": (("_dff_s", "0.0"),),
        "SP6TColumn_128R8B4M": (
            *((f"bl[{n}]", str(vdd)) for n in range(32)),
            *((f"bl_n[{n}]", str(vdd)) for n in range(32)),
        )
    }
    write_init_nodes(f=f, spec=spec, ckt=sp6t1_cell.circuit, path="xtop")

    f.write(dedent(f"""
        .save vss vdd
        .save clk
        .save "a[0]" "a[1]" "a[2]" "a[3]" "a[4]" "a[5]" "a[6]" "a[7]" "a[8]"
        .save "d[0]" "d[1]" "d[2]" "d[3]" "d[4]" "d[5]" "d[6]" "d[7]"
        .save "d[8]" "d[9]" "d[10]" "d[11]" "d[12]" "d[13]" "d[14]" "d[15]"
        .save "d[16]" "d[17]" "d[18]" "d[19]" "d[20]" "d[21]" "d[22]" "d[23]"
        .save "d[24]" "d[25]" "d[26]" "d[27]" "d[28]" "d[29]" "d[30]" "d[31]"
        .save "q[0]" "q[1]" "q[2]" "q[3]" "q[4]" "q[5]" "q[6]" "q[7]"
        .save "q[8]" "q[9]" "q[10]" "q[11]" "q[12]" "q[13]" "q[14]" "q[15]"
        .save "q[16]" "q[17]" "q[18]" "q[19]" "q[20]" "q[21]" "q[22]" "q[23]"
        .save "q[24]" "q[25]" "q[26]" "q[27]" "q[28]" "q[29]" "q[30]" "q[31]"
        .save "we[0]" "we[1]" "we[2]" "we[3]"
        .save "xtop.mux[0]" "xtop.mux[1]"
        .save "xtop.mux[2]" "xtop.mux[3]"
        .save xtop.columnclk xtop.precharge_n xtop.we_en
        .save "xtop.wl[0]" "xtop.wl[127]"
        .save xtop.xrowperiph.wl_en
        .save "xtop.xrowperiph.xrowdec.pd[0][0]"
        .save "xtop.xrowperiph.xrowdec.pd[0][1]"
        .save "xtop.xrowperiph.xrowdec.pd[0][2]"
        .save "xtop.xrowperiph.xrowdec.pd[0][3]"
        .save "xtop.xrowperiph.xrowdec.pd[0][4]"
        .save "xtop.xrowperiph.xrowdec.pd[0][5]"
        .save "xtop.xrowperiph.xrowdec.pd[0][6]"
        .save "xtop.xrowperiph.xrowdec.pd[0][7]"
        .save "xtop.xrowperiph.xrowdec.page[0]"
        .save "xtop.xrowperiph.xrowdec.page[1]"
        .save "xtop.xrowperiph.xrowdec.page[2]"
        .save "xtop.xrowperiph.xrowdec.page[3]"
        .save "xtop.xrowperiph.xrowdec.page[4]"
        .save "xtop.xrowperiph.xrowdec.page[5]"
        .save "xtop.xrowperiph.xrowdec.page[6]"
        .save "xtop.xrowperiph.xrowdec.page[7]"
        .save "xtop.xrowperiph.xrowdec.page[8]"
        .save "xtop.xrowperiph.xrowdec.page[9]"
        .save "xtop.xrowperiph.xrowdec.page[10]"
        .save "xtop.xrowperiph.xrowdec.page[11]"
        .save "xtop.xrowperiph.xrowdec.page[12]"
        .save "xtop.xrowperiph.xrowdec.page[13]"
        .save "xtop.xrowperiph.xrowdec.page[14]"
        .save "xtop.xrowperiph.xrowdec.page[15]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[0]" "xtop.xcolumnblock.xcolumn[0].bl_n[0]"
        .save "xtop.xcolumnblock.xcolumn[3].bl[31]" "xtop.xcolumnblock.xcolumn[3].bl_n[31]"
        .options klu method=gear
        * take signal rise times as timestep
        * don't save signals at start when they are settling after uic
        * take quarter of clock period as max time step
        .tran {ttrans:.6} {t:.6} {clkperiod/10:.6} {clkperiod/4:.6} uic
        .end
    """[1:]))
