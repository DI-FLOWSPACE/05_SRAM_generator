#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
d=`dirname $0`
pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
kl=$pdk/ihp-sg13g2/libs.tech/klayout
gds=$1
n=`basename $gds .gz`
n=`basename $n .gds`

echo
echo "Running DRC on $gds"
reg_script=$kl/tech/drc/run_drc.py

reg_d=$d/drc
reg_log=$reg_d/$n.log

rm -fr $reg_d
mkdir -p $reg_d

python $reg_script --path=$gds --run_dir=$reg_d \
  --precheck_drc --mp=12 --density_thr=8 --antenna \
  | tee $reg_log
