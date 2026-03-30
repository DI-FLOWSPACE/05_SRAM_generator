#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
echo
echo "Running LVS for ..."
for c in SP01 SP02 SP03 DICE TMRR TMRD
do
echo "... $c"
./run_lvs.sh $c | grep INFO
done
