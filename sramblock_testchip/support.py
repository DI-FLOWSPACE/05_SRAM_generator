# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""Support code for the single SRAM test structures"""
from typing import cast, Any

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import cell as _cell
from pdkmaster.io.klayout import geometry as _klgeo

from c4m.pdk import ihpsg13g2
prims = ihpsg13g2.tech.primitives

import pya
pya: Any


__all__ = [
    "BondPad", "PadFrame",
    "CellAdder",
]


class _OnDemandCell(_cell.OnDemandCell):
    def __init__(self, *, name: str):
        super().__init__(
            name=name, tech=ihpsg13g2.tech, cktfab=ihpsg13g2.cktfab, layoutfab=ihpsg13g2.layoutfab,
        )


class BondPad(_OnDemandCell):
    def __init__(self):
        super().__init__(name="BondPad")

    def _create_circuit_(self):
        ckt = self.new_circuit()

        ckt.new_net(name="PAD", external=True)

    def _create_layout_(self):
        ckt = self.circuit
        PAD = ckt.nets["PAD"]

        c2l = self.new_circuit2layout()

        metal_bb = _geo.Rect.from_size(width=80.0, height=80.0)
        passiv_bb =  _geo.Rect.from_size(width=75.8, height=75.8)
        via_outbb = _geo.Rect.from_size(width=76.12, height=76.12)
        topvia1_outbb = _geo.Rect.from_size(width=76.35, height=76.35)
        topvia2_outbb = _geo.Rect.from_size(width=76.83, height=76.83)

        for prim_name in (
            *(f"Metal{n}" for n in range(1, 5 + 1)),
            *(f"TopMetal{n}" for n in range(1, 2 + 1)),
        ):
            prim = cast(_prm.MetalWire, prims[prim_name])
            c2l.new_wire(net=PAD, wire=prim, shape=metal_bb, pin=True)

        prim = cast(_prm.Auxiliary, prims["dfpad"])
        c2l.new_nowire(prim=prim, shape=metal_bb)

        prim = cast(_prm.PadOpening, prims["Passiv"])
        c2l.new_wire(wire=prim, net=PAD, shape=passiv_bb, pin=True)

        prim = cast(_prm.Via, prims["Via1"])
        c2l.new_wire(wire=prim, net=PAD, wire_params=dict(columns=60, rows=60, space=0.885))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["Via2"])
        c2l.new_wire(wire=prim, net=PAD, wire_params=dict(columns=59, rows=59, space=0.890))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["Via3"])
        c2l.new_wire(wire=prim, net=PAD, wire_params=dict(columns=60, rows=60, space=0.885))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["Via4"])
        c2l.new_wire(wire=prim, net=PAD, wire_params=dict(columns=59, rows=59, space=0.890))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["TopVia1"])
        c2l.new_wire(wire=prim, net=PAD, wire_params=dict(columns=31, rows=31, space=1.69))
        ring = _geo.RectRing(outer_bound=topvia1_outbb, rect_width=prim.width, min_rect_space=0.42)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["TopVia2"])
        c2l.new_wire(wire=prim, net=PAD, wire_params=dict(columns=12, rows=12, space=4.435))
        ring = _geo.RectRing(outer_bound=topvia2_outbb, rect_width=prim.width, min_rect_space=1.15)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        c2l.layout.boundary = metal_bb


class PadFrame(_OnDemandCell):
    rows = 10
    columns = 2
    pitchx = 155.0
    pitchy = 125.0

    def __init__(self, *, label: str, bondpad: BondPad):
        if len(label) != 4:
            raise(ValueError(
                f"label has to have 4 characters, not '{label}'"
            ))
        super().__init__(name=f"PadFrame_{label}")

        self._label = label
        self._bondpad = bondpad

    @property
    def label(self) -> str:
        return self._label
    @property
    def bondpad(self) -> BondPad:
        return self._bondpad

    def _create_circuit_(self):
        bondpad = self._bondpad

        ckt = self.new_circuit()

        for col in range(self.columns):
            for row in range(self.rows):
                name = self.port_name(row=row, col=col)

                inst = ckt.instantiate(bondpad, name=name)
                ckt.new_net(name=name, external=True, childports=inst.ports["PAD"])

        # net to put label on
        ckt.new_net(name="_lbl", external=False)

    def _create_layout_(self):
        label = self._label

        ckt = self.circuit
        c2l = self.new_circuit2layout()

        d0 = c2l.instlayout_data[self.port_name(row=0, col=0)]
        dx = -d0.left
        dy = -d0.bottom

        # Place the pads
        for col in range(self.columns):
            for row in range(self.rows):
                name = self.port_name(row=row, col=col)

                net = ckt.nets[name]
                d = c2l.instlayout_data[name]

                o = _geo.Point(x=(dx + col*self.pitchx), y=(dy + row*self.pitchy))
                d.place(origin=o)

                for wire_name in (
                    "Metal1", "Metal2", "Metal3", "Metal4", "Metal5",
                    "TopMetal1", "TopMetal2",
                    "Passiv"
                ):
                    wire = cast(_prm.ConductorT, prims[wire_name])
                    bb = d.bounds(prim=wire.pin, net=net, depth=1)
                    c2l.new_wire(net=net, wire=wire, shape=bb, pin=True)

        # Add label
        net = ckt.nets["_lbl"]

        orig = _geo.Point(x=dx, y=(d0.height + (self.rows - 1)*self.pitchy + 20.0))

        shape = _klgeo.text(
            label, mag=60.0, inv=True, bias=0.2, grid=2*ihpsg13g2.tech.grid
        ).moved(dxy=orig)
        prim = cast(_prm.WaferWire, prims["Activ"])
        c2l.new_wire(net=net, wire=prim, shape=shape)

        shape = _klgeo.text(label, mag=60.0, inv=True).moved(dxy=orig)
        prim = cast(_prm.Implant, prims["pSD"])
        c2l.new_nowire(prim=prim, shape=shape)

        shape = _klgeo.text(label, mag=60.0).moved(dxy=orig)
        for prim_name in (
            "GatPoly",
            *(f"Metal{n}" for n in range(1, 5 + 1)),
            *(f"TopMetal{n}" for n in range(1, 2 + 1)),
        ):
            prim = cast(_prm.ConductorT, prims[prim_name])
            c2l.new_wire(net=net, wire=prim, shape=shape)

    def port_name(self, *, row: int, col: int):
        assert 0 <= row < self.rows
        assert 0 <= col < self.columns
        return f"PAD{col}x{row}"


class CellAdder:
    """Class to add cell to target layout on first use"""

    def __init__(self, libname, filename, target_layout, aliases=None, tech=None, firstuse_cb=None):
        self.lib = lib = pya.Library()
        lib.register(libname)
        self.lib_layout = lay = lib.layout()
        if tech is None:
            lay.read(filename)
        else:
            lay.read(filename, tech.load_layout_options)
        self.target_layout = target_layout
        self.aliases = aliases
        self.firstuse_cb = firstuse_cb

        self._cells = {}

    def __getitem__(self, name):
        if name in self._cells:
            return self._cells[name]
        else:
            alias = name if self.aliases is None else self.aliases[name]

            lib_idx = self.lib_layout.cell(alias).cell_index()
            target_idx = self.target_layout.add_lib_cell(self.lib, lib_idx)
            if self.firstuse_cb is not None:
                self.firstuse_cb(self.lib_layout, lib_idx, self.target_layout, target_idx)

            self._cells[name] = target_idx
            return target_idx
