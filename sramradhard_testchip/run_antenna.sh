#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
d=`dirname $0`
pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
kl=$pdk/ihp-sg13g2/libs.tech/klayout
gds=$d/RadHardSRAMTest.oas

echo
echo "Running antenna check"
script=$kl/tech/drc/rule_decks/antenna.drc

reg_d=$d/antenna
log=$reg_d/RadHardSRAMTest_antenna.log
report=$reg_d/RadHardSRAMTest_antenna.lyrdb
rm -fr $reg_d
mkdir -p $reg_d

klayout -b -r $script \
  -rd threads=12 \
  -rd drc_json_default="$kl/tech/drc/rule_decks/sg13g2_tech_default.json" \
  -rd drc_json="$kl/python/sg13g2_pycell_lib/sg13g2_tech_mod.json" \
  -rd run_mode='deep' \
  -rd precheck_drc='true' \
  -rd disable_extra_rules='false' \
  -rd no_feol='true' \
  -rd no_beol='true' \
  -rd no_offgrid='false' \
  -rd density='true' \
  -rd no_forbidden='true' \
  -rd no_pin='true' \
  -rd no_recommended='false' \
  -rd topcell='RadHardSRAMTest' \
  -rd input="$gds" \
  -rd report="$report" \
  -rd log="$log" \
  -rd tables="antenna"
