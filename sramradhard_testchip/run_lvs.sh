#!/bin/sh

if [ $# -ne 1 ]; then
  echo "Usage: $0 cell"
  exit 20
fi

d_run=`pwd`/lvs/$1
rm -fr ${d_run}
mkdir -p ${d_run}

d_pdk=`realpath /home/verhaegs/eda/Chipflow/code/c4m-arrakeen/PDKs/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
cmd="${d_pdk}/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"

python3 $cmd --run_dir=${d_run} --run_mode deep \
 --layout=RadHardSRAMTest_labels.oas --netlist=RadHardSRAMTest_labels_nopadring.spi \
 --topcell=$1
