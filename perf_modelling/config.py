from itertools import product

tbs: dict[str, tuple[str, ...]] = {}

corners = ("lvmos_ss", "lvmos_tt", "lvmos_ff")

pc_ws = (0.3, 0.4, 0.5, 0.75, 1.0)

bitarray_rowss: tuple[int] = tuple(2**n for n in range(4, 10 + 1))
bitarray_columnss: tuple[int] = tuple(2**n for n in range(4, 10 + 1))

nonovl_stagess = range(2, 13, 2)
def nonovl_tb_name(*, stages: int) -> str:
    return f"SP6TNonOvlClock_{stages}S1R_tb"
tbs["nonovl"] = tuple(nonovl_tb_name(stages=stages) for stages in nonovl_stagess)

rowdec_groups = ((3, 2), (3, 3), (3, 4))
rowdec_buf_drives = (1, 2, 3, 4)
rowdec_viariations = tuple(product(rowdec_groups, rowdec_buf_drives))
def rowdec_tb_name(*, group: tuple[int, int], buf_drive: int) -> str:
    g0, g1 = group
    return f"SP6TRowDec_PD{g0}B{g1}B_PAG{g0}B{g1}B0_buf_x{buf_drive}_tb"
tbs["rowdec"] = tuple(
    rowdec_tb_name(group=group, buf_drive=buf_drive)
    for group, buf_drive in rowdec_viariations
)

wldriver_buf_drives = (2, 4, 6, 8, 12, 16)
wldriver_columnss = bitarray_columnss
wldriver_variations = tuple(product(wldriver_buf_drives, wldriver_columnss))
def wldriver_tb_name(*, wl_drive: int, columns: int) -> str:
    return f"SP6TWLDriver_N26L{50*wl_drive}WP26L{100*wl_drive}W_SP6TArray_4X{columns}BC_conn_tb"
tbs["wldriver"] = tuple(
    wldriver_tb_name(wl_drive=wl_drive, columns=columns)
    for wl_drive, columns in wldriver_variations
)

colperiph_bits = 2
colperiph_colmux = 4
colperiph_n_insts = (1, 2, 4, 8, 12, 16, 24, 32)
colperiph_pc_ws = pc_ws
colperiph_buf_drives = (1, 2, 3, 4)
colperiph_variations = tuple(
    (colperiph_bits, colperiph_colmux, n_inst, pc_w, buf_drive)
    for n_inst, pc_w, buf_drive in product(colperiph_n_insts, colperiph_pc_ws, colperiph_buf_drives)
)
def colperiph_tb_name(*, bits: int, colmux: int, n_inst: int, pc_w: float, buf_drive: int) -> str:
    return f"SP6TColPeriph{bits}B_PC26L{round(pc_w/0.005)}W_CM{colmux}MN26L700W1R_{n_inst}X_buf_x{buf_drive}_tb"
tbs["colperiph"] = tuple(
    colperiph_tb_name(bits=bits, colmux=colmux, pc_w=pc_w, n_inst=n_inst, buf_drive=buf_drive)
    for bits, colmux, n_inst, pc_w, buf_drive in colperiph_variations
)

bllength_rowss = bitarray_rowss
bllength_pc_ws = pc_ws
bllength_viariations = tuple(product(bllength_rowss, bllength_pc_ws))
def bllength_tb_name(*, rows: int, pc_w: float) -> str:
    return f"SP6TArray_{rows}X4BC_conn_SP6TColPeriph2B_PC26L{round(pc_w/0.005)}W_CM4MN26L700W1R_tb"
tbs["bllength"] = tuple(
    bllength_tb_name(rows=rows, pc_w=pc_w)
    for rows, pc_w in bllength_viariations
)
