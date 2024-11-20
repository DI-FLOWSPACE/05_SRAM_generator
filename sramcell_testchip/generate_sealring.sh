#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
d=`dirname $0`
pdk=`realpath $d/../deps/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
kl=$pdk/ihp-sg13g2/libs.tech/klayout
script=$kl/tech/scripts/sealring.py

export KLAYOUT_PATH=$kl:$kl/tech

klayout -n sg13g2 -zz -r $script \
        -rd height=5870.0 -rd width=2690.0 -rd output=sealring.gds.gz
