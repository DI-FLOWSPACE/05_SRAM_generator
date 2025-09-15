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

sr_cell = sp6t_fab.timingoutshiftreg(size=4, msbfirst=False)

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
# l2s
# sr_shift
# sr_latch

# 1011 on o
for n in range(4):
    sig = f"o[{n}]"
    tb.V(sig, sig, "vss", 0.0 if n == 1 else vdd)
# Just put cap on outputs
tb.C("sr_out", "sr_out", "vss", c_load)

sr_in_data: list[tuple[float, float]] = [(0.0, 0.0)]
l2s_data: list[tuple[float, float]] = [(0.0, 0.0)]
sr_shift_data: list[tuple[float, float]] = [(0.0, 0.0)]
sr_latch_data: list[tuple[float, float]] = [(0.0, 0.0)]

# start after one clock period
t = clkperiod

# set l2s to high
l2s_data.extend((
    (t - tsetup, 0.0),
    (t - tsetup + ttrans, vdd),
))
# latch data
sr_latch_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
t += clkperiod

# shift into shift register
sr_shift_data.extend((
    (t, 0.0),
    (t + ttrans, vdd),
    (t + 0.5*clkperiod, vdd),
    (t + 0.5*clkperiod + ttrans, 0.0),
))
# set l2s to low
l2s_data.extend((
    (t + tsetup, vdd),
    (t + tsetup + ttrans, 0.0),
))
t += clkperiod

# Shift out the data
for _ in range(4):
    sr_shift_data.extend((
        (t, 0.0),
        (t + ttrans, vdd),
        (t + 0.5*clkperiod, vdd),
        (t + 0.5*clkperiod + ttrans, 0.0),
    ))
    t += clkperiod

# Generate the sources
for sig, data in (
    ("sr_in", sr_in_data),
    ("l2s", l2s_data),
    ("sr_shift", sr_shift_data),
    ("sr_latch", sr_latch_data),
):
    if len(data) == 1:
        tb.V(sig, sig, "vss", data[0][1])
    else:
        tb.PieceWiseLinearVoltageSource(
            sig, sig, "vss", values=data,
        )

with open(f"tb_outsr.spi", "w") as f:
    f.write(str(tb))

    f.write(dedent(f"""
        * .save all
        * .options method=gear
        * .tran {ttrans/4:.6} {t:.6} uic
        .tran {ttrans/4:.6} {t:.6}
        .end
    """[1:]))

