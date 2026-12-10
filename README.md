# 05_SRAM_generator

This is the repo for the radiation hardened SRAM compiler in the FlowSpace project.
It contains folders for sub-tasks and other code

## Directory structure

- [deps](deps): location for git submodule which the code in this repository depends on.
- [sramcell_testchip](sramcell_testchip): source code for the single SRAM bit cell test chip taped out on Nov. 22. 2024.
- [sramblock_testchip](sramblock_testchip): source code for the SRAM block test chip  taped out on Sept. 14, 2025
- [srambradhard_testchip](sramradhard_testchip): source code for the test chip with SRAM block with radiation hardening taped out on Mar. xx, 2026.
- [perf_modelling](perf_modelling): sub-directory where development was done on modeling the performance of the blocks as function of the size.

The latter four directories are also all the steps performed in this FlowSpace project and one can go to the README.md in each directory to get more information on each of the steps.

## Setup

Currently this main branch contains the code for November 2024 tape-out; development for September 2025 tape-out is done on the `FlowSpace/dev` branch. This branch will be checked out by instructions below. Clone the repository with the wanted branch recursively as git submodules are used amd they need to be initialized and kept up to date:

    % git clone -b FlowSpace/dev --recursive git@github.com:DI-FLOWSPACE/05_SRAM_generator.git

When updating code one should also update to the corresponding version of the git submodules.

    % git pull --recurse-submodules

A branch is kept for each of the tape-outs and each of them can be used to get repository in a state where the files for the tape-out can reporuduced. These are the branches:

-  [FlowSpace/TO_Nov2024](https://github.com/DI-FLOWSPACE/05_SRAM_generator/tree/FlowSpace/TO_Nov2024)
-  [FlowSpace/TO_Sep2025](https://github.com/DI-FLOWSPACE/05_SRAM_generator/tree/FlowSpace/TO_Sep2025)
-  [FlowSpace/TO_Mar2026](https://github.com/DI-FLOWSPACE/05_SRAM_generator/tree/FlowSpace/TO_Mar2026)

If you checked out the repo already you can switch to one of the branches in the following way:

    % git checkout --recurse-submodules __BRANCH_NAME__

## Deliverables

### Code

The code developed was mainly done in other repositories with code in this repository for the actual tape-out and the performance modeling. First code was developed in forks of the upstream in the FlowSpace project later on the code was upstreamed and developed there in a branch. After upstreaming of the code SRAM generation was also enabled for Sky130 and GF180MCU. This way broader testing of the code is done resulting in more generic code.

Original forks in FlowSpace project where development has been done:

- [PDKMaster](https://github.com/DI-FLOWSPACE/PDKMaster)
- [c4m-flexcell](https://github.com/DI-FLOWSPACE/c4m-flexcell)
- [c4m-flexmem](https://github.com/DI-FLOWSPACE/c4m-flexmem)
- [c4m-pdk-ihpsg13g2](https://github.com/DI-FLOWSPACE/c4m-pdk-ihpsg13g2)
- [c4m-pdk-sky130](https://github.com/DI-FLOWSPACE/c4m-pdk-sky130)
- [c4m-arrakeen](https://github.com/DI-FLOWSPACE/c4m-arrakeen)

Upstream projects to which code developed in this project has been comitted:

- [PDKMaster](https://gitlab.com/Chips4Makers/PDKMaster)
- [pdkmaster-io-klayout](https://gitlab.com/Chips4Makers/pdkmaster-io-klayout)
- [pdkmaster-io-spice](https://gitlab.com/Chips4Makers/pdkmaster-io-spice)
- [pdkmaster-io-tasyag](https://gitlab.com/Chips4Makers/pdkmaster-io-tasyag)
- [c4m-flexcell](https://gitlab.com/Chips4Makers/c4m-flexcell)
- [c4m-flexmem](https://gitlab.com/Chips4Makers/c4m-flexmem)
- [c4m-pdk-ihpsg13g2](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2)
- [c4m-pdk-sky130](https://gitlab.com/Chips4Makers/c4m-pdk-sky130)
- [c4m-arrakeen](https://gitlab.com/Chips4Makers/c4m-arrakeen)

All contributions done under the FlowSpace project used the `staf.verhaegen@chipflow.io` email address ([github account](https://github.com/stafverhaegen-chipflow), [gitlab account](https://gitlab.com/stafverhaegen-chipflow)).
You can look at the git history of the `.gitmodules` file to see the evolution of the dependencies in this project. In commit 359d89b the switch from FlowSpace forks to upstream repo was done.

During this project also development was started on development a memory compiler and this can be found in the [c4m-arrakeen-memgenn repository](https://gitlab.com/Chips4Makers/c4m-arrakeen-memgen). The compiler wit the state as at closure of the SRAM development in the FlowSpace project is the [flowspace261112 tag](https://gitlab.com/Chips4Makers/c4m-arrakeen-memgen/-/tree/flowspace261112?ref_type=tags) on the [flowspace branch](https://gitlab.com/Chips4Makers/c4m-arrakeen-memgen/-/tree/flowspace?ref_type=heads). As explained in the `README.md` you can run that version of the compiler with the follow command if you have `uv` installed:

    % uvx --refresh git+https://gitlab.com/Chip4Makers/c4m-arrakeen-memgen@flowspace261112

This allows one to generate SRAM memory blocks. One can choose for a single or dual port block with optionally radiation hardening applied for the single port SRAM. For radiation hardening one can use a DICE bitcell and/or use triple modular redundancy (TMR) for the row/column decoders.  
For each of the blocks a gds file, ngspice netlist, LEF abstract view and verilog behavioural model is generated. For the single port block with any radiation techniques applied also a liberty file for the `typ`, `fast` and `slow` corner is generated.

### Tape-outs

In this three test chips have been taped out:

- [FlowSpace_SRAMBitCellTest@TO_Nov2024](https://github.com/IHP-GmbH/TO_Nov2024/tree/main/FlowSpace_SRAMBitCellTest) ([doc](https://github.com/IHP-GmbH/TO_Nov2024/blob/main/FlowSpace_SRAMBitCellTest/doc/README.md))
- [FlowSpace_SRAMBlocksTest@TO_Sep2025](https://github.com/IHP-GmbH/TO_Sep2025/tree/main/FlowSpace_SRAMBlocksTest) ([doc](https://github.com/IHP-GmbH/TO_Sep2025/blob/main/FlowSpace_SRAMBlocksTest/doc/README.md))
- [05_SRAM_generator_TO_Mar2026](https://github.com/DI-FLOWSPACE/05_SRAM_generator_TO_Mar2026) ([doc](https://github.com/DI-FLOWSPACE/05_SRAM_generator_TO_Mar2026/blob/main/doc/README.md))

As explained above you can find the source that generated these tape-outs in the sub-directories of this repo. Please look at the linked doc for each tape-out to get more information about each of the tape-outs.
