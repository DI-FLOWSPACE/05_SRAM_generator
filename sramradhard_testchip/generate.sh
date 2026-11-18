#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
cell=RadHardSRAMTest
gds=$cell.oas
gds_filled=${cell}_filled.gds.gz
gds_labels=${cell}_labels.oas
spi_labels=${cell}_labels_nopadring.spi

echo "Generating seal ring"
f=sealring.gds.gz
rm -f $f
./generate_sealring.sh
ls -l $f

echo
echo "Generating netlist and layout"
rm -f $gds $spi_labels
./generate_layout.py
ls -l $gds $gds_labels $spi_labels

echo
echo "Doing dummy fill"
./fill_design.sh
ls -l ${gds_filled}

echo
echo "Running DRC"
./run_drc.sh

echo "Running LVS"
./run_lvs_all.sh

#echo
#echo "Copying files (only docs)"
#./copy.sh

