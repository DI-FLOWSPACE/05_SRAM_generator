# SRAM performance modelling

In this directory performance modeling was done in order to get to liberty file generation for the generated SRAM blocks. Contrary to the other subdirectories here `uv` and `doit` are used for python and task dependency management.

The development was done in two stages; first modeling based on SPICE simulations and afterwards full block modeling was done using the `tas-yagle` tool.

## Setup

First one should make the repository to be on the perf_modelling branch. If one has not checked out the repo yet one can do:

    % git clone -b FlowSpace/perf_modelling --recursive git@github.com:DI-FLOWSPACE/05_SRAM_generator.git
    % cd 05_SRAM_generator/perf_modelling

If one has already checked out the repo and is in the `perf_modelling` direcrtory one can do:

    % git checkout --recurse-submodules FlowSpace/perf_modelling

Then one need to generate the python environment for running the code and activate it.

    % uv sync
    % source .venv/bin/activate


Doit is used for task management, to check if all is right one can get the list of tasks the following way.

    (perf_modelling) perf_modelling > doit list
    analyze       
    char_blocks   
    gen_blocks    Generate SRAM blocks
    gen_tbs       Generate SPICE simulation test benches
    run_tb        
    task_help     Task documentation

There are other dependencies not managed by uv:

### spice

For running the SPICE simulations ngspice has to be installed with a recent version that can use the PSP .osdi model files of the IHP-Open-PDK used. Spice version 45.2 installed from the [LIP6 repo](https://ftp.lip6.fr/lip6/softs/coriolis/README.html) has been used to check the flow. Current setup does not seem to work with the ngspice version in [IIC-OSIC-TOOLS](https://github.com/iic-jku/iic-osic-tools).

### tas-yagle

For `tas-yagle` version 3.4.6-1+178.1 installed from the [LIP6 repo](https://ftp.lip6.fr/lip6/softs/coriolis/README.html) was used.

### python notebooks

Running the python notebooks was doen in VSCode using `.venv/bin/python` as the python interpreter.

## SPICE simulation based modelling

These are the SPICE simulation related `doit` tasks:

- gen_tbs
- run_tb
- analyze

Each of the tasks is dependent on the previous task so one can just run the `analyze` task to generate everything. Both `run_tb` and `analyze` consist of several subtasks so one can speed up the generation by using parallel task executiong.

    (perf_modelling) perf_modelling > doit -n $(nproc) analyze

Some of the simulation will take quite some a mount of memory so one may want to reduce the number of parallel tasks to save memory use. In the [ResultPlotter.ipynb](ResultPlotter.ipynb) notebook one can look at the result of each SPICE runs and in the [Modeling.ipynb](Modeling.ipynb) how the results of the simulations are used for delay mdelling.

## Modelling using `tas-yagle`

These are the `tas-yagle` related `doit` tasks:

- gen_blocks
- char_blocks

Currently memory use scales with the size of the SRAM blocks so one would need a very beefy machine for the biggest blocks. For the single port 128x8 block around 6GB of memory is used so for the 512x64 more than 192GB of memory would be needed which the author did not have available. Depending on available memory one thus has to limit the blocks one characterizes. For dual port even 4 times bigger memory is needed, e.g. around 24GB for dual port 128x8 block.

These are the commands to generate the block and then list all characterization tasks:

    (perf_modelling) perf_modelling > doit gen_block
    .  gen_blocks
    (perf_modelling) perf_modelling > doit list --all char_blocks
    char_blocks                         
    char_blocks:DP8TBlock_128x16_fast   
    char_blocks:DP8TBlock_128x16_nom    
    char_blocks:DP8TBlock_128x16_slow   
    ...

Then one run indivual characterization of blocks:

    (perf_modelling) perf_modelling > doit char_blocks:SP6TBlock_8_nom

More details of how the results have been used is also detailed in [Modeling.ipynb](Modeling.ipynb)

## Release of SRAM compiler

With the liberty file generation implemented in `c4m-pdk-ihpsg13g2` now a new version of the memory compiler has been released the [flowspace261112 tag on c4m-arrakeen-memgen repository](https://gitlab.com/Chips4Makers/c4m-arrakeen-memgen/-/tree/flowspace261112?ref_type=tags) on the [flowspace branch](https://gitlab.com/Chips4Makers/c4m-arrakeen-memgen/-/tree/flowspace?ref_type=heads). As explained in the `README.md` you can run that version of the compiler with the follow command if you have `uv` installed:

    % uvx --refresh git+https://gitlab.com/Chip4Makers/c4m-arrakeen-memgen@flowspace261112


## Project follow-up

With the closure of this project also follow-up items have been identified as possible future developmnet. These have been 
Some issues (or work items) have been filed on the [c4m-pdk-ihpsg13g2 repository](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2) to work on after closure of this project:

- [c4m-pdk-ihpsg13g2#2: Upstream liberty file generation support code](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2/-/work_items/2)
- [c4m-pdk-ihpsg13g2#3: Further analysis of dual port `clk2q` delay data](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2/-/work_items/3)
- [c4m-pdk-ihpsg13g2#4: Add static power data to liberty file](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2/-/work_items/4)
- [c4m-pdk-ihpsg13g2#5: Further analysis of the dynamic power data](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2/-/work_items/5)
- [c4m-flexmem#2: Generalise liberty file generation for memory blocks](https://gitlab.com/Chips4Makers/c4m-flexmem/-/work_items/2)
- [c4m-arrakeen-memgen#1: Decide on providing radiation hardening for other PDKs](https://gitlab.com/Chips4Makers/c4m-arrakeen-memgen/-/work_items/1)

Plan is to handle these issues in the [ODE4EC-AMS project](https://ode4ec.eu/projects/ams/).