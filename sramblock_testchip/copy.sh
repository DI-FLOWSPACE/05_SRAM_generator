#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
upd=TO_Sep2025/FlowSpace_SRAMBlocksTest
updatad=$upd/design_data

# zcat SRAMBlocksTest_filled.gds.gz >$updatad/gds/SRAMBlocksTest_filled.gds
#cp SRAMBlocksTest_minimal.lyrdb $updatad/drc
#cp drc/SRAMBlocksTest_filled.gds_SRAMBlocksTest_full.lyrdb $updatad/drc
# This netlist does not contain the padring
#cp SRAMBlocksTest_labels_nopadring.spi $updatad/spice/SRAMBlocksTest_nopadring.spi
#cp top_README.md $upd/README.md
cp doc_README.md $upd/doc/README.md
for f in \
  BlocksTestchip_Top.png BlocksTestchip_Top_PinNr.png \
  insr_schema.png outsr_schema.png top_schema.png \
  shift_in.png execute.png shift_out.png delay_cal.png \
  SR_Signals.ods \
  PadRing_PinOut.ods SP01_PinOut.png DP01_PinOut.png
do
  cp $f $upd/doc/
done
