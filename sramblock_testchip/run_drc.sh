#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
d=`dirname $0`
pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
kl=$pdk/ihp-sg13g2/libs.tech/klayout
script=$kl/tech/drc/run_drc.py
script_min=$d/sg13g2_minimal.lydrc

gds=$d/SRAMBlocksTest_filled.gds.gz

echo "*** Minimal ***"
lyrdb_min=$d/SRAMBlocksTest_minimal.lyrdb
klayout -n sg13g2 -zz -r $script_min \
        -rd in_gds=$gds -rd report_file=$lyrdb_min

echo "*** Maximal ***"
rm -fr drc_prev
mv -f drc drc_prev
mkdir drc

python $script --path=$gds --run_dir=$d/drc \
  --precheck_drc --mp=12 --density_thr=8 --antenna

# old script
# d=`dirname $0`
# pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
# kl=$pdk/ihp-sg13g2/libs.tech/klayout
# script_min=$kl/tech/drc/sg13g2_minimal.lydrc
# script_max=$kl/tech/drc/sg13g2_maximal.lydrc

# export PDK_ROOT=$pdk PDK=ihp-sg13g2 KLAYOUT_PATH=$kl:$kl/tech

# gds=SRAMBlocksTest_filled.gds.gz
# lyrdb_min=SRAMBlocksTest_minimal.lyrdb
# lyrdb_max=SRAMBlocksTest_maximal.lyrdb

# echo "*** Minimal ***"
# klayout -n sg13g2 -zz -r $script_min \
#         -rd in_gds=$gds -rd report_file=$lyrdb_min

# echo "*** Maximal ***"
# klayout -n sg13g2 -zz -r $script_max \
#         -rd in_gds=$gds -rd report_file=$lyrdb_max
