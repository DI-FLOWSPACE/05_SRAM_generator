#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
d=`dirname $0`
pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
kl=$pdk/ihp-sg13g2/libs.tech/klayout
script_min=$kl/tech/drc/sg13g2_minimal.lydrc
script_max=$kl/tech/drc/sg13g2_maximal.lydrc

export PDK_ROOT=$pdk PDK=ihp-sg13g2 KLAYOUT_PATH=$kl:$kl/tech

gds=SingleCell_TestStructures_filled.gds.gz
lyrdb_min=SingleCell_TestStructures_minimal.lyrdb
lyrdb_max=SingleCell_TestStructures_maximal.lyrdb

echo "*** Minimal ***"
klayout -n sg13g2 -zz -r $script_min \
        -rd in_gds=$gds -rd report_file=$lyrdb_min

echo "*** Maximal ***"
klayout -n sg13g2 -zz -r $script_max \
        -rd in_gds=$gds -rd report_file=$lyrdb_max
