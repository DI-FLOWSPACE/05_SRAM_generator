#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
cell=RadHardSRAMTest
gds_filled=${cell}_filled.gds.gz
spi=${cell}_labels_nopadring.spi
to=TO_Mar2026

cp ${gds_filled} $to/gds/
cp $spi $to/spice/

cp drc/${cell}_filled.gds_${cell}_full.lyrdb $to/drc/
cp drc/${cell}_filled.log $to/drc/

for top in SP01 SP02 SP03 DICE TMRR TMRD
do
  cp -r lvs/$top $to/lvs/
done

cp top_README.md $to/README.md
cp doc_README.md $to/doc/README.md
cp \
  RadHardSRAMTest_Top.png RadHardSRAMTest_Top_PinNr.png \
  DRCFullMarkers.png \
  SP01_PinOut.png \
  PadRing_PinOut.ods \
  $to/doc/
