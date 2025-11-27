#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
cell=SRAMBlocksTest
gds=$cell.oas
gds_labels=${cell}_labels.oas
spi_labels=${cell}_labels_nopadring.spi

echo
echo "Generating netlist and layout"
rm -f $gds $spi_labels
./generate_layout.py
ls -l $gds $gds_labels $spi_labels

echo
echo "Doing dummy fill"
./fill_design.sh

echo
echo "Running DRC"
./run_drc.sh

echo
echo "Not copying files; tape-out frozen"
#echo "Copying files"
#./copy.sh
