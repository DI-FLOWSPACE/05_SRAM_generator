# 05_SRAM_generator

This is the repo for the radiation hardened SRAM compiler.
It contains folders for sub-tasks and other code

- [deps](deps): location for git submodule which the code in this repository depends on.
- [sramcell_testchip](sramcell_testchip): source code for the single SRAM bit cell test chip.

## Setup

Currently this main branch contains the code for November 2024 tape-out; development for September 2025 tape-out is done on the `FlowSpace/dev` branch. This branch will be checked out by instructions below. Clone the repository with the wanted branch recursively as git submodules are used amd they need to be initialized and kept up to date:

    % git clone -b FlowSpace/dev --recursive git@github.com:DI-FLOWSPACE/05_SRAM_generator.git

When updating code one should also update to the corresponding version of the git submodules.

    % git pull --recurse-submodules

A tape-out of single cell SRAM teststructues has been done on the November 2024 tape-out. The state of the code that reproduces this is kept in branch `FlowSpace/TO_Nov2024` so check out that branch if one wants to reproduce this test structure and follow the guidance in `sramcell_techchip/README.md`.
