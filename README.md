# 05_SRAM_generator

This is the repo for the radiation hardened SRAM compiler.
It contains folders for sub-tasks and other code

- [deps](deps): location for git submodule which the code in this repository depends on.
- [sramcell_testchip](sramcell_testchip): source code for the single SRAM bit cell test chip.
- [sramblock_testchip](sramblock_testchip): source code for SRAM blocks test chip.
- [sramradhard_testchip](sramradhard_testchip): source code for SRAM blocks with radiation hardening test chip.

## Setup

This repository uses git submodules to manage dependencies. This means that you need these submodules to initialized and kept up to date.

So when cloning the repository it is best to do it recursively:

    % git clone -b FlowSpace/dev --recursive git@github.com:DI-FLOWSPACE/05_SRAM_generator.git

`FlowSpace/dev` can be replaced with other branch name if that is wanted. When updating code one should also update to the corresponding version of the git submodules.

    % git pull --recurse-submodules

For switching to a different branch on an already checked out repository one can do it the following way:

    % git checkout --recurse-submodules _BRANCH_NAME_

