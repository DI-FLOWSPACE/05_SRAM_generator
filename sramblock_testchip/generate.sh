#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
cell=SRAMBlocksTest
gds=$cell.oas
spi=$cell.spi

echo
echo "Generating netlist and layout"
./generate_layout.py
ls -l $gds $spi

echo
echo "Doing dummy fill"
./fill_design.sh

echo
echo "Running DRC"
./run_drc.sh

# Don't copy files over anymore as TO_Nov2024 has been frozen
# echo
# echo "Copying files"
# ./copy.sh
