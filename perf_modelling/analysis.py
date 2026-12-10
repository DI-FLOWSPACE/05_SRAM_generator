from pathlib import Path
import pickle
import numpy as _np
from typing import Optional, Any

import spicelib as _spi

from config import *


__all__ = [
    "cross",
    "nonovl_results", "nonovl_analyze", "nonovl_analyze_all",
    "rowdec_results", "rowdec_analyze", "rowdec_analyze_all",
    "wldriver_results", "wldriver_analyze", "wldriver_analyze_all",
    "colperiph_results", "colperiph_analyze", "colperiph_analyze_all",
    "bllength_results", "bllength_analyze", "bllength_analyze_all",
    "analyze_all",
]


_data_dir = Path("data")


def cross(*, time: _np.ndarray, trace: _np.ndarray, v: float) -> _np.ndarray:
    "Compute times at which point the trace crosses a certain value"
    idx = _np.where(_np.diff(_np.sign(trace - v)))[0]

    v_idx0 = trace[idx]
    v_idx1 = trace[idx + 1]
    t_idx0 = time[idx]
    t_idx1 = time[idx + 1]

    return t_idx0 + (t_idx1 - t_idx0)*(v - v_idx0)/(v_idx1 - v_idx0)


# nonovl

_nonovl_dtype = _np.dtype([
    ('d_2stages_first', _np.float64),
    ('d_clk2stage0_first', _np.float64),
    ('d_clk2stage1_first', _np.float64),
    ('d_2stages_second', _np.float64),
    ('d_clk2stage0_second', _np.float64),
    ('d_clk2stage1_second', _np.float64),
])
def nonovl_analyze(*, stages: int, corner: str):
    rawfile = _spi.RawRead(f"./raw/{nonovl_tb_name(stages=stages)}_{corner}.raw")
    t = rawfile.get_wave("time")*1e9
    vdd = rawfile.get_wave("v(vdd)")[-1]
    clk = rawfile.get_wave("v(clk)")
    # look only at the first four stages
    firststages = tuple(
        rawfile.get_wave(f"v(firststage[{n}])")
        for n in range(stages + 1)
    )
    secondstages = tuple(
        rawfile.get_wave(f"v(secondstage[{n}])")
        for n in range(stages + 1)
    )

    # First crossing is removed at that seems to systematically give higher values
    clk_cross = cross(time=t, trace=clk, v=0.5*vdd)[1:]
    firststage_cross = tuple(
        cross(time=t, trace=stage, v=0.5*vdd)[1:]
        for stage in firststages
    )
    secondstage_cross = tuple(
        cross(time=t, trace=stage, v=0.5*vdd)[1:]
        for stage in secondstages
    )

    # Look at delay in firststage for rising edge of clock
    d_clk2firststage0s = (firststage_cross[0] - clk_cross)[1::2]
    d_clk2firststage1s = (firststage_cross[1] - clk_cross)[1::2]
    d_firststage2to4s = (
        (firststage_cross[4] - firststage_cross[2])
        if stages >= 4
        else (firststage_cross[2] - firststage_cross[0])
    )

    d_2firststage = (float(_np.mean(d_firststage2to4s)))
    d_clk2firststage0 = (float(_np.mean(d_clk2firststage0s)))
    d_clk2firststage1 = (float(_np.mean(d_clk2firststage1s)))

    # Look at delay in secondstage for falling edge of clock
    d_clk2secondstage0s = (secondstage_cross[0] - clk_cross)[0::2]
    d_clk2secondstage1s = (secondstage_cross[1] - clk_cross)[0::2]
    d_secondstage2to4s = (
        (secondstage_cross[4] - secondstage_cross[2])
        if stages >= 4
        else (secondstage_cross[2] - secondstage_cross[0])
    )

    d_2secondstage = float(_np.mean(d_secondstage2to4s))
    d_clk2secondstage0 = float(_np.mean(d_clk2secondstage0s))
    d_clk2secondstage1 = float(_np.mean(d_clk2secondstage1s))

    return _np.array(
        (
            d_2firststage, d_clk2firststage0, d_clk2firststage1,
            d_2secondstage, d_clk2secondstage0, d_clk2secondstage1,
        ), dtype=_nonovl_dtype,
    )


_nonovl_file = _data_dir.joinpath("nonovl.pkl")
_nonovl_results: Optional[_np.ndarray] = None
_nonovl_shape = (len(nonovl_stagess), len(corners))
def nonovl_analyze_all():
    global _nonovl_results

    _nonovl_results = _np.ndarray(_nonovl_shape, dtype=_nonovl_dtype)
    for n_stages, stages in enumerate(nonovl_stagess):
        for n_corner, corner in enumerate(corners):
            _nonovl_results[n_stages, n_corner] = nonovl_analyze(stages=stages, corner=corner)
    _data_dir.mkdir(exist_ok=True)
    with _nonovl_file.open("wb") as f:
        pickle.dump(_nonovl_results, f)


# rowdec

_rowdec_dtype = _np.dtype([
    ("d_clk2wln0_rise", _np.float64),
    ("d_clk2wln0_fall", _np.float64),
    ("d_clk2wlnm1_rise", _np.float64),
    ("d_clk2wlnm1_fall", _np.float64),
    ("d_wlen2wln0_rise", _np.float64),
    ("d_wlen2wln0_fall", _np.float64),
    ("d_wlen2wlnm1_rise", _np.float64),
    ("d_wlen2wlnm1_fall", _np.float64),
    ("trise_clk", _np.float64),
    ("tfall_clk", _np.float64),
    ("trise_wlen", _np.float64),
    ("tfall_wlen", _np.float64),
])
def rowdec_analyze(*, grouping: tuple[int, int], buf_drive: int, corner: str):
    g0, g1 = grouping
    lines = (2**g0)*(2**g1)
    rawfile = _spi.RawRead(f"./raw/{rowdec_tb_name(group=grouping, buf_drive=buf_drive)}_{corner}.raw")

    t = rawfile.get_wave("time")*1e9
    # Get vdd value from data as last value of vdd
    vdd = round(rawfile.get_wave("v(vdd)")[-1], 6)
    clk_pre1 = rawfile.get_wave("v(clk_pre1)")
    clk = rawfile.get_wave("v(clk)")
    wlen_pre1 = rawfile.get_wave("v(wlen_pre1)")
    wlen = rawfile.get_wave("v(wl_en)")
    wln0 = rawfile.get_wave("v(wl_n[0])")
    wlnm1 = rawfile.get_wave(f"v(wl_n[{lines - 1}])")

    # State of wl may be random at the start so only keep certain
    # amount of crossings for the wl
    cross_clk_pre1 = cross(time=t, trace=clk_pre1, v=0.5*vdd)
    cross_clk_20p = cross(time=t, trace=clk, v=0.2*vdd)
    cross_clk_80p = cross(time=t, trace=clk, v=0.8*vdd)
    cross_wlen_pre1 = cross(time=t, trace=wlen_pre1, v=0.5*vdd)
    cross_wlen_20p = cross(time=t, trace=wlen, v=0.2*vdd)
    cross_wlen_80p = cross(time=t, trace=wlen, v=0.8*vdd)
    cross_wl0 = cross(time=t, trace=wln0, v=0.5*vdd)[-5:]
    cross_wlm1 = cross(time=t, trace=wlnm1, v=0.5*vdd)[-2:]

    d_clk2wln0rise = cross_wl0[0] - cross_clk_pre1[2]
    d_clk2wlnm1fall = cross_wlm1[0] - cross_clk_pre1[2]
    d_clk2wln0fall = cross_wl0[1] - cross_clk_pre1[4]
    d_clk2wlnm1rise = cross_wlm1[1] - cross_clk_pre1[4]
    d_wlen2wln0rise = cross_wl0[-2] - cross_wlen_pre1[-2]
    d_wlen2wln0fall = cross_wl0[-1] - cross_wlen_pre1[-1]
    d_wlen2wlnm1rise = cross_wlm1[-2] - cross_wlen_pre1[-2]
    d_wlen2wlnm1fall = cross_wlm1[-1] - cross_wlen_pre1[-1]

    tr_clk = cross_clk_80p[2] - cross_clk_20p[2]
    tf_clk = cross_clk_20p[3] - cross_clk_80p[3]
    tr_wlen = cross_wlen_80p[1] - cross_wlen_20p[1]
    tf_wlen = cross_wlen_20p[2] - cross_wlen_80p[2]

    return _np.array(
        (
            d_clk2wln0rise, d_clk2wln0fall, d_clk2wlnm1rise, d_clk2wlnm1fall,
            d_wlen2wln0rise, d_wlen2wln0fall, d_wlen2wlnm1rise, d_wlen2wlnm1fall,
            tr_clk, tf_clk, tr_wlen, tf_wlen,
        ), dtype=_rowdec_dtype,
    )


_rowdec_file = _data_dir.joinpath("rowdec.pkl")
_rowdec_results: Optional[_np.ndarray] = None
_rowdec_shape = (len(rowdec_groups), len(rowdec_buf_drives), len(corners))
def rowdec_analyze_all():
    global _rowdec_results

    print("Analyzing row decoder simulation output")
    _rowdec_results = _np.ndarray(_rowdec_shape, dtype=_rowdec_dtype)
    for n_group, group in enumerate(rowdec_groups):
        print(f"Decoder address group={group}")
        for n_drive, buf_drive in enumerate(rowdec_buf_drives):
            for n_corner, corner in enumerate(corners):
                _rowdec_results[n_group, n_drive, n_corner] = rowdec_analyze(grouping=group, buf_drive=buf_drive, corner=corner)
    print("Done.")
    _data_dir.mkdir(exist_ok=True)
    with _rowdec_file.open("wb") as f:
        pickle.dump(_rowdec_results, f)


# wldriver

_wldriver_dtype = _np.dtype([
    ("d_wln2wl", _np.float64),
    ("d_wln2bl", _np.float64),
    ("d_wlen2wl", _np.float64),
    ("d_wlen2bl", _np.float64),
    ("trise_wl", _np.float64),
    ("tfall_wl", _np.float64),
    ("trise_wln", _np.float64),
    ("tfall_wln", _np.float64),
])
def wldriver_analyze(*, wl_drive: int, columns: int, corner: str):
    rawfile = _spi.RawRead(f"./raw/{wldriver_tb_name(wl_drive=wl_drive, columns=columns)}_{corner}.raw")
    t = rawfile.get_trace("time").get_wave()*1e9
    vdd = rawfile.get_trace("v(vdd)").get_wave()[-1]
    wl_en = rawfile.get_trace("v(wl_en)").get_wave()
    wl_n = rawfile.get_trace("v(wl_n)").get_wave()
    wl = rawfile.get_trace("v(wl)").get_wave()
    bl0 = rawfile.get_trace("v(bl[0])").get_wave()
    bln0 = rawfile.get_trace("v(bl_n[0])").get_wave()

    wl_en_cross_50p = cross(time=t, trace=wl_en, v=0.5*vdd)[-6:]
    wl_n_cross_20p = cross(time=t, trace=wl_n, v=0.2*vdd)[-6:]
    wl_n_cross_50p = cross(time=t, trace=wl_n, v=0.5*vdd)[-6:]
    wl_n_cross_80p = cross(time=t, trace=wl_n, v=0.8*vdd)[-6:]
    wl_cross_20p = cross(time=t, trace=wl, v=0.2*vdd)[-6:]
    wl_cross_50p = cross(time=t, trace=wl, v=0.5*vdd)[-6:]
    wl_cross_80p = cross(time=t, trace=wl, v=0.8*vdd)[-6:]
    bl0_cross_90p = cross(time=t, trace=bl0, v=0.9*vdd)[-6:]
    bln0_cross_90p = cross(time=t, trace=bln0, v=0.5*vdd)[-6:]
    assert len(bln0_cross_90p) == 0

    d_wlen2wl = wl_cross_50p[1] - wl_en_cross_50p[1]
    d_wlen2bl = bl0_cross_90p[2] - wl_en_cross_50p[2]
    d_wln2wl = wl_cross_50p[-4] - wl_n_cross_50p[-4]
    d_wln2bl = bl0_cross_90p[2] - wl_n_cross_50p[2]
    tr_wln = wl_n_cross_80p[3] - wl_n_cross_20p[3]
    tf_wln = wl_n_cross_20p[2] - wl_n_cross_80p[2]
    tr_wl = wl_cross_80p[2] - wl_cross_20p[2]
    tf_wl = wl_cross_20p[3] - wl_cross_80p[3]

    return _np.array(
        (d_wln2wl, d_wln2bl, d_wlen2wl, d_wlen2bl, tr_wl, tf_wl, tr_wln, tf_wln),
        dtype=_wldriver_dtype,
    )


_wldriver_file = _data_dir.joinpath("wldriver.pkl")
_wldriver_results: Optional[_np.ndarray] = None
_wldriver_shape = (len(wldriver_buf_drives), len(wldriver_columnss), len(corners))
def wldriver_analyze_all():
    global _wldriver_results

    print("Processing results for word line driver simulations")
    _wldriver_results = _np.ndarray(_wldriver_shape, dtype=_wldriver_dtype)
    for n_cols, columns in enumerate(wldriver_columnss):
        print(f"columns: {columns}")
        for n_drive, wl_drive in enumerate(wldriver_buf_drives):
            for n_corner, corner in enumerate(corners):
                _wldriver_results[n_drive, n_cols, n_corner] = wldriver_analyze(wl_drive=wl_drive, columns=columns, corner=corner)
    print("Done.")
    _data_dir.mkdir(exist_ok=True)
    with _wldriver_file.open("wb") as f:
        pickle.dump(_wldriver_results, f)


# colperiph

_colperiph_dtype = _np.dtype([
    ("d_clk2mux0_rise", _np.float64),
    ("d_clk2mux0_fall", _np.float64),
    ("d_clk2muxm1_rise", _np.float64),
    ("d_clk2muxm1_fall", _np.float64),
    ("trise_mux0", _np.float64),
    ("tfall_mux0", _np.float64),
    ("trise_muxm1", _np.float64),
    ("tfall_muxm1", _np.float64),
    ("d_pcnpre2pcn_rise", _np.float64),
    ("d_pcnpre2pcn_fall", _np.float64),
    ("trise_pcn", _np.float64),
    ("tfall_pcn", _np.float64),
    ("trise_pcnpre1", _np.float64),
    ("tfall_pcnpre1", _np.float64),
])
def colperiph_analyze(*, bits: int, colmux: int, pc_w: float, n_inst: int, buf_drive: int, corner: str):
    tb_name = colperiph_tb_name(bits=bits, colmux=colmux, pc_w=pc_w, n_inst=n_inst, buf_drive=buf_drive)
    rawfile = _spi.RawRead(f"./raw/{tb_name}_{corner}.raw")
    t = rawfile.get_trace("time").get_wave()*1e9
    vdd = rawfile.get_trace("v(vdd)").get_wave()[-1]

    prechargen_pre1 = rawfile.get_trace("v(prechargen_pre1)").get_wave()
    clk = rawfile.get_trace("v(clk)").get_wave()
    precharge_n = rawfile.get_trace("v(precharge_n)").get_wave()

    mux0 = rawfile.get_trace("v(mux[0])").get_wave()
    muxm1 = rawfile.get_trace(f"v(mux[{colmux - 1}])").get_wave()

    cross_clk = cross(time=t, trace=clk, v=0.5*vdd)
    cross_mux0_20p = cross(time=t, trace=mux0, v=0.2*vdd)
    cross_mux0_50p = cross(time=t, trace=mux0, v=0.5*vdd)
    cross_mux0_80p = cross(time=t, trace=mux0, v=0.8*vdd)
    cross_muxm1_20p = cross(time=t, trace=muxm1, v=0.2*vdd)
    cross_muxm1_50p = cross(time=t, trace=muxm1, v=0.5*vdd)
    cross_muxm1_80p = cross(time=t, trace=muxm1, v=0.8*vdd)

    cross_prechargen_pre1_20p = cross(time=t, trace=prechargen_pre1, v=0.2*vdd)
    cross_prechargen_pre1_50p = cross(time=t, trace=prechargen_pre1, v=0.5*vdd)
    cross_prechargen_pre1_80p = cross(time=t, trace=prechargen_pre1, v=0.8*vdd)
    cross_precharge_n_20p = cross(time=t, trace=precharge_n, v=0.2*vdd)
    cross_precharge_n_50p = cross(time=t, trace=precharge_n, v=0.5*vdd)
    cross_precharge_n_80p = cross(time=t, trace=precharge_n, v=0.8*vdd)

    try:
        d_clk2mux0_fall = cross_mux0_50p[-2] - cross_clk[2]
        tf_mux0 = cross_mux0_20p[-2] - cross_mux0_80p[-2]
        d_clk2mux0_rise = cross_mux0_50p[-1] - cross_clk[4]
        tr_mux0 = cross_mux0_80p[-1] - cross_mux0_20p[-1]
        d_clk2muxm1_fall = cross_muxm1_50p[-1] - cross_clk[4]
        tf_muxm1 = cross_muxm1_20p[-1] - cross_muxm1_80p[-1]
        d_clk2muxm1_rise = cross_muxm1_50p[-2] - cross_clk[2]
        tr_muxm1 = cross_muxm1_80p[-2] - cross_muxm1_20p[-2]
    except:
        d_clk2mux0_fall = d_clk2mux0_rise = d_clk2muxm1_fall = d_clk2muxm1_rise = _np.nan
        tf_mux0 = tr_mux0 = tf_muxm1 = tr_muxm1 = _np.nan

    try:
        d_pcnpre2pcn_rise = cross_precharge_n_50p[0] - cross_prechargen_pre1_50p[0]
        tr_pcn = cross_precharge_n_80p[0] - cross_precharge_n_20p[0]
        tr_pcnpre1 = cross_prechargen_pre1_80p[0] - cross_prechargen_pre1_20p[0]
        d_pcnpre2pcn_fall = cross_precharge_n_50p[1] - cross_prechargen_pre1_50p[1]
        tf_pcn = cross_precharge_n_20p[1] - cross_precharge_n_80p[1]
        tf_pcnpre1 = cross_prechargen_pre1_20p[1] - cross_prechargen_pre1_80p[1]
    except:
        d_pcnpre2pcn_fall = tf_pcn = tf_pcnpre1 = _np.nan
        d_pcnpre2pcn_rise = tr_pcn = tr_pcnpre1 = _np.nan

    return _np.array(
        (
            d_clk2mux0_rise, d_clk2mux0_fall, d_clk2muxm1_rise, d_clk2muxm1_fall,
            tr_mux0, tf_mux0, tr_muxm1, tf_muxm1,
            d_pcnpre2pcn_rise, d_pcnpre2pcn_fall, tr_pcn, tf_pcn,
            tr_pcnpre1, tf_pcnpre1,
        ), dtype=_colperiph_dtype,
    )


_colperiph_file = _data_dir.joinpath("colperiph.pkl")
_colperiph_results: Optional[_np.ndarray] = None
_colperiph_shape = (len(colperiph_n_insts), len(colperiph_buf_drives), len(colperiph_pc_ws), len(corners))
def colperiph_analyze_all():
    global _colperiph_results

    print("Processing column periphery simulation data")
    _colperiph_results = _np.ndarray(_colperiph_shape, dtype=_colperiph_dtype)
    for n_n_inst, n_inst in enumerate(colperiph_n_insts):
        print(f"{n_inst} instances")
        for n_drive, buf_drive in enumerate(colperiph_buf_drives):
            for n_pc_w, pc_w in enumerate(colperiph_pc_ws):
                for n_corner, corner in enumerate(corners):
                    _colperiph_results[n_n_inst, n_drive, n_pc_w, n_corner] = colperiph_analyze(
                        bits=colperiph_bits, colmux=colperiph_colmux, pc_w=pc_w, n_inst=n_inst, buf_drive=buf_drive, corner=corner,
                    )
    print("Done.")
    _data_dir.mkdir(exist_ok=True)
    with _colperiph_file.open("wb") as f:
        pickle.dump(_colperiph_results, f)


# bllength

_bllength_dtype = _np.dtype([
    ("d_wl2bl", _np.float64),
    ("d_wl2q", _np.float64),
    ("d_pcn2bl", _np.float64),
    ("tfall_bl", _np.float64),
    ("trise_bl", _np.float64),
])
def bllength_analyze(rows: int, pc_w: float, corner: str):
    rawfile = _spi.RawRead(f"./raw/{bllength_tb_name(rows=rows, pc_w=pc_w)}_{corner}.raw")
    t = rawfile.get_trace("time").get_wave()*1e9
    vdd = rawfile.get_trace("v(vdd)").get_wave()[-1]
    wl = rawfile.get_trace("v(wl[0])").get_wave()
    pcn = rawfile.get_trace("v(precharge_n)").get_wave()
    bl = rawfile.get_trace("v(bl[0])").get_wave()
    q = rawfile.get_trace("v(q[0])").get_wave()

    wl_cross = cross(time=t, trace=wl, v=0.5*vdd)
    assert len(wl_cross) == 6

    q_cross = cross(time=t, trace=q, v=0.5*vdd)
    assert len(q_cross) == 1

    pcn_cross = cross(time=t, trace=pcn, v=0.5*vdd)
    assert len(pcn_cross) == 6

    bl_cross_50p = cross(time=t, trace=bl, v=0.5*vdd)[-5:]
    bl_cross_2p = cross(time=t, trace=bl, v=0.02*vdd)[-5:]
    bl_cross_98p = cross(time=t, trace=bl, v=0.98*vdd)[-5:]

    d_wl2bl = bl_cross_50p[0] - wl_cross[0]
    d_wl2q = q_cross[0] - wl_cross[0]
    d_pcn2bl = bl_cross_50p[1] - pcn_cross[2]
    if len(bl_cross_98p) == 5:
        tfall_bl = bl_cross_50p[0] - bl_cross_98p[0]
        if len(bl_cross_2p) == 5:
            trise_bl = bl_cross_98p[1] - bl_cross_2p[1]
        else:
            trise_bl = _np.nan
    else:
        trise_bl = tfall_bl = _np.nan

    return _np.array(
        (d_wl2bl, d_wl2q, d_pcn2bl, tfall_bl, trise_bl), dtype=_bllength_dtype,
    )


_bllength_file = _data_dir.joinpath("bllength.pkl")
_bllength_results: Optional[_np.ndarray] = None
_bllength_shape = (len(bllength_rowss), len(bllength_pc_ws), len(corners))
def bllength_analyze_all():
    global _bllength_results

    print("Processing bit line length simulation data")
    _bllength_results = _np.ndarray(_bllength_shape, dtype=_bllength_dtype)
    for n_rows, rows in enumerate(bllength_rowss):
        print(f"rows: {rows}")
        for n_pc_w, pc_w in enumerate(bllength_pc_ws):
            for n_corner, corner in enumerate(corners):
                _bllength_results[n_rows, n_pc_w, n_corner] = bllength_analyze(rows=rows, pc_w=pc_w, corner=corner)
    print("Done.")
    _data_dir.mkdir(exist_ok=True)
    with _bllength_file.open("wb") as f:
        pickle.dump(_bllength_results, f)


nonovl_results: _np.ndarray
rowdec_results: _np.ndarray
wldriver_results: _np.ndarray
colperiph_results: _np.ndarray
bllength_results: _np.ndarray
def __getattr__(name: str) -> Any:
    if name == "nonovl_results":
        global _nonovl_results

        if _nonovl_results is None:
            try:
                with _nonovl_file.open("rb") as f:
                    _nonovl_results = pickle.load(f)
            except:
                pass
            if (
                (_nonovl_results is not None) and any((
                    _nonovl_results.dtype != _nonovl_dtype,
                    _nonovl_results.shape != _nonovl_shape,
                ))
            ):
                _nonovl_results = None
            if _nonovl_results is None:
                nonovl_analyze_all()
            assert _nonovl_results is not None
        return _nonovl_results
    elif name == "rowdec_results":
        global _rowdec_results

        if _rowdec_results is None:
            try:
                with _rowdec_file.open("rb") as f:
                    _rowdec_results = pickle.load(f)
            except:
                pass
            if (
                (_rowdec_results is not None) and any((
                    _rowdec_results.dtype != _rowdec_dtype,
                    _rowdec_results.shape != _rowdec_shape,
                ))
            ):
                _rowdec_results = None
            if _rowdec_results is None:
                rowdec_analyze_all()
            assert _rowdec_results is not None
        return _rowdec_results
    elif name == "wldriver_results":
        global _wldriver_results

        if _wldriver_results is None:
            try:
                with _wldriver_file.open("rb") as f:
                    _wldriver_results = pickle.load(f)
            except:
                pass
            if (
                (_wldriver_results is not None) and any((
                    _wldriver_results.dtype != _wldriver_dtype,
                    _wldriver_results.shape != _wldriver_shape,
                ))
            ):
                _wldriver_results = None
            if _wldriver_results is None:
                wldriver_analyze_all()
            assert _wldriver_results is not None
        return _wldriver_results
    elif name == "colperiph_results":
        global _colperiph_results

        if _colperiph_results is None:
            try:
                with _colperiph_file.open("rb") as f:
                    _colperiph_results = pickle.load(f)
            except:
                pass
            if (
                (_colperiph_results is not None) and any((
                    _colperiph_results.dtype != _colperiph_dtype,
                    _colperiph_results.shape != _colperiph_shape,
                ))
            ):
                _colperiph_results = None
            if _colperiph_results is None:
                colperiph_analyze_all()
            assert _colperiph_results is not None
        return _colperiph_results
    elif name == "bllength_results":
        global _bllength_results

        if _bllength_results is None:
            try:
                with _bllength_file.open("rb") as f:
                    _bllength_results = pickle.load(f)
            except:
                pass
            if (
                (_bllength_results is not None) and any((
                    _bllength_results.dtype != _bllength_dtype,
                    _bllength_results.shape != _bllength_shape,
                ))
            ):
                _bllength_results = None
            if _bllength_results is None:
                bllength_analyze_all()
            assert _bllength_results is not None
        return _bllength_results
    else:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


analyze_all = dict(
    nonovl=nonovl_analyze_all,
    rowdec=rowdec_analyze_all,
    wldriver=wldriver_analyze_all,
    colperiph=colperiph_analyze_all,
    bllength=bllength_analyze_all,
)
