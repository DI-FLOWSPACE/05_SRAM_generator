#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from textwrap import dedent

from pdkmaster.design import library as _lbry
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

tb.V("vdd_periph", "vdd_periph", "vss", vdd)
tb.V("vdd_block", "vdd_block", "vss", vdd)
tb.V("vss", "vss", "0", 0.0)

# in_shift
# in_latch
# in_srin
# in_srout

# out_shift
# out_latch
# out_l2s
# out_srin
# out_srout

# Just put cap on outputs
tb.C("in_srout", "in_srout", "vss", c_load)
tb.C("out_srout", "in_srout", "vss", c_load)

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
    ("clk", clk_data),
    ("in_srin", in_srin_data),
    ("in_shift", in_shift_data),
    ("in_latch", in_latch_data),
    ("out_srin", in_srin_data),
    ("out_shift", in_shift_data),
    ("out_latch", in_latch_data),
):
    if len(data) == 1:
        tb.V(sig, sig, "vss", data[0][1])
    else:
        tb.PieceWiseLinearVoltageSource(
            sig, sig, "vss", values=data,
        )

with open(f"tb_sp128x8.spi", "w") as f:
    f.write(str(tb))

    # f.write("\n* Node initialization\n")
    # spec = {
    #     "SP6TCCell": (("bit", "0.0"), ("bit_n", str(vdd))),
    #     "mem_dff_x1": (("_dff_s", "0.0"),),
    #     "SP6TCRowDecoderDriverPage_2PD8R": tuple((f"wl_n[{n}]", str(vdd)) for n in range(8)),
    #     "SP6TCColumn_64R8B4M": (
    #         *((f"bl[{n}]", str(vdd)) for n in range(32)),
    #         *((f"bl_n[{n}]", str(vdd)) for n in range(32)),
    #     )
    # }
    # write_init_nodes(f=f, spec=spec, ckt=dut.circuit, path="xtop")

    f.write(dedent(f"""
        .save all
        .options method=gear
        * .tran {ttrans/4:.6} {t:.6} uic
        .tran {ttrans/4:.6} {t:.6}
        .end
    """[1:]))
