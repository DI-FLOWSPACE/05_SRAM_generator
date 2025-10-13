#!/bin/sh
wd=`pwd`
d_run=`realpath ${wd}`/lvs/$1
echo ${d_run}
d_pdk=`realpath /home/verhaegs/eda/Chipflow/code/c4m-arrakeen/PDKs/c4m-pdk-ihpsg13g2/deps/IHP-Open-PDK`
cmd="${d_pdk}/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py"

rm -fr ${d_run}
mkdir -p ${d_run}

python3 $cmd --run_dir=${d_run} \
 --layout=PerfStructures.oas --netlist=PerfStructures_lvs.spi \
 --topcell=$1
