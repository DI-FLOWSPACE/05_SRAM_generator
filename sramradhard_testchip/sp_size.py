from typing import cast

from pdkmaster.technology import primitive as _prm
from c4m.flexmem import SRAMCellSP6T
from c4m.pdk import ihpsg13g2

prims = ihpsg13g2.tech.primitives
nmos = cast(_prm.MOSFET, prims["sg13g2_lv_nmos"])
pmos = cast(_prm.MOSFET, prims["sg13g2_lv_pmos"])

sp = SRAMCellSP6T(
    name="spdice", cktfab=ihpsg13g2.cktfab,
    pullup_mos=pmos, pullup_params=dict(w=0.20),
    pulldown_mos=nmos, pulldown_params=dict(w=0.90),
    passgate_mos=nmos, passgate_params=dict(w=0.20),
)
sp.init_sim(
    pyspicefab=ihpsg13g2.pyspicefab, nom_vdd=1.2, nom_corner="lvmos_tt", nom_temperature=25,
)

iread = sp.Iread()
ileak = sp.Ileak()
snmhold = sp.SNM(read=False, vdd=1.02, corner="lvmos_fs", temperature=85)
snmread = sp.SNM(read=True, vdd=1.02, corner="lvmos_fs", temperature=85)
wtp = sp.WTP(vdd=1.02, corner="lvmos_sf", temperature=-25)

print(f"\n\nIread: {iread}")
print(f"Ileak: {ileak}")
print(f"SNMhold: {snmhold}")
print(f"SNMread: {snmread}")
print(f"WTP: {wtp}")
