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

time ngspice -b -r raw/$1.raw testbenches/$1.spi 2>&1 | tee log/$1.log
