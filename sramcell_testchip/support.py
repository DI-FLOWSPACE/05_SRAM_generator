# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
"""Support code for the single SRAM test structures"""
from typing import Optional, cast, Any

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import cell as _cell
from pdkmaster.io.klayout import geometry as _klgeo

from c4m.flexmem import SP6TFactory, DP8TFactory

from c4m.pdk import ihpsg13g2
prims = ihpsg13g2.tech.primitives

import pya
pya: Any


__all__ = [
    "BondPad", "PadFrame", "SP6TTestStructFrame", "DP8TTestStructFrame",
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
        c2l.new_wire(net=PAD, wire=prim, wire_params=dict(columns=60, rows=60, space=0.885))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["Via2"])
        c2l.new_wire(net=PAD, wire=prim, wire_params=dict(columns=59, rows=59, space=0.890))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["Via3"])
        c2l.new_wire(net=PAD, wire=prim, wire_params=dict(columns=60, rows=60, space=0.885))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["Via4"])
        c2l.new_wire(net=PAD, wire=prim, wire_params=dict(columns=59, rows=59, space=0.890))
        ring = _geo.RectRing(outer_bound=via_outbb, rect_width=prim.width, min_rect_space=0.22)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["TopVia1"])
        c2l.new_wire(net=PAD, wire=prim, wire_params=dict(columns=31, rows=31, space=1.69))
        ring = _geo.RectRing(outer_bound=topvia1_outbb, rect_width=prim.width, min_rect_space=0.42)
        c2l.layout.add_shape(layer=prim.mask, net=PAD, shape=ring)

        prim = cast(_prm.Via, prims["TopVia2"])
        c2l.new_wire(net=PAD, wire=prim, wire_params=dict(columns=12, rows=12, space=4.435))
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


class SP6TTestStructFrame(_OnDemandCell):
    def __init__(self, *,
        name: str, padframe: PadFrame,
        fab: SP6TFactory, rows: int, columns: int,
    ):
        super().__init__(name=name)
        self._padframe = padframe
        self._fab = fab
        self._rows = rows
        self._columns = columns

    @property
    def padframe(self) -> PadFrame:
        return self._padframe
    @property
    def fab(self) -> SP6TFactory:
        return self._fab
    @property
    def rows(self) -> int:
        return self._rows
    @property
    def columns(self) -> int:
        return self._columns

    def _create_circuit_(self):
        padframe = self._padframe
        fab = self._fab
        rows = self._rows
        columns = self._columns

        ckt = self.new_circuit()

        # Instantiate subcells
        frame_inst = ckt.instantiate(padframe, name="frame")

        cell = fab.testbitarray(rows=rows, columns=columns, connect_out=False)
        noco_inst = ckt.instantiate(cell, name="testarray_noco")

        cell = fab.testbitarray(rows=rows, columns=columns, connect_out=True)
        co_inst = ckt.instantiate(cell, name="testarray_co")

        # Create nets + connect to ports of instantiated cells
        ckt.new_net(name="vss", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=0, col=1)],
            noco_inst.ports["vss"],
            frame_inst.ports[padframe.port_name(row=3, col=1)],
            co_inst.ports["vss"],
        ))
        ckt.new_net(name="noco_vdd", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=0, col=0)],
            noco_inst.ports["vdd"],
        ))
        ckt.new_net(name="noco_wl", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=1, col=0)],
            noco_inst.ports["wl"],
        ))
        ckt.new_net(name="noco_bl", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=1, col=1)],
            noco_inst.ports["bl"],
        ))
        ckt.new_net(name="noco_bl_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=2, col=1)],
            noco_inst.ports["bl_n"],
        ))
        ckt.new_net(name="co_vdd", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=3, col=0)], co_inst.ports["vdd"],
        ))
        ckt.new_net(name="co_bl", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=4, col=1)],
            co_inst.ports["bl"],
        ))
        ckt.new_net(name="co_bl_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=4, col=0)],
            co_inst.ports["bl_n"],
        ))
        ckt.new_net(name="co_bit", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=5, col=0)],
            co_inst.ports["bit"],
        ))
        ckt.new_net(name="co_bit_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=6, col=0)],
            co_inst.ports["bit_n"],
        ))
        ckt.new_net(name="co_wl", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=5, col=1)],
            co_inst.ports["wl"],
        ))

        # Unconnected pads
        for row, col in (
            (2, 0),
            (6, 1),
            (7, 0),
            (7, 1),
            (8, 0),
            (8, 1),
            (9, 0),
            (9, 1),
        ):
            port_name = padframe.port_name(row=row, col=col)
            ckt.new_net(
                name=f"NoConn_{port_name}", external=False,
                childports=frame_inst.ports[port_name],
            )

    def _create_layout_(self):
        padframe_cell = self._padframe

        w_padconn = 10.0

        m2 = cast(_prm.MetalWire, prims["Metal2"])
        via2 = cast(_prm.Via, prims["Via2"])
        m3 = cast(_prm.MetalWire, prims["Metal3"])

        passiv = cast(_prm.PadOpening, prims["Passiv"])

        ckt = self.circuit
        nets = ckt.nets

        c2l = self.new_circuit2layout()

        frame_d = c2l.instlayout_data["frame"]
        frame_d.place(origin=_geo.origin)

        array_x = padframe_cell.pitchx - 20.0

        noco_d = c2l.instlayout_data["testarray_noco"]
        noco_y = padframe_cell.pitchy + 0.5*w_padconn
        noco_d.place(origin=_geo.Point(x=array_x, y=noco_y), rotation=_geo.Rotation.R90)

        co_d = c2l.instlayout_data["testarray_co"]
        co_y = 4*padframe_cell.pitchy + 0.5*w_padconn
        co_d.place(origin=_geo.Point(x=array_x, y=co_y), rotation=_geo.Rotation.R90)

        # vss
        net = nets["vss"]

        vssframe_m3pinbbs = tuple(
            shape.bounds for shape in frame_d.filter_shapes(
                prim=m3.pin, net=net, depth=1, split=True,
            )
        )
        bot1 = vssframe_m3pinbbs[0].bottom
        bot2 = vssframe_m3pinbbs[1].bottom
        if bot1 < bot2:
            vssframe_m3pinbb_bot = vssframe_m3pinbbs[0]
            vssframe_m3pinbb_top = vssframe_m3pinbbs[1]
        else:
            vssframe_m3pinbb_bot = vssframe_m3pinbbs[1]
            vssframe_m3pinbb_top = vssframe_m3pinbbs[0]

        vssnoco_m3pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)
        vssco_m3pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        assert abs(vssnoco_m3pinbb.center.x - vssco_m3pinbb.center.x) < _geo.epsilon
        # TODO: support use of GoTo(X|Y) after a Knot.
        shape = _geo.MultiPath(
            _geo.Start(
                point=_geo.Point(
                    x=vssframe_m3pinbb_bot.left,
                    y=(vssframe_m3pinbb_bot.top - 0.5*w_padconn),
                ),
                width=w_padconn,
            ),
            _geo.GoToX(vssnoco_m3pinbb.center.x),
            _geo.SetWidth(vssnoco_m3pinbb.width),
            _geo.GoToY(vssframe_m3pinbb_top.center.y),
            _geo.Knot(
                right=(
                    _geo.SetWidth(w_padconn),
                    # _geo.GoToX(vssco_m3pinbb.left),
                    _geo.GoRight(vssframe_m3pinbb_top.left - vssnoco_m3pinbb.center.x),
                ),
                # up=_geo.GoToY(vssco_m3pinbb.bottom),
                up=_geo.GoUp(vssco_m3pinbb.bottom - vssframe_m3pinbb_top.center.y),
            )
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_vdd
        net = nets["noco_vdd"]

        struct_pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)

        if struct_pinbb.center.x < vssnoco_m3pinbb.center.x:
            frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)

            shape = _geo.MultiPath(
                _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
                _geo.GoDown(0.5*struct_pinbb.height + 0.25*w_padconn),
                _geo.GoLeft(0.75*w_padconn),
                _geo.SetWidth(w_padconn),
                _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
                _geo.GoToX(frame_pinbb.right),
            )
            c2l.new_wire(net=net, wire=m3, shape=shape)
        else:
            frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)

            bottom = struct_pinbb.bottom - 0.25*w_padconn
            shape = _geo.Rect.from_rect(rect=struct_pinbb, bottom=bottom)
            c2l.new_wire(net=net, wire=m3, shape=shape)

            via1_d = c2l.new_wire(
                net=net, wire=via2, wire_params=dict(
                    space=3*via2.min_space, bottom_width=w_padconn, bottom_height=w_padconn,
                    top_width=w_padconn, top_height=w_padconn,
                )
            )
            via1_m3bb_unplaced = via1_d.bounds(prim=m3)
            via1_x = struct_pinbb.left - via1_m3bb_unplaced.left
            via1_y = bottom - via1_m3bb_unplaced.top
            via1_d.place(origin=_geo.Point(x=via1_x, y=via1_y))
            via1_m2bb_placed = via1_d.bounds(prim=m2)

            shape = _geo.MultiPath(
                _geo.Start(point=via1_m2bb_placed.center, width=w_padconn),
                _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
                _geo.GoToX(frame_pinbb.right),
            )
            c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_wl
        net = nets["noco_wl"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoUp(0.5*struct_pinbb.height + 1.25*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_bl
        net = nets["noco_bl"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 1.25*w_padconn),
            _geo.GoDown(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_bl_n
        net = nets["noco_bl_n"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 1.25*w_padconn),
            _geo.GoUp(0.25*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_vdd
        net = nets["co_vdd"]

        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        if struct_pinbb.center.x < vssco_m3pinbb.center.x:
            frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)

            shape = _geo.MultiPath(
                _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
                _geo.GoDown(0.5*struct_pinbb.height + 0.5*w_padconn),
                _geo.GoLeft(0.75*w_padconn),
                _geo.SetWidth(w_padconn),
                _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
                _geo.GoToX(frame_pinbb.right),
            )
            c2l.new_wire(net=net, wire=m3, shape=shape)
        else:
            frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)

            bottom = struct_pinbb.bottom - 0.25*w_padconn
            shape = _geo.Rect.from_rect(rect=struct_pinbb, bottom=bottom)
            c2l.new_wire(net=net, wire=m3, shape=shape)

            via1_d = c2l.new_wire(
                net=net, wire=via2, wire_params=dict(
                    space=3*via2.min_space, bottom_width=w_padconn, bottom_height=w_padconn,
                    top_width=w_padconn, top_height=w_padconn,
                ),
            )
            via1_m3bb_unplaced = via1_d.bounds(prim=m3)
            via1_x = struct_pinbb.left - via1_m3bb_unplaced.left
            via1_y = bottom - via1_m3bb_unplaced.top
            via1_d.place(origin=_geo.Point(x=via1_x, y=via1_y))
            via1_m2bb_placed = via1_d.bounds(prim=m2)

            shape = _geo.MultiPath(
                _geo.Start(point=via1_m2bb_placed.center, width=w_padconn),
                _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
                _geo.GoToX(frame_pinbb.right),
            )
            c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bl
        net = nets["co_bl"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 0.25*w_padconn),
            _geo.GoDown(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bl_n
        net = nets["co_bl_n"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoLeft(0.5*struct_pinbb.width + 0.25*w_padconn),
            _geo.GoDown(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bit
        net = nets["co_bit"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoDown(0.5*struct_pinbb.height + 0.25*w_padconn),
            _geo.GoToX(co_d.left - 1.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_wl
        net = nets["co_wl"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        # Need special handling here as pin is not a straight line
        struct_pinbb: Optional[_geo.RectangularT] = None
        for shape in co_d.filter_shapes(prim=m3.pin, net=net, depth=1, split=True):
            bb = shape.bounds
            if (struct_pinbb is None) or (bb.top > struct_pinbb.top):
                struct_pinbb = bb
        assert struct_pinbb is not None
        co_wl_pinbb = struct_pinbb

        co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoToY(co_d.top + 0.25*w_padconn),
            _geo.GoRight(0.75*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bit_n
        net = nets["co_bit_n"]

        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        if struct_pinbb.center.x < co_wl_pinbb.center.x:
            frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)

            shape = _geo.MultiPath(
                _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
                _geo.GoToY(co_d.top + 0.25*w_padconn),
                _geo.GoLeft(0.75*w_padconn),
                _geo.SetWidth(w_padconn),
                _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
                _geo.GoToX(frame_pinbb.right),
            )
            c2l.new_wire(net=net, wire=m3, shape=shape)
        else:
            frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)

            via2_d = c2l.new_wire(
                net=net, wire=via2, wire_params=dict(
                    rows=3, bottom_enclosure="tall", top_enclosure="tall",
                ),
            )
            via2_m3bb_unplaced = via2_d.bounds(prim=m3)
            via2_x = struct_pinbb.center.x
            via2_y = co_d.top - via2_m3bb_unplaced.bottom
            via2_d.place(origin=_geo.Point(x=via2_x, y=via2_y))
            via2_m2bb_placed = via2_d.bounds(prim=m2)

            via2_d.extend_bb(prim=m3, bottom=co_d, extend_over=False)

            shape = _geo.MultiPath(
                _geo.Start(point=via2_m2bb_placed.center, width=via2_m2bb_placed.width),
                _geo.GoToY(co_d.top + 0.25*w_padconn),
                _geo.GoLeft(0.75*w_padconn),
                _geo.SetWidth(w_padconn),
                _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
                _geo.GoToX(frame_pinbb.right),
            )
            c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)


class DP8TTestStructFrame(_OnDemandCell):
    def __init__(self, *,
        name: str, padframe: PadFrame,
        fab: DP8TFactory, rows: int, columns: int,
    ):
        super().__init__(name=name)
        self._padframe = padframe
        self._fab = fab
        self._rows = rows
        self._columns = columns

    @property
    def padframe(self) -> PadFrame:
        return self._padframe
    @property
    def fab(self) -> DP8TFactory:
        return self._fab
    @property
    def rows(self) -> int:
        return self._rows
    @property
    def columns(self) -> int:
        return self._columns

    def _create_circuit_(self):
        padframe = self._padframe
        fab = self._fab
        rows = self._rows
        columns = self._columns

        ckt = self.new_circuit()

        # Instantiate subcells
        frame_inst = ckt.instantiate(padframe, name="frame")

        cell = fab.testbitarray(rows=rows, columns=columns, connect_out=False)
        noco_inst = ckt.instantiate(cell, name="testarray_noco")

        cell = fab.testbitarray(rows=rows, columns=columns, connect_out=True)
        co_inst = ckt.instantiate(cell, name="testarray_co")

        # Create nets + connect to ports of instantiated cells
        ckt.new_net(name="vss", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=0, col=1)],
            noco_inst.ports["vss"],
            frame_inst.ports[padframe.port_name(row=4, col=1)],
            co_inst.ports["vss"],
        ))
        ckt.new_net(name="noco_vdd", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=0, col=0)],
            noco_inst.ports["vdd"],
        ))
        ckt.new_net(name="noco_wl1", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=1, col=0)],
            noco_inst.ports["wl1"],
        ))
        ckt.new_net(name="noco_wl2", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=2, col=0)],
            noco_inst.ports["wl2"],
        ))
        ckt.new_net(name="noco_bl1", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=1, col=1)],
            noco_inst.ports["bl1"],
        ))
        ckt.new_net(name="noco_bl1_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=2, col=1)],
            noco_inst.ports["bl1_n"],
        ))
        ckt.new_net(name="noco_bl2", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=3, col=0)],
            noco_inst.ports["bl2"],
        ))
        ckt.new_net(name="noco_bl2_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=3, col=1)],
            noco_inst.ports["bl2_n"],
        ))
        ckt.new_net(name="co_vdd", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=4, col=0)], co_inst.ports["vdd"],
        ))
        ckt.new_net(name="co_bit", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=5, col=0)],
            co_inst.ports["bit"],
        ))
        ckt.new_net(name="co_bit_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=6, col=0)],
            co_inst.ports["bit_n"],
        ))
        ckt.new_net(name="co_wl1", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=7, col=0)],
            co_inst.ports["wl1"],
        ))
        ckt.new_net(name="co_wl2", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=8, col=0)],
            co_inst.ports["wl2"],
        ))
        ckt.new_net(name="co_bl1", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=5, col=1)],
            co_inst.ports["bl1"],
        ))
        ckt.new_net(name="co_bl1_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=6, col=1)],
            co_inst.ports["bl1_n"],
        ))
        ckt.new_net(name="co_bl2_n", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=7, col=1)],
            co_inst.ports["bl2_n"],
        ))
        ckt.new_net(name="co_bl2", external=True, childports=(
            frame_inst.ports[padframe.port_name(row=8, col=1)],
            co_inst.ports["bl2"],
        ))

        # Unconnected pads
        for row, col in (
            (9, 0),
            (9, 1),
        ):
            port_name = padframe.port_name(row=row, col=col)
            ckt.new_net(
                name=f"NoConn_{port_name}", external=False,
                childports=frame_inst.ports[port_name],
            )

    def _create_layout_(self):
        padframe_cell = self._padframe

        w_padconn = 10.0

        m2 = cast(_prm.MetalWire, prims["Metal2"])
        m3 = cast(_prm.MetalWire, prims["Metal3"])

        passiv = cast(_prm.PadOpening, prims["Passiv"])

        ckt = self.circuit
        nets = ckt.nets

        c2l = self.new_circuit2layout()

        frame_d = c2l.instlayout_data["frame"]
        frame_d.place(origin=_geo.origin)

        array_x = padframe_cell.pitchx - 20.0

        noco_d = c2l.instlayout_data["testarray_noco"]
        noco_y = padframe_cell.pitchy + 0.5*w_padconn
        noco_d.place(origin=_geo.Point(x=array_x, y=noco_y), rotation=_geo.Rotation.R90)

        co_d = c2l.instlayout_data["testarray_co"]
        co_y = 6*padframe_cell.pitchy + 40 + - 0.5*co_d.width
        co_d.place(origin=_geo.Point(x=array_x, y=co_y), rotation=_geo.Rotation.R90)

        # vss
        net = nets["vss"]

        vssframe_m3pinbbs = tuple(
            shape.bounds for shape in frame_d.filter_shapes(
                prim=m3.pin, net=net, depth=1, split=True,
            )
        )
        bot1 = vssframe_m3pinbbs[0].bottom
        bot2 = vssframe_m3pinbbs[1].bottom
        if bot1 < bot2:
            vssframe_m3pinbb_bot = vssframe_m3pinbbs[0]
            vssframe_m3pinbb_top = vssframe_m3pinbbs[1]
        else:
            vssframe_m3pinbb_bot = vssframe_m3pinbbs[1]
            vssframe_m3pinbb_top = vssframe_m3pinbbs[0]

        vssnoco_m3pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)
        vssco_m3pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        assert abs(vssnoco_m3pinbb.center.x - vssco_m3pinbb.center.x) < _geo.epsilon
        # TODO: support use of GoTo(X|Y) after a Knot.
        shape = _geo.MultiPath(
            _geo.Start(
                point=_geo.Point(
                    x=vssframe_m3pinbb_bot.left,
                    y=(vssframe_m3pinbb_bot.top - 0.5*w_padconn),
                ),
                width=w_padconn,
            ),
            _geo.GoToX(vssnoco_m3pinbb.center.x),
            _geo.SetWidth(vssnoco_m3pinbb.width),
            _geo.GoToY(vssframe_m3pinbb_top.center.y),
            _geo.Knot(
                right=(
                    _geo.SetWidth(w_padconn),
                    # _geo.GoToX(vssco_m3pinbb.left),
                    _geo.GoRight(vssframe_m3pinbb_top.left - vssnoco_m3pinbb.center.x),
                ),
                # up=_geo.GoToY(vssco_m3pinbb.bottom),
                up=_geo.GoUp(vssco_m3pinbb.bottom - vssframe_m3pinbb_top.center.y),
            )
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_vdd
        net = nets["noco_vdd"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoDown(0.5*struct_pinbb.height + 0.25*w_padconn),
            _geo.GoLeft(0.75*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_wl1
        net = nets["noco_wl1"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoUp(0.5*struct_pinbb.height + 1.25*w_padconn),
            _geo.GoLeft(0.25*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_wl2
        net = nets["noco_wl2"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoUp(0.5*struct_pinbb.height + 2.0*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_bl1
        net = nets["noco_bl1"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 0.25*w_padconn),
            _geo.GoDown(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_bl1_n
        net = nets["noco_bl1_n"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 0.75*w_padconn),
            _geo.GoUp(0.25*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_bl2
        net = nets["noco_bl2"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoLeft(0.5*struct_pinbb.width + 2.25*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # noco_bl2_n
        net = nets["noco_bl2_n"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = noco_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoLeft(0.5*struct_pinbb.width + 0.75*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_vdd
        net = nets["co_vdd"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoDown(0.5*struct_pinbb.height + 0.75*w_padconn),
            _geo.GoLeft(0.75*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bit
        net = nets["co_bit"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoDown(0.5*struct_pinbb.height + 0.5*w_padconn),
            _geo.GoLeft(1.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bit_n
        net = nets["co_bit_n"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoDown(0.5*struct_pinbb.height + 0.25*w_padconn),
            _geo.GoLeft(2.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_wl1
        net = nets["co_wl1"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoToY(co_d.top + 0.25*w_padconn),
            _geo.GoLeft(1.75*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_wl2
        net = nets["co_wl2"]

        frame_pinbb = frame_d.bounds(prim=m3.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m3.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.width),
            _geo.GoToY(co_d.top + 0.5*w_padconn),
            _geo.GoLeft(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.right),
        )
        c2l.new_wire(net=net, wire=m3, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bl1
        net = nets["co_bl1"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 0.25*w_padconn),
            _geo.GoDown(w_padconn),
            _geo.GoRight(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.top - 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bl1_n
        net = nets["co_bl1_n"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bl2_n
        net = nets["co_bl2_n"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoRight(0.5*struct_pinbb.width + 0.25*w_padconn),
            _geo.GoUp(w_padconn),
            _geo.GoRight(0.5*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)

        #
        # co_bl2
        net = nets["co_bl2"]

        frame_pinbb = frame_d.bounds(prim=m2.pin, net=net, depth=1)
        struct_pinbb = co_d.bounds(prim=m2.pin, net=net, depth=1)

        shape = _geo.MultiPath(
            _geo.Start(point=struct_pinbb.center, width=struct_pinbb.height),
            _geo.GoLeft(0.5*struct_pinbb.width + 0.75*w_padconn),
            _geo.SetWidth(w_padconn),
            _geo.GoToY(frame_pinbb.bottom + 0.5*w_padconn),
            _geo.GoToX(frame_pinbb.left),
        )
        c2l.new_wire(net=net, wire=m2, shape=shape)

        for shape in frame_d.filter_shapes(prim=passiv.pin, net=net, depth=1):
            c2l.new_wire(net=net, wire=passiv, shape=shape, pin=True)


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
