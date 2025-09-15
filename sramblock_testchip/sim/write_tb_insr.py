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

sr_cell = sp6t_fab.timinginshiftreg(size=2, msbfirst=True)

vdd = 1.3
clkfreq = 50e6
clkperiod = 1/clkfreq
ttrans = 1e-9
tsetup = clkperiod/4

c_load = 10e-15

tb = pyspicefab.new_pyspicecircuit(
    corner="lvmos_tt", top=sr_cell.circuit, title="Top block test simulation",
)

tb.V("vdd", "vdd", "vss", vdd)
tb.V("vss", "vss", "0", 0.0)

# sr_in
# sr_out
# sr_shift
# sr_latch

# Just put cap on outputs
for sig in (
    *(f"i[{n}]" for n in range(2)),
    "sr_out",
):
    tb.C(sig, sig, "vss", c_load)

sr_in_data: list[tuple[float, float]] = [(0.0, 0.0)]
sr_shift_data: list[tuple[float, float]] = [(0.0, 0.0)]
sr_latch_data: list[tuple[float, float]] = [(0.0, 0.0)]

# start after one clock period
t = clkperiod

# We have 16 bits in shift register (a:7, d: 8, we: 1)
# So shift in_shift 16 times
for _ in range(2):
    sr_shift_data.extend((
        (t, 0.0),
        (t + ttrans, vdd),
        (t + 0.5*clkperiod, vdd),
        (t + 0.5*clkperiod + ttrans, 0.0),
    ))
    t += clkperiod

# latch data
sr_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# set sr_in to high
sr_in_data.extend((
    (t - tsetup, 0.0),
    (t - tsetup + ttrans, vdd),
))

# shift once
sr_shift_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# latch data
sr_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# shift once
sr_shift_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# latch data
sr_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# shift once
sr_shift_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# latch data
sr_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

for sig, data in (
    ("sr_in", sr_in_data),
    ("sr_shift", sr_shift_data),
    ("sr_latch", sr_latch_data),
):
    if len(data) == 1:
        tb.V(sig, sig, "vss", data[0][1])
    else:
        tb.PieceWiseLinearVoltageSource(
            sig, sig, "vss", values=data,
        )

with open(f"tb_insr.spi", "w") as f:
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
        * .save all
        * .options method=gear
        * .tran {ttrans/4:.6} {t:.6} uic
        .tran {ttrans/4:.6} {t:.6}
        .end
    """[1:]))
