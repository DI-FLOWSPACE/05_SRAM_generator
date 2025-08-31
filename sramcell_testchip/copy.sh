#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
upd=TO_Nov2024/FlowSpace_SRAMBitCellTest
updatad=$upd/design_data

zcat SingleCell_TestStructures_filled.gds.gz >$updatad/gds/SingleCell_TestStructures_filled.gds
cp SingleCell_TestStructures_*.lyrdb $updatad/drc
cp SingleCell_TestStructures.spi $updatad/lvs
cp SRAMCellSP6T.html SRAMCellDP8T.html \
   Short_TestProc_Description.md SPSRAMCell.png SNM.png \
   SRAM_rules_overview.md M2Area_violation.png M1Via1Enclosure_violation.png \
   TestStructures_table.md \
   padframe_pinouts.md PadFrameSP6T.png PadFrameDP8T.png \
   $upd/doc
cp top_README.md $upd/README.md
cp doc_README.md $upd/doc/README.md
