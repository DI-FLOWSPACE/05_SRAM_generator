#!/bin/sh
tar czf ../perf_modelling_testbenches.tgz \
  PerfStructures.oas PerfStructures.spi PerfStructures_lvs.spi \
  testbenches/ \
  run_tb.sh run_all_tb.sh \
  AnalyzeSims.ipynb
