#!/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from textwrap import dedent
from itertools import product, chain
from typing import Iterable, Any, cast

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import circuit as _ckt, library as _lbry, factory as _fab
from pdkmaster.io.klayout import merge, export2db

from c4m.flexmem import (
    NMOSSpecification, PMOSSpecification, PrechargeSpecification, RWSpecification,
    WLDriverSpecification, ColMuxSpecification, DecoderSpecification,
)
from c4m.pdk.ihpsg13g2 import (
    tech, cktfab, netlistfab, layoutfab, gds_layers, textgds_layers,
    CellFactory, StdCellFactory, SPSRAMFactory,
    spicecorners, prims_spiceparams,
)

import pya
pya: Any

prims = tech.primitives
m2 = cast(_prm.MetalWire, prims["Metal2"])
m3 = cast(_prm.MetalWire, prims["Metal3"])

structlib = _lbry.Library(name="PerfStructures", tech=tech)

cellfab = CellFactory(lib=structlib)
sp6tfab = SPSRAMFactory(
    lib=structlib, cktfab=cktfab, layoutfab=layoutfab,
)


def init_nodes(*,
    spec: dict[str, tuple[tuple[str, str], ...]], ckt: _ckt.CircuitT, path: str,
    ic: bool=True,
) -> Iterable[str]:
    for inst in ckt.instances:
        if isinstance(inst, _ckt.CellInstanceT):
            cell = inst.cell
            if cell.name in spec:
                node_vs = spec[cell.name]
                for node, v in node_vs:
                    yield f".{'ic' if ic else 'nodeset'} v({path}.x{inst.name}.{node})={v}"
            yield from init_nodes(
                spec=spec, ckt=cell.circuit,
                path=f"{path + '.' if path else ''}x{inst.name}", ic=ic,
            )


###
print("Generating bit arrays")
###
def array_conn(sub_cell: _fab.FactoryCell):
    print(f"- {sub_cell.name}")

    cell = cellfab.new_cell(name=sub_cell.name + "_conn")
    ckt = cell.new_circuit()
    inst = ckt.instantiate(sub_cell, name="array")

    for port in inst.ports:
        ckt.new_net(name=port.name, external=True, childports=port)

    c2l = cell.new_circuit2layout()
    inst_d = c2l.instlayout_data[inst]
    inst_d.place(origin=_geo.origin)
    for net in ckt.nets:
        if net.name.startswith("wl"):
            bb = inst_d.bounds(prim=m3, pin=True, net=net)
            h = bb.height
            shape = _geo.Rect.from_rect(
                rect=bb, right=bb.left, left=(bb.left - h),
            )
            c2l.new_wire(net=net, wire=m3, pin=True, shape=shape)
        elif net.name.startswith("bl"):
            bb = inst_d.bounds(prim=m2, pin=True, net=net)
            w = bb.width
            shape = _geo.Rect.from_rect(
                rect=bb, bottom=bb.top, top=(bb.top + w),
            )
            c2l.new_wire(net=net, wire=m2, pin=True, shape=shape)
        else:
            assert net.name in ("vss", "vdd")
            inst_d.promote_pin(prim=m3, net=net, to_pin=True, allow_multi=True)

    return cell

bitarray_columnss = tuple(2**n for n in range(4, 10 + 1))
bitarray_rowss = tuple(2**n for n in range(4, 10 + 1))
bitarray_cols = tuple(
    array_conn(sp6tfab.bitarray(rows=4, columns=columns, outer_bulkconn=True))
    for columns in bitarray_columnss
)
bitarray_rowss = tuple(2**n for n in range(4, 10 + 1))
bitarray_rows = tuple(
    array_conn(sp6tfab.bitarray(rows=2**p, columns=4, outer_bulkconn=True))
    for p in range(4, (10 + 1))
)


###
print("Generating word line drivers")
###
wldrivers = tuple(
    sp6tfab.wordlinedriver(spec=WLDriverSpecification(
        nmos_spec=NMOSSpecification(w=(2**n)*0.25),
        pmos_spec=PMOSSpecification(w=2*(2**n)*0.25),
    ))
    for n in range(1, 5)
)
for wldriver in wldrivers:
    wldriver.layout


###
print("Generating clock generators")
###
nonovlclocks = tuple(
    sp6tfab.nonoverlapclock(spec=ClockGenSpecification(
        stages=stages, in_1row=True,
        prechargen_drive=3, decodeclk_drive=1, columnclk_drive=1, wlen_drive=4, ween_drive=1
    ))
    for stages in range(4, 13, 2)
)
for cell in nonovlclocks:
    cell.layout


###
print("Generating column periphery")
###
precharge_cells = tuple(
    sp6tfab.precharge(spec=PrechargeSpecification(w=w)) for w in (0.30, 0.50, 0.75, 1.00)
)
rw_spec = RWSpecification(writepd_spec=NMOSSpecification(w=1.90), senseamp_write_1row=True)

colmux_spec = ColMuxSpecification(nmos_spec=NMOSSpecification(w=3.50), columns=4, single_row=True)
colmux_cell = sp6tfab.colmux(spec=colmux_spec)
columnperiphs_4cm = tuple(
    sp6tfab.columnperiphery(
        bits=2, precharge_cell=precharge_cell, colmux_cell=colmux_cell,
        readwrite_cell=sp6tfab.readwrite(colmux_cell=colmux_cell, spec=rw_spec)
    )
    for precharge_cell in precharge_cells
)

colmux_spec = ColMuxSpecification(nmos_spec=NMOSSpecification(w=3.50), columns=8, single_row=True)
colmux_cell = sp6tfab.colmux(spec=colmux_spec)
columnperiphs_8cm = tuple(
    sp6tfab.columnperiphery(
        bits=1, precharge_cell=precharge_cell, colmux_cell=colmux_cell,
        readwrite_cell=sp6tfab.readwrite(colmux_cell=colmux_cell, spec=rw_spec)
    )
    for precharge_cell in precharge_cells
)

for columnperiph in chain(columnperiphs_4cm, columnperiphs_8cm):
    columnperiph.layout


###
print("Generating column decoders")
###
columndecoders = (
    sp6tfab.coldecoder(spec=DecoderSpecification(address_groups=(2,), rows=2)),
)
for columndecoder in columndecoders:
    columndecoder.layout


###
print("Generating row decoders")
###
rowdecspecs = tuple(
    DecoderSpecification(address_groups=group, rows=(3 if group[-1] == 2 else 2))
    for group in ((3,2), (3, 3), (3, 4))
)
wldriver_cell = sp6tfab.wordlinedriver(spec=WLDriverSpecification(
    nmos_spec=NMOSSpecification(w=0.50), pmos_spec=PMOSSpecification(w=1.00),
))

rowdecoders = tuple(sp6tfab.rowdecoder(spec=spec) for spec in rowdecspecs)
wldrivecols = tuple(
    sp6tfab.wordlinedriver_column(
        wldriver_cell=wldriver_cell, rows=(2**spec.address_bits), name_suffix="",
    ) for spec in rowdecspecs
)

for cell in chain(rowdecoders, wldrivecols):
    cell.layout


###
print("Merging shapes")
###
# We merge before doing interconnect to avoid triggering klayout bug
# first be sure all layout were generated
for cell in structlib.cells:
    cell.layout
merge(structlib)


###
print("Writing netlist")
###
with open("PerfStructures.spi", "w") as f:
    f.write(netlistfab.export_library(structlib, incl_dummysubcircuits=False))
with open("PerfStructures_lvs.spi", "w") as f:
    f.write(netlistfab.export_library(structlib, incl_dummysubcircuits=True))


###
print("Writing gds")
###
kltech = pya.Technology.technology_by_name("C4M.IHPSG13G2")
klsaveopt = kltech.save_layout_options.dup()
klsaveopt.write_context_info = False

# test structures with labels
kldb = export2db(
    structlib, gds_layers=gds_layers,
    add_metalwire_label=True, add_pin_label=True,
    textgds_layers=textgds_layers,
)
kldb.write("PerfStructures.oas", klsaveopt)


###
print("Writing testbenches")
###
# Make sure testbenches exists
from pathlib import Path
p = Path("./testbenches")
if not p.exists():
    p.mkdir()

from pdkmaster.io.spice import SpiceNetlistFactory

spicefab = SpiceNetlistFactory(corners=spicecorners, params=prims_spiceparams)

tb_lib = _lbry.Library(name="Testbenches", tech=tech)
tb_fab = CellFactory(lib=tb_lib)
stdcell_fab = StdCellFactory(lib=cast(_lbry.RoutingGaugeLibrary, tb_lib), name_prefix="tb_")

inv1 = stdcell_fab.inv()
buf1 = stdcell_fab.buf()
buf2 = stdcell_fab.buf(drive=2)
buf3 = stdcell_fab.buf(drive=3)
buf4 = stdcell_fab.buf(drive=4)

clkfreq = 100e6
clkperiod = 1/clkfreq
ttrans = 0.2e-9

tb_names: list[str] = []

# inv1 for testing setup
print("- inv1")
tb_name = "inv1_tb"
tb = tb_fab.new_cell(name=tb_name)
tb_names.append(tb_name)
ckt = tb.new_circuit()

inst = ckt.instantiate(inv1, name="inv")
for port in inst.ports:
    ckt.new_net(name=port.name, external=False, childports=port)

nl = spicefab.export_top_circuit(ckt, corner="lvmos_tt")
nl += dedent(
    f"""
    Vvss vss 0 0.0V
    Vvdd vdd 0 1.2V
    Vi i 0 PWL(0.0 0.0V {clkperiod} 1.2V)
    Cnq nq 0 10fF

    .tran {ttrans} {2*clkperiod}
    """
)

with open(f"testbenches/{ckt.name}.spi", "w") as f:
    f.write(nl)

# word line sizing
print("- word line sizing")
rowdecnand3 = structlib.cells["SP6TRowDecoderNand3X2"]
for n, (wldriver, bitarray) in enumerate(product(wldrivers, bitarray_cols)):
    n_array = n//len(wldrivers)
    columns = bitarray_columnss[n_array]

    tb_name = f"{wldriver.name}_{bitarray.name}_tb"
    tb = tb_fab.new_cell(name=tb_name)
    tb_names.append(tb_name)
    ckt = tb.new_circuit()

    wldriver_inst = ckt.instantiate(wldriver, name="wldriver")
    bitarray_inst = ckt.instantiate(bitarray, name="bitarray")
    nand3_inst = ckt.instantiate(rowdecnand3, name="nand3")
    insts = (wldriver_inst, bitarray_inst, nand3_inst)

    ckt.new_net(name="vss", external=False, childports=(
        *(inst.ports["vss"] for inst in insts),
        nand3_inst.ports["pd[0][1]"],
        wldriver_inst.ports["substrate"],
        bitarray_inst.ports["wl[1]"], bitarray_inst.ports["wl[2]"],
        bitarray_inst.ports["wl[3]"],
    ))
    ckt.new_net(name="vdd", external=False, childports=(
        *(inst.ports["vdd"] for inst in insts),
        nand3_inst.ports["pd[0][0]"], nand3_inst.ports["page"],
        wldriver_inst.ports["nwell"],
    ))

    ckt.new_net(name="wl_en", external=False, childports=nand3_inst.ports["wl_en"])
    ckt.new_net(name="wl_n", external=False, childports=(
        nand3_inst.ports["wl_n[0]"], wldriver_inst.ports["wl_n"]
    ))
    ckt.new_net(name="wl", external=False, childports=(
        wldriver_inst.ports["wl_drive"], bitarray_inst.ports["wl[0]"]
    ))

    out_nets = tuple(
        ckt.new_net(name=port.name, external=False, childports=port)
        for port in (
            nand3_inst.ports["wl_n[1]"],
            *filter(lambda p: p.name.startswith("bl"), bitarray_inst.ports)
        )
    )

    nl = spicefab.export_top_circuit(
        ckt, corner="lvmos_tt", include="PerfStructures.spi", inline_libs=tb_lib,
    )

    nl += dedent(
        f"""
        Vvss vss 0 0V
        Vvdd vdd 0 1.2V
        Vwl_en wl_en 0 PULSE(0V 1.2V {0.1*clkperiod} {ttrans:.6f} {ttrans:.6f} {clkperiod/2 - ttrans} {clkperiod})
        """
    )
    for out_net in out_nets:
        nl += f"R{out_net.name} {out_net.name} vdd 1e6\n"
    nl += "\n".join(init_nodes(
        spec={
            "SP6TCell": (("bit", "0.0V"), ("bit_n", "1.2V"))
        }, ckt=ckt, path="",
    )) + "\n"
    nl += "".join(
        dedent(
            f"""\
            .ic v(bl[{column}])=1.2V
            .ic v(bl_n[{column}])=1.2V
            """
        )
        for column in range(columns)
    )
    nl += dedent(
        f"""\
        .ic v(wl_n)=1.2V
        .ic v(wl_n[1])=1.2V
        .save all
        .option klu method=gear
        .tran {ttrans/2} {3*clkperiod} uic
        """
    )

    with open(f"testbenches/{ckt.name}.spi", "w") as f:
        f.write(nl)


# bit line length
print("- bit line length")
for bitarray, columnperiph in product(bitarray_rows, columnperiphs_4cm):
    tb_name = f"{bitarray.name}_{columnperiph.name}_tb"
    tb = tb_fab.new_cell(name=tb_name)
    tb_names.append(tb_name)
    ckt = tb.new_circuit()

    columnperiph_inst = ckt.instantiate(columnperiph, name="colperiph")
    bitarray_inst = ckt.instantiate(bitarray, name="array")

    zero_ports = []
    one_ports = []
    out_ports = []

    for port in bitarray_inst.ports:
        net_name = port.name
        childs = [port]

        if port.name == "vss":
            zero_ports.append(port)
            continue
        elif port.name == "vdd":
            one_ports.append(port)
            continue
        elif port.name == "wl[0]":
            pass
        elif port.name.startswith("wl"):
            zero_ports.append(port)
            continue
        elif port.name.startswith("bl"):
            childs.append(columnperiph_inst.ports[port.name])
        else:
            raise RuntimeError(f"Unhandled port '{port.name}'")

        ckt.new_net(name=net_name, external=False, childports=childs)

    for port in columnperiph_inst.ports:
        if port.name == "vss":
            zero_ports.append(port)
        elif port.name in ("vdd", "nwell"):
            one_ports.append(port)
        elif port.name.startswith("bl"):
            if port.name not in (
                "bl[0]", "bl[1]", "bl[2]", "bl[3]",
                "bl_n[0]", "bl_n[1]", "bl_n[2]", "bl_n[3]",
            ):
                # These are not connected to the bit array
                zero_ports.append(port)
        elif port.name == "precharge_n":
            ckt.new_net(name=port.name, external=False, childports=port)
        elif port.name.startswith("d["):
            zero_ports.append(port)
        elif port.name.startswith("q["):
            out_ports.append(port)
        elif port.name in ("clk", "we", "we_en"):
            zero_ports.append(port)
        elif port.name.startswith("mux"):
            (one_ports if port.name == "mux[0]" else zero_ports).append(port)
        else:
            raise RuntimeError(f"Unhandled port '{port.name}'")
        
    ckt.new_net(name="vss", external=False, childports=zero_ports)
    ckt.new_net(name="vdd", external=False, childports=one_ports)

    for port in out_ports:
        ckt.new_net(name=port.name, external=False, childports=port)
    nl = spicefab.export_top_circuit(
        ckt, corner="lvmos_tt", include="PerfStructures.spi", inline_libs=tb_lib,
    )

    # Using double clock period for having full unload for the long bit lines
    nl += dedent(
        f"""
        Vvss vss 0 0V
        Vvdd vdd 0 1.2V
        Vwl[0] wl[0] 0 PULSE(0V 1.2V {clkperiod} {ttrans:.6f} {ttrans:.6f} {clkperiod - ttrans} {2*clkperiod})
        Vprecharge_n precharge_n 0 PULSE(1.2V 0.0V {0.05*clkperiod} {ttrans:.6f} {ttrans:.6f} {0.9*clkperiod - ttrans} {2*clkperiod})
        """
    )
    for port in out_ports:
        nl += f"R{port.name} {port.name} vdd 1e6\n"
    nl += "\n".join(init_nodes(
        spec={
            "SP6TCell": (("bit", "0.0V"), ("bit_n", "1.2V")),
            "dff_x1": (("_dff_s", "0.0V"),),
        }, ckt=ckt, path="",
    )) + "\n"
    nl += dedent(
        f""".ic v(q[0])=1.2V
        .ic v(q[1])=1.2V
        .ic v(bl[0])=1.2V
        .ic v(bl_n[0])=1.2V
        .ic v(bl[1])=1.2V
        .ic v(bl_n[1])=1.2V
        .ic v(bl[2])=1.2V
        .ic v(bl_n[2])=1.2V
        .ic v(bl[3])=1.2V
        .ic v(bl_n[3])=1.2V

        .save all
        .option klu method=gear
        .tran {ttrans/2} {6*clkperiod} uic
        """
    )

    with open(f"testbenches/{ckt.name}.spi", "w") as f:
        f.write(nl)


# nonovlclk
print("- nonovlclk")
for nonovlclk in nonovlclocks:
    tb_name = f"{nonovlclk.name}_tb"
    tb = tb_fab.new_cell(name=tb_name)
    tb_names.append(tb_name)
    ckt = tb.new_circuit()

    out_ports = []

    inst = ckt.instantiate(nonovlclk, name="nonovlclock")
    inv_inst = ckt.instantiate(inv1, name="clkinv")
    for port in inst.ports:
        childports = [port]
        if port.name == "clk":
            ckt.new_net(name="clk_n", external=False, childports=inv_inst.ports["i"])
            childports.append(inv_inst.ports["nq"])
        elif port.name in ("vss", "vdd"):
            childports.append(inv_inst.ports[port.name])
        else:
            out_ports.append(port.name)
        ckt.new_net(name=port.name, external=False, childports=childports)

    nl = spicefab.export_top_circuit(
        ckt, corner="lvmos_tt", include="PerfStructures.spi", inline_libs=tb_lib,
    )

    nl += dedent(
        f"""
        Vvss vss 0 0V
        Vvdd vdd 0 1.2V
        Vclk_n clk_n 0 PULSE(1.2V 0V 0.0 {ttrans:.6f} {ttrans:.6f} {clkperiod/2 - ttrans} {clkperiod})
        """
    )
    for out_port in out_ports:
        nl += f"C{out_port} {out_port} 0 10f\n"
    nl += dedent(
        f"""
        .save all
        .option klu method=gear
        .tran {ttrans/2} {5*clkperiod}
        """
    )

    with open(f"testbenches/{ckt.name}.spi", "w") as f:
        f.write(nl)


# column periphery
print("- column periphery")
# test for precharge and column demultiplexing
# One need to instantiate corresponding column decoder
# with the column demultiplexing in the periphery
# Currently only 2 -> 4 column decoder is supported
# TODO: complete 3 -> 8 column decoder
# For a we use same value for all a; we clock in all 0, 1, 0 in three clock cycles
# then we disable and enable precharge
columndecoder = columndecoders[0]

for columnperiph, n_inst, buf in product(
    columnperiphs_4cm,
    (1, 2, 4, 8, 12, 16, 24, 32),
    (buf1, buf2, buf3, buf4),
):
    tb_name = f"{columnperiph.name}_{n_inst}X_{buf.name[3:]}_tb"
    tb = tb_fab.new_cell(name=tb_name)
    tb_names.append(tb_name)
    ckt = tb.new_circuit()

    colmux = columnperiph.colmux
    abits = columndecoder.spec.address_bits
    assert (2**abits) == colmux

    periph_insts = tuple(
        ckt.instantiate(columnperiph, name=f"periph[{n}]")
        for n in range(n_inst)
    )
    decoder_inst = ckt.instantiate(columndecoder, name="decoder")
    clkbuf1_inst = ckt.instantiate(buf, name="clkbuf1")
    clkbuf2_inst = ckt.instantiate(buf1, name="clkbuf2")
    prechargenbuf1_inst = ckt.instantiate(buf, name="prechargenbuf1")
    prechargenbuf2_inst = ckt.instantiate(buf1, name="prechargenbuf2")
    cell_insts = (
        *periph_insts, decoder_inst,
        clkbuf1_inst, clkbuf2_inst, prechargenbuf1_inst, prechargenbuf2_inst,
    )

    periph_ports = tuple(chain(
        *(periph_inst.ports for periph_inst in periph_insts)
    ))

    ground_ports = tuple(filter(
        lambda p: p.name.startswith(("clk", "we", "d[")),
        periph_ports,
    ))
    supply_ports = tuple(filter(
        lambda p: p.name == "nwell",
        periph_ports,
    ))
    out_ports = tuple(filter(
        lambda p: p.name.startswith(("bl", "q[")),
        periph_ports,
    ))

    out_nets = tuple(
        ckt.new_net(
            name=port.full_name.replace(".", "_"), external=False, childports=port,
        )
        for port in out_ports
    )

    ckt.new_net(name="vss", external=False, childports=(
        *(inst.ports["vss"] for inst in cell_insts),
        *ground_ports,
    ))
    ckt.new_net(name="vdd", external=False, childports=(
        *(inst.ports["vdd"] for inst in cell_insts),
        *supply_ports,
    ))

    ckt.new_net(name="clk", external=False, childports=(
        clkbuf1_inst.ports["q"], decoder_inst.ports["clk"],
    ))
    ckt.new_net(name="clk_pre1", external=False, childports=(
        clkbuf2_inst.ports["q"], clkbuf1_inst.ports["i"],
    ))
    ckt.new_net(name="clk_pre2", external=False, childports=clkbuf2_inst.ports["i"])

    ckt.new_net(name="precharge_n", external=False, childports=(
        prechargenbuf1_inst.ports["q"],
        *(periph_inst.ports["precharge_n"] for periph_inst in periph_insts),
    ))
    ckt.new_net(name="prechargen_pre1", external=False, childports=(
        prechargenbuf2_inst.ports["q"], prechargenbuf1_inst.ports["i"],
    ))
    ckt.new_net(name="prechargen_pre2", external=False, childports=prechargenbuf2_inst.ports["i"])

    ckt.new_net(name="a", external=False, childports=(
        decoder_inst.ports[f"a[{n}]"] for n in range(abits)
    ))

    for n in range(colmux):
        ckt.new_net(name=f"mux[{n}]", external=False, childports=(
            decoder_inst.ports[f"line[{n}]"],
            *(periph_inst.ports[f"mux[{n}]"] for periph_inst in periph_insts),
        ))

    nl = spicefab.export_top_circuit(
        ckt, corner="lvmos_tt", include="PerfStructures.spi", inline_libs=tb_lib,
    )

    a_pwl = (
        f"0.0 0.0V"
        f" {0.75*clkperiod} 0.0V {0.75*clkperiod + ttrans} 1.2V"
        f" {1.75*clkperiod} 1.2V {1.75*clkperiod + ttrans} 0.0V"
    )
    clk_pre2_pwl = (
        f"0.0 0.0 {ttrans} 1.2V"
        f" {0.5*clkperiod} 1.2V {0.5*clkperiod + ttrans} 0.0V"
        f" {clkperiod} 0.0 {clkperiod + ttrans} 1.2V"
        f" {1.5*clkperiod} 1.2V {1.5*clkperiod + ttrans} 0.0V"
        f" {2*clkperiod} 0.0 {2*clkperiod + ttrans} 1.2V"
        f" {2.5*clkperiod} 1.2V {2.5*clkperiod + ttrans} 0.0V"
    )
    # Start with precharging which means 0V for precharge_n
    prechargen_pre2_pwl = (
        f"0.0 0.0V"
        f" {3*clkperiod} 0.0V {3*clkperiod + ttrans} 1.2V"
        f" {3.5*clkperiod} 1.2V {3.5*clkperiod + ttrans} 0.0V"
    )
    nl += "\n".join(init_nodes(
        spec={
            "SP6TDec_dff_x1": (("_dff_s", "0.0V"),),
        }, ckt=ckt, path="",
    )) + "\n"
    nl += dedent(
        f"""
        Vvss vss 0 0V
        Vvdd vdd 0 1.2V
        Va a 0 PWL({a_pwl})
        Vclk_pre2 clk_pre2 0 PWL({clk_pre2_pwl})
        Vprechargen_pre2 prechargen_pre2 0 PWL({prechargen_pre2_pwl})
        """
    )
    for net in out_nets:
        nl += f"C{net.name} {net.name} 0 10f\n"
    nl += dedent(
        f"""
        .save all
        .option klu method=gear
        .tran {ttrans/2} {4.5*clkperiod}
        """
    )

    with open(f"testbenches/{ckt.name}.spi", "w") as f:
        f.write(nl)


# row decoders
print("- row decoders")
# Clock same value in a; three cycle 0, 1, 0;
# Do this first with wl_en high to get a -> wl delay
# then pulse wl_en to also get wl_en -> wl delay
for n_rowdecoder, buf in product(range(len(rowdecoders)), (buf1, buf2)):
    rowdecoder = rowdecoders[n_rowdecoder]
    wldrivecol = wldrivecols[n_rowdecoder]

    tb_name = f"{rowdecoder.name}_{buf.name[3:]}_tb"
    tb = tb_fab.new_cell(name=tb_name)
    tb_names.append(tb_name)
    ckt = tb.new_circuit()

    inst = ckt.instantiate(rowdecoder, name="dec")
    clkbuf1_inst = ckt.instantiate(buf, name="clkbuf1")
    clkbuf2_inst = ckt.instantiate(buf1, name="clkbuf2")
    wlenbuf1_inst = ckt.instantiate(buf, name="wlenbuf1")
    wlenbuf2_inst = ckt.instantiate(buf1, name="wlenbuf2")
    cell_insts = (clkbuf1_inst, clkbuf2_inst, wlenbuf1_inst, wlenbuf2_inst)

    ckt.new_net(name="clk_pre1", external=False, childports=(
        clkbuf2_inst.ports["q"], clkbuf1_inst.ports["i"],
    ))
    ckt.new_net(name="clk_pre2", external=False, childports=clkbuf2_inst.ports["i"])
    ckt.new_net(name="wlen_pre1", external=False, childports=(
        wlenbuf2_inst.ports["q"], wlenbuf1_inst.ports["i"],
    ))
    ckt.new_net(name="wlen_pre2", external=False, childports=wlenbuf2_inst.ports["i"])

    out_ports = []
    a_ports = []

    for port in inst.ports:
        childports = [port]
        if port.name in ("vss", "vdd"):
            childports.extend(inst2.ports[port.name] for inst2 in cell_insts)
        elif port.name == "clk":
            childports.append(clkbuf1_inst.ports["q"])
        elif port.name == "wl_en":
            childports.append(wlenbuf1_inst.ports["q"])
        elif port.name.startswith("a["):
            a_ports.append(port)
            continue
        else:
            out_ports.append(port.name)
        ckt.new_net(name=port.name, external=False, childports=childports)
    ckt.new_net(name="a", external=False, childports=a_ports)

    nl = spicefab.export_top_circuit(
        ckt, corner="lvmos_tt", include="PerfStructures.spi", inline_libs=tb_lib,
    )

    a_pwl = (
        f"0.0 0.0V"
        f" {0.75*clkperiod} 0.0V {0.75*clkperiod + ttrans} 1.2V"
        f" {1.75*clkperiod} 1.2V {1.75*clkperiod + ttrans} 0.0V"
    )
    clk_pre2_pwl = (
        f"0.0 0.0 {ttrans} 1.2V"
        f" {0.5*clkperiod} 1.2V {0.5*clkperiod + ttrans} 0.0V"
        f" {clkperiod} 0.0 {clkperiod + ttrans} 1.2V"
        f" {1.5*clkperiod} 1.2V {1.5*clkperiod + ttrans} 0.0V"
        f" {2*clkperiod} 0.0 {2*clkperiod + ttrans} 1.2V"
        f" {2.5*clkperiod} 1.2V {2.5*clkperiod + ttrans} 0.0V"
    )
    wlen_pre2_pwl = (
        f"0.0 1.2V {2.5*clkperiod} 1.2V {2.5*clkperiod + ttrans} 0.0V"
        f" {3*clkperiod} 0.0V {3*clkperiod + ttrans} 1.2V"
        f" {3.5*clkperiod} 1.2V {3.5*clkperiod + ttrans} 0.0V"
    )
    nl += dedent(
        f"""
        Vvss vss 0 0V
        Vvdd vdd 0 1.2V
        Va a 0 PWL({a_pwl})
        Vclk_pre2 clk_pre2 0 PWL({clk_pre2_pwl})
        Vwlen_pre2 wlen_pre2 0 PWL({wlen_pre2_pwl})
        """
    )
    for out_port in out_ports:
        nl += f"C{out_port} {out_port} 0 10f\n"
    nl += dedent(
        f"""
        .save all
        .option klu method=gear
        .tran {ttrans/2} {4.5*clkperiod}
        """
    )

    with open(f"testbenches/{ckt.name}.spi", "w") as f:
        f.write(nl)


# run script
print("- tb run script")
with open("run_all_tb.sh", "w") as f:
    f.write("#!/bin/sh\n")
    for tb_name in tb_names:
        f.write(f"./run_tb.sh {tb_name}\n")
