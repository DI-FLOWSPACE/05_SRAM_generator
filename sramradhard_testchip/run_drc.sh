#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
d=`dirname $0`
pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
kl=$pdk/ihp-sg13g2/libs.tech/klayout
gds=$d/RadHardSRAMTest_filled.gds.gz

echo "Running minimal DRC"
min_script=$d/sg13g2_minimal.lydrc

min_d=$d/drc_min
min_lyrdb=$min_d/RadHardSRAMTest_filled.lyrdb
min_log=$min_d/RadHardSRAMTest_filled.log

rm -fr $min_d
mkdir -p $min_d

klayout -n sg13g2 -zz -r $min_script \
  -rd in_gds=$gds -rd report_file=$min_lyrdb \
  | tee $min_log | grep "DRC errors"

echo
echo "Running regular DRC"
reg_script=$kl/tech/drc/run_drc.py

reg_d=$d/drc
reg_log=$reg_d/RadHardSRAMTest_filled.log

rm -fr $reg_d
mkdir -p $reg_d

python $reg_script --path=$gds --run_dir=$reg_d \
  --precheck_drc --mp=12 --density_thr=8 --antenna \
  | tee $reg_log
