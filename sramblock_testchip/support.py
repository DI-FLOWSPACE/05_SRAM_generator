# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""Support code for the single SRAM test structures"""
from typing import cast, Any

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import cell as _cell, layout as _lay
from pdkmaster.io.klayout import geometry as _klgeo

from c4m.flexmem.sp6t.factory import SP6TTimingTestBlockT
from c4m.flexmem.dp8t.factory import DP8TTimingTestBlockT

from c4m.pdk import ihpsg13g2
prims = ihpsg13g2.tech.primitives

from pdkmaster.technology.technology_ import Technology
import pya
pya: Any


__all__ = [
    "BondPad", "PadFrame",
    "SPPadFrame", "DPPadFrame",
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
        # add enclosure on outer bound
        shape = _geo.Ring(
            outer_bound=_geo.Rect.from_rect(
                rect=shape.bounds, bias=0.5,
            ),
            ring_width=1.0,
        )
        c2l.new_nowire(prim=prim, shape=shape)

        shape = _klgeo.text(label, mag=60.0).moved(dxy=orig)
        for prim_name in (
            "GatPoly",
            *(f"Metal{n}" for n in range(1, 5 + 1)),
            *(f"TopMetal{n}" for n in range(1, 2 + 1)),
        ):
            prim = cast(_prm.ConductorT, prims[prim_name])
            c2l.new_wire(net=net, wire=prim, shape=shape)

        bb = c2l.bounds(prim=prims["TopMetal2"])
        c2l.set_boundary(bnd=bb, recenter=None)

    def port_name(self, *, row: int, col: int):
        assert 0 <= row < self.rows
        assert 0 <= col < self.columns
        return f"PAD{col}x{row}"


class SPPadFrame(_OnDemandCell):
    def __init__(self, *,
        name: str, sp_cell: SP6TTimingTestBlockT, bondpad: BondPad,
    ):
        super().__init__(name=name)
        self._sp_cell = sp_cell
        self._frame_cell = PadFrame(label=name, bondpad=bondpad)

    def _create_circuit_(self):
        sp_cell = self._sp_cell
        frame_cell = self._frame_cell

        ckt = self.new_circuit()

        sp_inst = ckt.instantiate(sp_cell, name="testblock")
        frame_inst = ckt.instantiate(frame_cell, name="padframe")

        for name, row, col in (
            ("vss", 1, 0),
            ("vdd_periph", 0, 1),
            ("vdd_block", 0, 0),
            ("in_srout", 1, 1),
            ("out_srout", 2, 1),
            ("clk", 2, 0),
            ("out_latch", 3, 1),
            ("out_shift", 3, 0),
            ("out_l2s", 4, 1),
            ("out_srin", 4, 0),
            ("in_shift", 5, 1),
            ("in_srin", 5, 0),
            ("in_latch", 6, 0),
        ):
            ckt.new_net(name=name, external=True, childports=(
                sp_inst.ports[name],
                frame_inst.ports[frame_cell.port_name(row=row, col=col)],
            ))

        ckt.new_net(name="noconn", external=False, childports=(
            frame_inst.ports[frame_cell.port_name(row=row, col=col)]
            for row, col in (
                (6, 1),
                (7, 0),
                (7, 1),
                (8, 0),
                (8, 1),
                (9, 0),
                (9, 1),
            )
        ))

    def _create_layout_(self):
        frame_cell = self._frame_cell

        Metal2 = cast(_prm.MetalWire, prims["Metal2"])
        Metal3 = cast(_prm.MetalWire, prims["Metal3"])
        TopMetal2 = cast(_prm.MetalWire, prims["TopMetal2"])

        w = 30.0

        ckt = self.circuit
        nets = ckt.nets

        vss = nets["vss"]
        vdd_periph = nets["vdd_periph"]
        vdd_block = nets["vdd_block"]

        c2l = self.new_circuit2layout(inst_layout_params={
            "testblock": dict(rotation=_geo.Rotation.MY90),
        })

        sp_d = c2l.instlayout_data["testblock"]
        frame_d = c2l.instlayout_data["padframe"]

        frame_d.place(origin=_geo.origin)
        sp_d.align(
            _lay.C2LFixRight(prim=None, value=-10.0),
            _lay.C2LFixBottom(prim=None, value=frame_cell.pitchy),
        )

        # vss
        sp_d.extend_bb(
            prim=Metal3, from_pin=True, net=vss, right=frame_d.left,
        )
        frame_d.promote_pin(prim=TopMetal2, net=vss)

        # vdd_periph
        d = c2l.new_wire(
            net=vdd_periph, wire=Metal3, wire_params=dict(
                width=w, height=1.0,
            ),
            align=(
                _lay.C2LAlignLeft(prim=Metal3, data=frame_d, data_pin=True),
                _lay.C2LAbutOnBottom(prim=Metal3, data=frame_d, data_pin=True),
            ),
        )
        c2l.new_multipath(
            _lay.MPStart(data=d, position="top"),
            _geo.GoUp(20.0),
            _lay.MPGoToHV(data=sp_d, pin=True),
            prim=Metal3, net=vdd_periph,
        )
        frame_d.promote_pin(prim=TopMetal2, net=vdd_periph)

        # vdd_block
        d = c2l.new_wire(
            net=vdd_block, wire=Metal3, wire_params=dict(
                width=1.0, height=w,
            ),
            align=(
                _lay.C2LAbutOnRight(prim=Metal3, data=frame_d, data_pin=True),
                _lay.C2LAlignTop(prim=Metal3, data=frame_d, data_pin=True),
            ),
        )
        c2l.new_multipath(
            _lay.MPStart(data=d, position="left"),
            _lay.MPGoToHV(data=sp_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=vdd_block,
        )
        frame_d.promote_pin(prim=TopMetal2, net=vdd_block)

        # in_srout
        net = nets["in_srout"]
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="bottom"),
            _geo.GoDown(30.0),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_srout
        net = nets["out_srout"]
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="bottom"),
            _geo.GoDown(15.0),
            _geo.GoRight(130.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # clk
        net = nets["clk"]
        bb1 = sp_d.bounds(prim=Metal3, pin=True, net=net)
        bb2 = frame_d.bounds(prim=Metal3, pin=True, net=net)
        dx = 2.0 if bb1.top < bb2.bottom else 7.0
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="right"),
            _geo.GoRight(dx),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_latch
        net = nets["out_latch"]
        bb = sp_d.bounds(prim=Metal3, pin=True, net=net)
        d = c2l.new_wire(
            net=net, wire=Metal3, wire_params=dict(
                width=1.0, height=0.7,
            ),
            align=(
                _lay.C2LAbutOnLeft(prim=Metal3, data=sp_d, data_pin=True),
                _lay.C2LFixBottom(prim=Metal3, value=bb.bottom),
            ),
        )
        c2l.new_multipath(
            _lay.MPStart(data=d, position="right"),
            _geo.GoRight(4.0),
            _geo.GoToY(100.0 + frame_cell.pitchy),
            _geo.GoToX(120.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_shift
        net = nets["out_shift"]
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="centerV"),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_l2s
        net = nets["out_l2s"]
        y = 100 + 3*frame_cell.pitchy
        if y > (sp_d.top + 1.0):
            c2l.new_multipath(
                _lay.MPStart(data=sp_d, pin=True, position="top"),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                _lay.MPStart(data=sp_d, pin=True, position="top"),
                _geo.GoUp(1.0),
                _geo.GoToX(sp_d.right + 1.0),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_srin
        net = nets["out_srin"]
        bb = frame_d.bounds(prim=Metal2, pin=True, net=net)

        if (sp_d.top + 2.0) < bb.center.y:
            c2l.new_multipath(
                _lay.MPStart(data=sp_d, pin=True, position="top"),
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        elif (sp_d.top + 2.0) < bb.top:
            c2l.new_multipath(
                _lay.MPStart(data=sp_d, pin=True, position="top"),
                _geo.GoUp(2.0),
                _lay.MPGoToH(data=frame_d, pin=True),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                _lay.MPStart(data=sp_d, pin=True, position="top"),
                _geo.GoUp(2.0),
                _geo.GoToX(sp_d.right + 2.0),
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )

        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_shift
        net = nets["in_shift"]
        y = 100 + 4*frame_cell.pitchy
        assert (sp_d.top + 3.0) < y
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="top"),
            _geo.GoToY(y),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_srin
        net = nets["in_srin"]
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="top"),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_latch
        net = nets["in_latch"]
        c2l.new_multipath(
            _lay.MPStart(data=sp_d, pin=True, position="top"),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)


class DPPadFrame(_OnDemandCell):
    def __init__(self, *,
        name: str, dp_cell: DP8TTimingTestBlockT, bondpad: BondPad,
    ):
        super().__init__(name=name)
        self._dp_cell = dp_cell
        self._frame_cell = PadFrame(label=name, bondpad=bondpad)

    def _create_circuit_(self):
        dp_cell = self._dp_cell
        frame_cell = self._frame_cell

        ckt = self.new_circuit()

        dp_inst = ckt.instantiate(dp_cell, name="testblock")
        frame_inst = ckt.instantiate(frame_cell, name="padframe")

        for name, row, col in (
            ("vss", 1, 0),
            ("vdd_periph", 0, 1),
            ("vdd_block", 0, 0),
            ("in_srout1", 1, 1),
            ("out_srout1", 2, 1),
            ("clk1", 2, 0),
            ("out_latch1", 3, 1),
            ("out_shift1", 3, 0),
            ("out_l2s", 4, 1),
            ("out_srin", 4, 0),
            ("in_shift1", 5, 1),
            ("in_srin", 5, 0),
            ("in_latch1", 6, 0),
            ("in_latch2", 6, 1),
            ("in_srout2", 7, 1),
            ("in_shift2", 7, 0),
            ("out_srout2", 8, 1),
            ("out_shift2", 8, 0),
            ("clk2", 9, 0),
            ("out_latch2", 9, 1),
        ):
            if (name[0] == "v") or (name[-1] in ("1", "2")):
                ckt.new_net(name=name, external=True, childports=(
                    dp_inst.ports[name],
                    frame_inst.ports[frame_cell.port_name(row=row, col=col)],
                ))
            else:
                ckt.new_net(name=name, external=True, childports=(
                    dp_inst.ports[name + "1"],
                    dp_inst.ports[name + "2"],
                    frame_inst.ports[frame_cell.port_name(row=row, col=col)],
                ))

    def _create_layout_(self):
        frame_cell = self._frame_cell

        Metal2 = cast(_prm.MetalWire, prims["Metal2"])
        Via2 = cast(_prm.Via, prims["Via2"])
        Metal3 = cast(_prm.MetalWire, prims["Metal3"])
        Via3 = cast(_prm.Via, prims["Via3"])
        Metal4 = cast(_prm.MetalWire, prims["Metal4"])
        TopMetal2 = cast(_prm.MetalWire, prims["TopMetal2"])

        w = 30.0

        ckt = self.circuit
        nets = ckt.nets

        vss = nets["vss"]
        vdd_periph = nets["vdd_periph"]
        vdd_block = nets["vdd_block"]

        c2l = self.new_circuit2layout(inst_layout_params={
            "testblock": dict(rotation=_geo.Rotation.MY90),
        })

        dp_d = c2l.instlayout_data["testblock"]
        frame_d = c2l.instlayout_data["padframe"]

        frame_d.place(origin=_geo.origin)
        dp_d.align(
            _lay.C2LFixRight(prim=None, value=-10.0),
            _lay.C2LFixBottom(prim=None, value=frame_cell.pitchy),
        )

        # vss
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, position="left"),
            _geo.GoLeft(10.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal4, net=vss,
        )
        frame_d.promote_pin(prim=TopMetal2, net=vss)

        # vdd_periph
        d = c2l.new_wire(
            net=vdd_periph, wire=Metal4, wire_params=dict(
                width=w, height=1.0,
            ),
            align=(
                _lay.C2LAlignRight(prim=Metal4, data=dp_d, data_pin=True),
                _lay.C2LAbutOnTop(prim=Metal4, data=dp_d, data_pin=True),
            ),
        )
        c2l.new_multipath(
            _lay.MPStart(data=d, position="bottom"),
            _geo.GoToY(100.0 + frame_cell.pitchy),
            _geo.GoToX(110.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal4, net=vdd_periph,
        )
        frame_d.promote_pin(prim=TopMetal2, net=vdd_periph)

        # vdd_block
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, position="left"),
            _geo.GoLeft(30.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal4, net=vdd_block,
        )
        frame_d.promote_pin(prim=TopMetal2, net=vdd_block)

        # in_srout1
        net = nets["in_srout1"]
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="bottom"),
            _geo.GoDown(30.0),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_srout1
        net = nets["out_srout1"]
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="bottom"),
            _geo.GoDown(15.0),
            _geo.GoRight(130.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # clk1
        net = nets["clk1"]
        bb1 = dp_d.bounds(prim=Metal3, pin=True, net=net)
        bb2 = frame_d.bounds(prim=Metal3, pin=True, net=net)
        dx = 2.0 if bb1.top < bb2.bottom else 7.0
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="right"),
            _geo.GoRight(dx),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_latch1
        net = nets["out_latch1"]
        bb = dp_d.bounds(prim=Metal3, pin=True, net=net)
        d = c2l.new_wire(
            net=net, wire=Metal3, wire_params=dict(
                width=1.0, height=0.7,
            ),
            align=(
                _lay.C2LAbutOnLeft(prim=Metal3, data=dp_d, data_pin=True),
                _lay.C2LFixBottom(prim=Metal3, value=bb.bottom),
            ),
        )
        c2l.new_multipath(
            _lay.MPStart(data=d, position="right"),
            _geo.GoRight(4.0),
            _geo.GoToY(100.0 + frame_cell.pitchy),
            _geo.GoToX(120.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_shift1
        net = nets["out_shift1"]
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="centerV"),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_l2s
        net = nets["out_l2s"]
        # compute bounding box of the two connected pins on dp_d
        bb2 = dp_d.bounds(prim=Metal2, pin=True, net=net)

        # connect top left to top_right through Metal3
        d = c2l.new_wire(
            net=net, wire=Via2, wire_params=dict(
                rows=2, bottom_enclosure="tall", top_enclosure="tall",
            ),
            align=(
                _lay.C2LFixRight(prim=Metal2, value=bb2.right),
                _lay.C2LFixTop(prim=Metal2, value=bb2.top),
            ),
        )
        d2 = c2l.new_wire(
            net=net, wire=Via2, wire_params=dict(
                rows=2, bottom_enclosure="tall", top_enclosure="tall",
            ),
            align=(
                _lay.C2LFixLeft(prim=Metal2, value=bb2.left),
                _lay.C2LFixTop(prim=Metal2, value=bb2.top),
            ),
        )
        d.extend_bb(prim=Metal3, left=d2)

        # connect top right out
        y = 100 + 3*frame_cell.pitchy
        if y > (bb2.top + 1.0):
            c2l.new_multipath(
                _lay.MPStart(data=d, position="top"),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                _lay.MPStart(data=d, position="top"),
                _geo.GoUp(1.0),
                _geo.GoToX(dp_d.right + 1.0),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_srin
        net = nets["out_srin"]
        bb = frame_d.bounds(prim=Metal2, pin=True, net=net)
        # compute bounding box of the two connected pins on dp_d
        bb2 = dp_d.bounds(prim=Metal2, pin=True, net=net)

        # connect top right
        w = 0.2
        start = _geo.Start(
            point=_geo.Point(x=(bb2.right - 0.5*w), y=bb2.top),
            width=w,
        )
        if (bb2.top + 2.0) < bb.center.y:
            c2l.new_multipath(
                start,
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        elif (bb2.top + 2.0) < bb.top:
            c2l.new_multipath(
                start,
                _geo.GoUp(2.0),
                _lay.MPGoToH(data=frame_d, pin=True),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                start,
                _geo.GoUp(2.0),
                _geo.GoToX(dp_d.right + 2.0),
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )

        # connect bottom left
        d = c2l.new_wire(
            net=net, wire=Via2, wire_params=dict(
                rows=2, bottom_enclosure="tall", top_enclosure="wide",
            ),
            align=(
                _lay.C2LFixLeft(prim=Metal2, value=bb2.left),
                _lay.C2LFixBottom(prim=Metal2, value=bb2.bottom),
            )
        )
        d2 = c2l.new_wire(
            net=net, wire=Via3, wire_params=dict(
                rows=2, bottom_enclosure="tall", top_enclosure="wide",
            ),
            origin=_geo.Point(x=(dp_d.left - 8.0), y=bb.center.y),
        )

        c2l.new_multipath(
            _lay.MPStart(data=d, position="left"),
            _lay.MPGoToHV(data=d2),
            prim=Metal3, net=net,
        )
        d2.extend_bb(prim=Metal4, right=frame_d, right_pin=True, net=net)

        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_shift1
        net = nets["in_shift1"]
        y = 100 + 4*frame_cell.pitchy
        if (dp_d.top + 3.0) < y:
            c2l.new_multipath(
                _lay.MPStart(data=dp_d, pin=True, position="top"),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                _lay.MPStart(data=dp_d, pin=True, position="top"),
                _geo.GoUp(3.0),
                _geo.GoToX(dp_d.right + 3.0),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_srin
        net = nets["in_srin"]
        bb = frame_d.bounds(prim=Metal2, pin=True, net=net)
        bb2 = dp_d.bounds(prim=Metal2, pin=True, net=net)

        # connect top right
        w = 0.2
        start = _geo.Start(
            point=_geo.Point(x=(bb2.right - 0.5*w), y=bb2.top),
            width=w,
        )
        if (bb2.top + 4.0) < bb.center.y:
            c2l.new_multipath(
                start,
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        elif (bb2.top + 4.0) < bb.top:
            c2l.new_multipath(
                start,
                _geo.GoUp(4.0),
                _lay.MPGoToH(data=frame_d, pin=True),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                start,
                _geo.GoUp(4.0),
                _geo.GoToX(dp_d.right + 4.0),
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )

        # connect bottom left
        d = c2l.new_wire(
            net=net, wire=Via2, wire_params=dict(
                rows=2, bottom_enclosure="tall", top_enclosure="wide",
            ),
            align=(
                _lay.C2LFixLeft(prim=Metal2, value=bb2.left),
                _lay.C2LFixBottom(prim=Metal2, value=bb2.bottom),
            )
        )
        d2 = c2l.new_wire(
            net=net, wire=Via3, wire_params=dict(
                rows=2, bottom_enclosure="tall", top_enclosure="wide",
            ),
            origin=_geo.Point(x=(dp_d.left - 6.0), y=bb.center.y),
        )

        c2l.new_multipath(
            _lay.MPStart(data=d, position="bottom"),
            _geo.GoUp(2.0),
            _lay.MPGoToHV(data=d2),
            prim=Metal3, net=net,
        )
        d2.extend_bb(prim=Metal4, right=frame_d, right_pin=True, net=net)

        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_latch1
        net = nets["in_latch1"]
        y = 100 + 5*frame_cell.pitchy
        if (dp_d.top + 5.0) < y:
            c2l.new_multipath(
                _lay.MPStart(data=dp_d, pin=True, position="top"),
                _geo.GoToY(y),
                _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        else:
            c2l.new_multipath(
                _lay.MPStart(data=dp_d, pin=True, position="top"),
                _geo.GoUp(5.0),
                _geo.GoToX(dp_d.right + 5.0),
                _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
                prim=Metal2, net=net,
            )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_latch2
        net = nets["in_latch2"]
        y = 100 + 6*frame_cell.pitchy + 5
        assert (dp_d.top + 6.0) < y
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="top"),
            _geo.GoToY(y),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_srout2
        net = nets["in_srout2"]
        y = 100 + 6*frame_cell.pitchy + 10.0
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="top"),
            _geo.GoToY(y),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # in_shift2
        net = nets["in_shift2"]
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="top"),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_srout2
        net = nets["out_srout2"]
        y = 100 + 7*frame_cell.pitchy
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="top"),
            _geo.GoToY(y),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_shift2
        net = nets["out_shift2"]
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="top"),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal2, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # clk2
        net = nets["clk2"]
        c2l.new_multipath(
            _lay.MPStart(data=dp_d, pin=True, position="left"),
            _geo.GoToX(dp_d.left - 4.0),
            _lay.MPGoToVH(data=frame_d, pin=True, hwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)

        # out_latch2
        net = nets["out_latch2"]
        bb = dp_d.bounds(prim=Metal3, pin=True, net=net)
        d = c2l.new_wire(
            net=net, wire=Metal3, wire_params=dict(
                width=1.0, height=0.7,
            ),
            align=(
                _lay.C2LAbutOnRight(prim=Metal3, data=dp_d, data_pin=True),
                _lay.C2LFixTop(prim=Metal3, value=bb.top),
            ),
        )
        c2l.new_multipath(
            _lay.MPStart(data=d, position="right"),
            _geo.GoToX(dp_d.left - 2.0),
            _geo.GoToY(100.0 + 8*frame_cell.pitchy),
            _lay.MPGoToHV(data=frame_d, pin=True, vwidth=_lay.C2LSrcWidth),
            prim=Metal3, net=net,
        )
        frame_d.promote_pin(prim=TopMetal2, net=net)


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
