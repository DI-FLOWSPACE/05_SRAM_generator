# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
from typing import Optional, cast

from pdkmaster.technology import geometry as _geo, primitive as _prm
from pdkmaster.design import Library

from c4m.flexmem import (
    NMOSSpecification, PMOSSpecification,
    SRAMCellSP6T, SP6TCellSpecification, SP6TSpecification, SP6TFactory,
)
from c4m.flexmem.common import _BitCell
from c4m.flexmem.sp6t.factory import _SP6TFactoryCell, SP6TCellT, SP6TBulkConnT

from c4m.pdk import ihpsg13g2


__all__ = ["OldSP6TFactory"]


class OldSP6TCellT(SP6TCellT):
    def __init__(self, *, fab: "SP6TFactory", name: str, connect_out: bool):
        spec = fab.spec
        cell_spec = spec.cell_spec
        cache = fab._cache

        assert spec.cell_spec.thin_layout, "Internal error"
        assert not spec.cell_spec.with_bulkconn, "Internal error"

        metal2 = cache.metal(2)
        metal3 = cache.metal(3)

        self.dc_signals = (("vss", metal3), ("vdd", metal3))
        self.wl_signals = (("wl", metal3),)
        self.bl_signals = (("bl", metal2),)

        _BitCell.__init__(self, name=name, fab=fab)

        spec = fab.spec
        SRAMCellSP6T.__init__(self,
            cktfab=fab.cktfab, name=name,
            pullup_mos=spec.pmos, pullup_params=dict(l=cell_spec.pu_spec.l, w=cell_spec.pu_spec.w),
            pulldown_mos=spec.nmos, pulldown_params=dict(l=cell_spec.pd_spec.l, w=cell_spec.pd_spec.w),
            passgate_mos=spec.nmos, passgate_params=dict(l=cell_spec.pg_spec.l, w=cell_spec.pg_spec.w),
            floating_bulk=True, connect_out=connect_out,
        )
        self.fab: SP6TFactory

        self._wl_bottom: Optional[float] = None
        self._wl_top: Optional[float] = None
        self._bl_left: Optional[float] = None
        self._bl_right: Optional[float] = None
        self._bln_left: Optional[float] = None
        self._bln_right: Optional[float] = None

    @property
    def wl_bottom(self) -> float:
        if self._wl_bottom is None:
            self.layout # Generate layout
            assert self._wl_bottom is not None
        return self._wl_bottom
    @property
    def wl_top(self) -> float:
        if self._wl_top is None:
            self.layout # Generate layout
            assert self._wl_top is not None
        return self._wl_top
    @property
    def bl_left(self) -> float:
        if self._bl_left is None:
            self.layout # Generate layout
            assert self._bl_left is not None
        return self._bl_left
    @property
    def bl_right(self) -> float:
        if self._bl_right is None:
            self.layout # Generate layout
            assert self._bl_right is not None
        return self._bl_right
    @property
    def bln_left(self) -> float:
        if self._bln_left is None:
            self.layout # Generate layout
            assert self._bln_left is not None
        return self._bln_left
    @property
    def bln_right(self) -> float:
        if self._bln_right is None:
            self.layout # Generate layout
            assert self._bln_right is not None
        return self._bln_right

    # _create_circuit_() is handled by SRAMCellSP6T

    def _create_layout_(self) -> None:
        fab = self.fab
        tech = fab.tech
        cache = fab._cache

        ckt = self.circuit
        nets = ckt.nets

        vdd = nets["vdd"]
        vss = nets["vss"]
        bl = nets["bl"]
        bl_n = nets["bl_n"]
        wl = nets["wl"]
        nwell_net = nets["nwell"]

        nwell = cache.nwell
        assert nwell is not None
        m1 = cache.metal(1)
        via1 = cache.via(1)
        m2 = cache.metal(2)
        via2 = cache.via(2)
        m3 = cache.metal(3)

        width = 2.81
        height = 1.07

        m2_w = tech.computed.min_width(primitive=m2, up=True, down=True, min_enclosure=True)
        m3_w = tech.computed.min_width(primitive=m3, up=True, down=True, min_enclosure=True)

        c2l = self.new_circuit2layout()

        dx = 0.5*width
        dy = 0.5*height

        vss1_x = dx - 0.995
        bl_x = dx - 0.50
        vdd_x = dx
        bln_x = dx + 0.50
        vss2_x = dx + 0.995

        x_nets = (
            (bl_x, bl),
            (vdd_x, vdd),
            (bln_x, bl_n),
        )
        if not self._connect_out:
            x_nets += (
                (vss1_x, vss),
                (vss2_x, vss),
            )
        for x, net in x_nets:
            shape = _geo.Rect(
                left=(x - 0.5*m2_w), bottom=0.0, right=(x + 0.5*m2_w), top=height,
            )
            c2l.new_wire(net=net, wire=m2, shape=shape, pin=True)

        wl_y = 0.5*height
        if not self._connect_out:
            shape = _geo.Rect(
                left=0.0, bottom=(wl_y - 0.5*m3_w), right=width, top=(wl_y + 0.5*m3_w),
            )
            c2l.new_wire(net=wl, wire=m3, shape=shape, pin=True)
        else:
            bit = nets["bit"]
            bit_n = nets["bit_n"]

            vssm2bottom_top = 0.0
            vssm2top_bottom = height - 0.145

            bitm1_left = dx - 1.075
            bitm1_bottom = dy - 0.25

            bitvia1_d = c2l.new_wire(
                net=bit, wire=via1, wire_params=dict(bottom_enclosure="tall", top_enclosure="tall"),
            )
            bitvia1_m1bb_unplaced = bitvia1_d.bounds(prim=m1)
            bitvia1_x = bitm1_left - bitvia1_m1bb_unplaced.left
            bitvia1_y = bitm1_bottom - bitvia1_m1bb_unplaced.bottom
            bitvia1_d.place(origin=_geo.Point(x=bitvia1_x, y=bitvia1_y))
            bitvia1_m2bb_placed = bitvia1_d.bounds(prim=m2)

            bitnvia1_x = width - bitvia1_x
            bitnvia1_y = height - bitvia1_y
            bitvia1_d = c2l.new_wire(
                net=bit_n , wire=via1, wire_params=dict(bottom_enclosure="tall", top_enclosure="tall"),
                origin=_geo.Point(x=bitnvia1_x, y=bitnvia1_y),
            )

            left = 0.5*m2_w + m2.min_space
            bottom = vssm2bottom_top + m2.min_space
            right = bl_x - 0.5*m2_w - m2.min_space
            top = vssm2top_bottom - m2.min_space
            shape = _geo.Rect(left=left, bottom=bottom, right=right, top=top)
            c2l.new_wire(net=bit, wire=m2, shape=shape)

            shape = _geo.Rect(
                left=(width - shape.right), bottom=(height - shape.top),
                right=(width - shape.left), top=(height - shape.bottom),
            )
            c2l.new_wire(net=bit_n, wire=m2, shape=shape)

            wlvia2_d = c2l.new_wire(
                net=wl, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="wide"),
                origin=_geo.Point(x=0.0, y=wl_y),
            )
            wlvia2_m3bb_placed = wlvia2_d.bounds(prim=m3)
            c2l.new_wire(
                net=wl, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="wide"),
                origin=_geo.Point(x=width, y=0.5*height),
            )

            bitvia2_d = c2l.new_wire(
                net=bit, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="tall"),
            )
            bitvia2_m2bb_unplaced = bitvia2_d.bounds(prim=m2)
            bitvia2_m3bb_unplaced = bitvia2_d.bounds(prim=m3)
            bitvia2_x = max(
                wlvia2_m3bb_placed.right + m3.min_space - bitvia2_m3bb_unplaced.left,
                bitvia1_m2bb_placed.left - bitvia2_m2bb_unplaced.left,
            )
            bitvia2_y = bitvia1_m2bb_placed.bottom - bitvia2_m2bb_unplaced.bottom
            bitvia2_d.place(origin=_geo.Point(x=bitvia2_x, y=bitvia2_y))
            bitvia2_m3bb_placed = bitvia2_d.bounds(prim=m3)

            bitnvia2_x = width - bitvia2_x
            bitnvia2_y = max(
            # Also align to bottom of m2 for bit_n via2
                bitvia2_y,
                height - vssm2top_bottom + m2.min_space - bitvia2_m2bb_unplaced.bottom,
            )
            bitnvia2_d = c2l.new_wire(
                net=bit_n, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="tall"),
                origin=_geo.Point(x=bitnvia2_x, y=bitnvia2_y),
            )
            bitnvia2_m3bb_placed = bitnvia2_d.bounds(prim=m3)

            shape = _geo.MultiPath(
                _geo.Start(
                    point=_geo.Point(x=0.0, y=wlvia2_m3bb_placed.bottom),
                    width=wlvia2_m3bb_placed.width,
                ),
                _geo.GoToY(
                    max(bitvia2_m3bb_placed.top, bitnvia2_m3bb_placed.top)
                    + m3.min_space + 0.5*m3_w
                ),
                _geo.SetWidth(m3_w),
                _geo.GoToX(width),
                _geo.SetWidth(wlvia2_m3bb_placed.width),
                _geo.GoToY(wlvia2_m3bb_placed.bottom),
            )
            c2l.new_wire(net=wl, wire=m3, shape=shape, pin=True)

            left = 0.0
            top = wlvia2_m3bb_placed.bottom - m3.min_space
            bottom = top - m3_w
            right = bitvia2_m3bb_placed.right
            shape = _geo.Rect(left=left, bottom=bottom, right=right, top=top)

            bitvia2_d.extend_bb(prim=m3, bottom=bottom)
            c2l.new_wire(net=bit, wire=m3, shape=shape, pin=True)

            shape = _geo.Rect.from_rect(
                rect=shape, left=(width - shape.right), right=(width - shape.left),
            )

            bitnvia2_d.extend_bb(prim=m3, bottom=bottom)
            c2l.new_wire(net=bit_n, wire=m3, shape=shape, pin=True)

        shape = _geo.Rect.from_size(center=_geo.Point(x=dx, y=dy), width=1.15, height=height)
        c2l.new_wire(net=nwell_net, wire=nwell, pin=True, shape=shape)

        self.set_size(width=width, height=height)


class OldSP6TBulkConnT(SP6TBulkConnT):
    def __init__(self, *, name: str, fab: "SP6TFactory"):
        super().__init__(name=name, fab=fab)

        spec = fab.spec

        assert spec.cell_spec.thin_layout, "Internal error"
        assert not spec.cell_spec.with_bulkconn, "Internal error"

    def _create_circuit_(self):
        ckt = self.new_circuit()

        # Cell only contains connection to well/bulk so no devices
        ckt.new_net(name="vdd", external=True)
        ckt.new_net(name="vss", external=True)

        ckt.new_net(name="bl", external=True)
        ckt.new_net(name="bl_n", external=True)

    def _create_layout_(self):
        fab = self.fab
        tech = fab.tech
        cache = fab._cache

        ckt = self.circuit
        vdd = ckt.nets["vdd"]
        vss = ckt.nets["vss"]
        bl = ckt.nets["bl"]
        bl_n = ckt.nets["bl_n"]

        m2 = cache.metal(2)
        via2 = cache.via(2)
        m3 = cache.metal(3)

        width = 2.81
        height = 1.02

        m2_w = tech.computed.min_width(primitive=m2, up=True, down=True, min_enclosure=True)
        m3_w = tech.computed.min_width(primitive=m2, up=True, down=True, min_enclosure=True)

        c2l = self.new_circuit2layout()

        dx = 0.5*width

        vss1_x = dx - 0.995
        bl_x = dx - 0.50
        vdd_x = dx
        bln_x = dx + 0.50
        vss2_x = dx + 0.995

        for x, net in (
            (vss1_x, vss),
            (bl_x, bl),
            (vdd_x, vdd),
            (bln_x, bl_n),
            (vss2_x, vss),
        ):
            shape = _geo.Rect(
                left=(x - 0.5*m2_w), bottom=0.0, right=(x + 0.5*m2_w), top=height,
            )
            pin = net not in (vdd, vss)
            c2l.new_wire(net=net, wire=m2, shape=shape, pin=pin)

        dcm3_w = tech.on_grid(
            0.5*(height - 2*m3.min_space), mult=2, rounding="floor",
        )
        assert dcm3_w > (m3_w - _geo.epsilon)

        vss_y = 0.25*height
        c2l.new_wire(
            net=vss, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="wide"),
            origin=_geo.Point(x=vss1_x, y=vss_y),
        )
        c2l.new_wire(
            net=vss, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="wide"),
            origin=_geo.Point(x=vss2_x, y=vss_y),
        )
        shape = _geo.Rect(
            left=0.0, bottom=(vss_y - 0.5*dcm3_w),
            right=width, top=(vss_y + 0.5*dcm3_w),
        )
        c2l.new_wire(net=vss, wire=m3, shape=shape, pin=True)

        vdd_y = 0.75*height
        c2l.new_wire(
            net=vdd, wire=via2, wire_params=dict(bottom_enclosure="tall", top_enclosure="wide"),
            origin=_geo.Point(x=vdd_x, y=vdd_y),
        )
        shape = _geo.Rect(
            left=0.0, bottom=(vdd_y - 0.5*dcm3_w),
            right=width, top=(vdd_y + 0.5*dcm3_w),
        )
        c2l.new_wire(net=vdd, wire=m3, shape=shape, pin=True)

        self.set_size(width=width, height=height)


class OldSP6TFactory(SP6TFactory):
    """Custom factory for wrap around the old SRAM cell, need support to instantiate
    the proper cell in the bitcell and the bulkconn cell.
    """
    def __init__(self, *, lib: Library):
        sramprims = ihpsg13g2.sramtech.primitives

        sramnmos = cast(_prm.MOSFET, sramprims["sg13g2_lv_nmos"])
        srampmos = cast(_prm.MOSFET, sramprims["sg13g2_lv_pmos"])
        sramprbound = cast(_prm.Auxiliary, sramprims["prBoundary"])


        # spec = SP6TSpecification(
        #     name_prefix="OldSP6T", thin_layout=True,
        #     nmos=sramnmos, pmos=srampmos,
        #     stdcellfab=ihpsg13g2.stdcellfab,
        #     pu_l=0.13, pu_w=0.15, pd_l=0.13, pd_w=0.30, pg_l=0.13, pg_w=0.30,
        #     bulkconn_in_bitcell=False, cell_toppolyconn=True,
        #     precharge_w=0.50, colmux_w=4.00, writedrive_w=4.00,
        #     wldrive_nmos_w=0.50, wldrive_pmos_w=1.00,
        #     prbound=sramprbound,
        #     rows_between_bulkconn=16,
        # )
        spec = SP6TSpecification(
            nmos=sramnmos, pmos=srampmos,
            stdcellfab=ihpsg13g2.stdcellfab,
            cell_spec=SP6TCellSpecification(
                pu_spec=PMOSSpecification(w=0.30), pd_spec=NMOSSpecification(w=0.30),
                pg_spec=NMOSSpecification(w=0.30),
                thin_layout=True, with_bulkconn=False, rows_between_bulkconn=16,
                layoutfab=ihpsg13g2.sramlayoutfab, marker=None,
            ),
            prbound=sramprbound,
        )

        super().__init__(
            lib=lib, spec=spec,
            cktfab=ihpsg13g2.sramcktfab, layoutfab=ihpsg13g2.sramlayoutfab,
            name_prefix="OldSP6T",
        )

    def bitcell(self) -> OldSP6TCellT:
        return self.getcreate_cell(name=f"Cell", cell_class=OldSP6TCellT, connect_out=False)

    def bitcell_connect_out(self) -> OldSP6TCellT:
        return self.getcreate_cell(name=f"CellConnectOut", cell_class=OldSP6TCellT, connect_out=True)

    def bulkconn(self) -> OldSP6TBulkConnT:
        return self.getcreate_cell(name="BulkConn", cell_class=OldSP6TBulkConnT)

    def block(self, *_, words: int, word_size: int, we_size: int = 1, cell_name: str | None = None, **child_kwargs):
        raise NotImplementedError
