# SRAM Blocks Test Chip

This folder contains the source code for the March 2026 test chip tape-out. It uses the latest version of submodules and resulting design may deviate from the tape-out. If one want the exact same layout as on the tape-out one needs to switch to [FlowSpace/TO_Mar2026 branch](https://github.com/DI-FLOWSPACE/05_SRAM_generator/tree/FlowSpace/TO_Mar2026/sramradhard_testchip) and follow the instruction in that version of this file.

## Setup

`pdm` is used to manage the development environment; git submodules are used to handle the code dependency that are under development without necessarily.

### pdm

You need `pdm` in your path in order to be able to setup and execute code in this folder.

One option is to install it directly in your path using pip:

    % pip install --user pdm

This assumes `~/local/bin` is in your search path.

Another option is to do it via `pipx`

    % pip install --user pipx
    % pipx install pdm

Versions of `pipx` and `pdm` provided as binary distribution packages are likely too old.

### git submodules

see [top read me](../README.md) for a more information on how to initialize and update the submodules.

The `deps/c4m-pdk-ihpsg13g2` submodule needs to assemble the SPICE models for the simulations that will be run later on. In `deps/c4m-pdk-ihpsg13g2` run the following command:

    % pdm install

This will create a local environment but also assemble the needed python models.

### setting up `pdm` environment

This is done using the `pdm` `install` command, to be run in this folder e.g.:

    % pdm install

In pyproject.toml an editable version of the dependencies managed by the gitmodules are used so that they are automatically kept up to date when the git submodules are updated.

## The test structure generation script

The script `generate.sh` is used to generate the test structure. It can be run though `pdm` in the following way:

    % pdm generate

Simulations are run for generating some of the documentation. This simulation that a ngspice binary with the propoer models for IHPSG13G2 is available in your path.

Currently post-processing had to be implemented on the generate SPICE netlist file for LVS. This is because c4m-pdk-ihpsg13g2 does not handle the three-port resistor properly and the latest LVS deck checks for that. [Issue c4m-pdk-ihpsg13g2#6](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2/-/work_items/6) has been filed.

Also density checks now are failing; filed [issue IHP-Open-PDK#1372](https://github.com/IHP-GmbH/IHP-Open-PDK/issues/1372).
