#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
cell=SingleCell_TestStructures
gds=$cell.gds
gds_fill=${cell}_filled.gds.gz
spi=$cell.spi

echo "Creating sealring"
./generate_sealring.sh

echo
echo "Generating netlist and layout"
./generate_layout.py
ls -l $gds $spi

echo
echo "Doing dummy fill"
./fill_design.sh

echo
echo "Running DRC"
./run_drc.sh ${gds_fill}

echo
echo "Run cell design simulations"
./designsim.sh

# Don't copy files over anymore as TO_Nov2024 has been frozen
# echo
# echo "Copying files"
# ./copy.sh
