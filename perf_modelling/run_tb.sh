#!/bin/sh
if [ $# -ne 1 ]; then
  echo "Usage $0 tb_name"
  exit 20
fi

if [ ! -d raw ]; then
  mkdir raw
fi
if [ ! -d log ]; then
  mkdir log
fi

echo "*** Simulation typical corner ***"
tb=${1}_lvmos_tt
time ngspice -b -r raw/${tb}.raw testbenches/${tb}.spi 2>&1 | tee log/${tb}.log
if [ ! -f raw/${tb}.raw ]; then
  exit 20
fi

echo
echo "*** Simulation slow corner ***"
tb=${1}_lvmos_ss
time ngspice -b -r raw/${tb}.raw testbenches/${tb}.spi 2>&1 | tee log/${tb}.log
if [ ! -f raw/${tb}.raw ]; then
  exit 20
fi

echo
echo "*** Simulation fast corner ***"
tb=${1}_lvmos_ff
time ngspice -b -r raw/${tb}.raw testbenches/${tb}.spi 2>&1 | tee log/${tb}.log
if [ ! -f raw/${tb}.raw ]; then
  exit 20
fi
