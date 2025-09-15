#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from textwrap import dedent

from pdkmaster.design import circuit as _ckt, library as _lbry
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab, pyspicefab,
    IHPSG13G2SP6TFactory,
)


testlib = _lbry.Library(name="testlib", tech=tech)

sp6t_fab = IHPSG13G2SP6TFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
)

sp6t1_cell = sp6t_fab.timingtestblock(
    address_groups=(3, 2, 2), word_size=8, we_size=1,
)

vdd = 1.3
clkfreq = 20e6
clkperiod = 1/clkfreq
ttrans = 1e-9
tsetup = clkperiod/4

c_load = 10e-15

tb = pyspicefab.new_pyspicecircuit(
    corner="lvmos_tt", top=sp6t1_cell.circuit, title="Top block test simulation",
)

### Circuits supply signals
#
# vss
# vdd_periph
# vdd_block

tb.V("vss", "vss", "0", 0.0)

# ramp up vdd at beginning of the simulation
vdd_periph_data: list[tuple[float, float]] = [
    (0.0, 0.0),
    (4*ttrans, vdd),
]
vdd_block_data: list[tuple[float, float]] = [
    (0.0, 0.0),
    (4*ttrans, vdd),
]

# tb.V("vdd_periph", "vdd_periph", "0", vdd)
# tb.V("vdd_block", "vdd_block", "0", vdd)

### Circuit outputs
# Just put cap on outputs in_srout and out_srout
tb.C("in_srout", "in_srout", "0", c_load)
tb.C("out_srout", "out_srout", "0", c_load)

### Circuit inputs
#
# clk
#
# in_shift
# in_latch
# in_srin
# in_srout
#
# out_shift
# out_latch
# out_l2s
# out_srin
# out_srout

clk_data: list[tuple[float, float]] = [(0.0, 0.0)]

in_srin_data: list[tuple[float, float]] = [(0.0, 0.0)]
in_shift_data: list[tuple[float, float]] = [(0.0, 0.0)]
in_latch_data: list[tuple[float, float]] = [(0.0, 0.0)]

out_srin_data: list[tuple[float, float]] = [(0.0, 0.0)]
out_shift_data: list[tuple[float, float]] = [(0.0, 0.0)]
out_latch_data: list[tuple[float, float]] = [(0.0, 0.0)]
out_l2s_data: list[tuple[float, float]] = [(0.0, 0.0)]

# start after one clock period
t = clkperiod

# We have 16 bits in shift register (a:7, d: 8, we: 1)
# So shift in_shift 16 times
for _ in range(16):
    in_shift_data.extend((
        (t, 0.0),
        (t + ttrans, vdd),
        (t + 0.5*clkperiod, vdd),
        (t + 0.5*clkperiod + ttrans, 0.0),
    ))
    t += clkperiod

# latch data
in_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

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
    ("vdd_periph", vdd_periph_data),
    ("vdd_block", vdd_block_data),
    # inputs
    ("clk", clk_data),
    ("in_srin", in_srin_data),
    ("in_shift", in_shift_data),
    ("in_latch", in_latch_data),
    ("out_srin", in_srin_data),
    ("out_shift", in_shift_data),
    ("out_latch", in_latch_data),
):
    if len(data) == 1:
        tb.V(sig, sig, "0", data[0][1])
    else:
        tb.PieceWiseLinearVoltageSource(
            sig, sig, "0", values=data,
        )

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

with open(f"tb_sp128x8.spi", "w") as f:
    f.write(str(tb))

    # f.write("\n* Node initialization\n")
    # spec = {
    #     "SP6TCell": (("bit", "0.0"), ("bit_n", str(vdd))),
    #     "SP6TDec_dff_x1": (("_dff_s", "0.0"),),
    #     # "SP6TCRowDecoderDriverPage_2PD8R": tuple((f"wl_n[{n}]", str(vdd)) for n in range(8)),
    #     "SP6TColumn_32R8B4M": (
    #         *((f"bl[{n}]", str(vdd)) for n in range(32)),
    #         *((f"bl_n[{n}]", str(vdd)) for n in range(32)),
    #     )
    # }
    # write_init_nodes(f=f, spec=spec, ckt=sp6t1_cell.circuit, path="xtop")

    f.write(dedent(f"""
        * .save all
        .save vss vdd_block vdd_periph
        .save clk
        .save in_shift in_latch in_srin in_srout
        .save out_shift out_latch out_l2s out_srin out_srout
        .save "xtop.a[0]" "xtop.a[1]" "xtop.a[2]" "xtop.a[3]"
        .save "xtop.a[4]" "xtop.a[5]" "xtop.a[6]"
        .save "xtop.d[0]" "xtop.d[1]" "xtop.d[2]" "xtop.d[3]"
        .save "xtop.d[4]" "xtop.d[5]" "xtop.d[6]" "xtop.d[7]"
        .save "xtop.q[0]" "xtop.q[1]" "xtop.q[2]" "xtop.q[3]"
        .save "xtop.q[4]" "xtop.q[5]" "xtop.q[6]" "xtop.q[7]"
        .save "xtop.we[0]"
        .save "xtop.xblock.mux[0]" "xtop.xblock.mux[1]"
        .save "xtop.xblock.mux[2]" "xtop.xblock.mux[3]"
        .save "xtop.xblock.wl[0]" "xtop.xblock.wl[31]"
        .save "xtop.xasr.i_s[0]" "xtop.xasr.i_s[1]" "xtop.xasr.i_s[2]"
        .save "xtop.xasr.i_s[3]" "xtop.xasr.i_s[4]" "xtop.xasr.i_s[5]"
        .save "xtop.xasr.i_s[6]"
        .save "xtop.in_srconn[0]"
        .options klu method=gear
        * .options method=gear
        * .tran {ttrans/4:.6} {t:.6} uic
        .tran {ttrans/4:.6} {t:.6}
        .end
    """[1:]))
