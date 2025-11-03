#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from textwrap import dedent

from pdkmaster.design import circuit as _ckt, library as _lbry
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, layoutfab, pyspicefab,
    IHPSG13G2SP6TFactory,
)

# In this test bench we verify functionality of the SRAM with the
# timing verification shift registers.

testlib = _lbry.Library(name="testlib", tech=tech)

sp6t_fab = IHPSG13G2SP6TFactory(
    lib=testlib, cktfab=cktfab, layoutfab=layoutfab,
)

sp6t1_cell = sp6t_fab.timingtestblock(
    address_groups=(3, 2, 2), word_size=8, we_size=1,
)

vdd = 1.3
clkfreq = 500e6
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
# vdd_periph
# vdd_block

tb.V("vss", "vss", "0", 0.0)

# ramp up vdd at beginning of the simulation
vdd_periph_data: list[tuple[float, float]] = [
    # (0.0, 0.0),
    # (4*ttrans, vdd),
    (0.0, vdd),
]
vdd_block_data: list[tuple[float, float]] = [
    # (0.0, 0.0),
    # (4*ttrans, vdd),
    (0.0, vdd),
]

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

in_srin_data: list[tuple[float, float]] = [(0.0, vdd)]
in_shift_data: list[tuple[float, float]] = [(0.0, 0.0)]
in_latch_data: list[tuple[float, float]] = [(0.0, 0.0)]

out_srin_data: list[tuple[float, float]] = [(0.0, 0.0)]
out_shift_data: list[tuple[float, float]] = [(0.0, 0.0)]
out_latch_data: list[tuple[float, float]] = [(0.0, 0.0)]
out_l2s_data: list[tuple[float, float]] = [(0.0, 0.0)]

# start after one clock period
t = clkperiod

# We have 16 bits in in shift register (a:7, d: 8, we: 1)
# We have 10 bits in out shift register (in_latch, out_latch, q: 8)
# but will only look at 8

# Write 0 in address 0
# Shift in 1 1 for we[0]
# in_srin is already 1
in_shift_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod
# Shift in 0 15 times for d and a
in_srin_data.extend((
    (t - 0.25*clkperiod, vdd),
    (t - 0.25*clkperiod + ttrans, 0.0),
))
for _ in range(15):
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

# Write 255 in adress 127
# shift in 1 16 times for we[0], d and a
in_srin_data.extend((
    (t - 0.25*clkperiod, 0.0),
    (t - 0.25*clkperiod + ttrans, vdd),
))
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

# Read from address 0, put 255 in d
# shift in 0 1 time for we[0]
in_srin_data.extend((
    (t - 0.25*clkperiod, vdd),
    (t - 0.25*clkperiod + ttrans, 0.0),
))
in_shift_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod
# shift in 1 8 times for d
in_srin_data.extend((
    (t - 0.25*clkperiod, 0.0),
    (t - 0.25*clkperiod + ttrans, vdd),
))
for _ in range(8):
    in_shift_data.extend((
        (t, 0.0),
        (t + ttrans, vdd),
        (t + 0.5*clkperiod, vdd),
        (t + 0.5*clkperiod + ttrans, 0.0),
    ))
    t += clkperiod
# shift in 0 7 times for a
in_srin_data.extend((
    (t - 0.25*clkperiod, vdd),
    (t - 0.25*clkperiod + ttrans, 0.0),
))
for _ in range(7):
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

# Read from address 127, put 0 in d
# shift in 0 9 time for we[0] and d
# in_srin is already 0
for _ in range(9):
    in_shift_data.extend((
        (t, 0.0),
        (t + ttrans, vdd),
        (t + 0.5*clkperiod, vdd),
        (t + 0.5*clkperiod + ttrans, 0.0),
    ))
    t += clkperiod
# shift in 1 7 times for a
in_srin_data.extend((
    (t - 0.25*clkperiod, 0.0),
    (t - 0.25*clkperiod + ttrans, vdd),
))
for _ in range(7):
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

# Latch outputs and shift them out
# latch data
out_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))

t += clkperiod
# do 10 times out_shift with l2s high for first shift
out_l2s_data.extend((
    (t - 0.5*clkperiod, 0.0),
    (t - 0.5*clkperiod + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
for _ in range(10):
    out_shift_data.extend((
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
    ("out_l2s", out_l2s_data),
    ("out_latch", out_latch_data),
    ("out_shift", out_shift_data),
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

with open(f"tb_sp128x8.spi", "w") as f:
    f.write(str(tb))

    f.write("\n* Node initialization\n")
    spec = {
        "SP6TCell": (("bit", "0.0"), ("bit_n", str(vdd))),
        "SP6TDec_dff_x1": (("_dff_s", "0.0"),),
        "dff_x1": (("_dff_s", "0.0"),),
        "SP6TColumn_32R8B4M": (
            *((f"bl[{n}]", str(vdd)) for n in range(32)),
            *((f"bl_n[{n}]", str(vdd)) for n in range(32)),
        )
    }
    write_init_nodes(f=f, spec=spec, ckt=sp6t1_cell.circuit, path="xtop")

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
        .save xtop.xblock.columnclk xtop.xblock.precharge_n xtop.xblock.we_en
        .save "xtop.xblock.wl[0]" "xtop.xblock.wl[31]"
        .save xtop.xblock.xrowperiph.wl_en
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][0]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][1]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][2]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][3]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][4]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][5]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][6]"
        .save "xtop.xblock.xrowperiph.xrowdec.pd[0][7]"
        .save "xtop.xblock.xrowperiph.xrowdec.page[0]"
        .save "xtop.xblock.xrowperiph.xrowdec.page[1]"
        .save "xtop.xblock.xrowperiph.xrowdec.page[2]"
        .save "xtop.xblock.xrowperiph.xrowdec.page[3]"
        .save "xtop.xasr.i_s[0]" "xtop.xasr.i_s[1]" "xtop.xasr.i_s[2]"
        .save "xtop.xasr.i_s[3]" "xtop.xasr.i_s[4]" "xtop.xasr.i_s[5]"
        .save "xtop.xasr.i_s[6]"
        .save "xtop.xdwesr[0].i_s[0]" "xtop.xdwesr[0].i_s[1]" "xtop.xdwesr[0].i_s[2]"
        .save "xtop.xdwesr[0].i_s[3]" "xtop.xdwesr[0].i_s[4]" "xtop.xdwesr[0].i_s[5]"
        .save "xtop.xdwesr[0].i_s[6]" "xtop.xdwesr[0].i_s[7]" "xtop.xdwesr[0].i_s[8]"
        .save "xtop.in_srconn[0]" "xtop.out_srconn[0]"
        .save "xtop.xqsr[0].o_s[0]" "xtop.xqsr[0].o_s[1]" "xtop.xqsr[0].o_s[2]"
        .save "xtop.xqsr[0].o_s[3]" "xtop.xqsr[0].o_s[4]" "xtop.xqsr[0].o_s[5]"
        .save "xtop.xqsr[0].o_s[6]"
        .save "xtop.xqsr[0].o_m[0]" "xtop.xqsr[0].o_m[1]" "xtop.xqsr[0].o_m[2]"
        .save "xtop.xqsr[0].o_m[3]" "xtop.xqsr[0].o_m[4]" "xtop.xqsr[0].o_m[5]"
        .save "xtop.xqsr[0].o_m[6]" "xtop.xqsr[0].o_m[7]"
        .save "xtop.xqsr[0].o_l[0]" "xtop.xqsr[0].o_l[1]" "xtop.xqsr[0].o_l[2]"
        .save "xtop.xqsr[0].o_l[3]" "xtop.xqsr[0].o_l[4]" "xtop.xqsr[0].o_l[5]"
        .save "xtop.xqsr[0].o_l[6]" "xtop.xqsr[0].o_l[7]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[0]" "xtop.xcolumnblock.xcolumn[0].bl_n[0]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[1]" "xtop.xcolumnblock.xcolumn[0].bl_n[1]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[2]" "xtop.xcolumnblock.xcolumn[0].bl_n[2]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[3]" "xtop.xcolumnblock.xcolumn[0].bl_n[3]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[4]" "xtop.xcolumnblock.xcolumn[0].bl_n[4]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[5]" "xtop.xcolumnblock.xcolumn[0].bl_n[5]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[6]" "xtop.xcolumnblock.xcolumn[0].bl_n[6]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[7]" "xtop.xcolumnblock.xcolumn[0].bl_n[7]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[8]" "xtop.xcolumnblock.xcolumn[0].bl_n[8]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[9]" "xtop.xcolumnblock.xcolumn[0].bl_n[9]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[10]" "xtop.xcolumnblock.xcolumn[0].bl_n[10]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[11]" "xtop.xcolumnblock.xcolumn[0].bl_n[11]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[12]" "xtop.xcolumnblock.xcolumn[0].bl_n[12]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[13]" "xtop.xcolumnblock.xcolumn[0].bl_n[13]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[14]" "xtop.xcolumnblock.xcolumn[0].bl_n[14]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[15]" "xtop.xcolumnblock.xcolumn[0].bl_n[15]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[16]" "xtop.xcolumnblock.xcolumn[0].bl_n[16]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[17]" "xtop.xcolumnblock.xcolumn[0].bl_n[17]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[18]" "xtop.xcolumnblock.xcolumn[0].bl_n[18]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[19]" "xtop.xcolumnblock.xcolumn[0].bl_n[19]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[20]" "xtop.xcolumnblock.xcolumn[0].bl_n[20]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[21]" "xtop.xcolumnblock.xcolumn[0].bl_n[21]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[22]" "xtop.xcolumnblock.xcolumn[0].bl_n[22]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[23]" "xtop.xcolumnblock.xcolumn[0].bl_n[23]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[24]" "xtop.xcolumnblock.xcolumn[0].bl_n[24]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[25]" "xtop.xcolumnblock.xcolumn[0].bl_n[25]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[26]" "xtop.xcolumnblock.xcolumn[0].bl_n[26]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[27]" "xtop.xcolumnblock.xcolumn[0].bl_n[27]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[28]" "xtop.xcolumnblock.xcolumn[0].bl_n[28]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[29]" "xtop.xcolumnblock.xcolumn[0].bl_n[29]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[30]" "xtop.xcolumnblock.xcolumn[0].bl_n[30]"
        .save "xtop.xcolumnblock.xcolumn[0].bl[31]" "xtop.xcolumnblock.xcolumn[0].bl_n[31]"
        .options klu method=gear
        * take signal rise times as timestep
        * don't save signals at start when they are settling after uic
        * take quarter of clock period as max time step
        .tran {ttrans:.6} {t:.6} {clkperiod/10:.6} {clkperiod/4:.6} uic
        .end
    """[1:]))
