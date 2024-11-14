#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later OR GPL-2.0-or-later OR CERN-OHL-S-2.0+ OR Apache-2.0
jupyter nbconvert --to html --execute ../deps/c4m-pdk-ihpsg13g2/notebooks/SRAMCellSP6T.ipynb --output-dir=.
jupyter nbconvert --to html --execute ../deps/c4m-pdk-ihpsg13g2/notebooks/SRAMCellDP8T.ipynb --output-dir=.
