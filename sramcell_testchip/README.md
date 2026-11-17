# SRAM Bit Cell Test Chip

This folder contains the source code for the Nov. 22, 2024 test chip tape-out.

## Setup

For reproducing the files as for tape-out one needs to be on the FlowSpace/TO_Nov2024 branch with all the submodules on the right version. See [top README.md](../README.md) on how to get this branch. If you haven't checked out the repo yet one can do it the following way:

    % git clone -b FlowSpace/TO_Nov2024 --recursive git@github.com:DI-FLOWSPACE/05_SRAM_generator.git
    % cd 05_SRAM_generator/sramcell_testchip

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

### klayout

In order to run the DRC checks a version on the system is needed with a version before 0.30. Also in order to regenerate the sealring the system python (e.g. the one used by the installed klayout program) has to be below 3.12. In order for this to not be a showstopper the resulting `sealring.gds.gz` has been stored in the repo and regeneration of it uncommented in `generate.sh`

### ngspice

Simulations are performed in notebooks. For this to work a ngspice library had to be installed but seems it can't be reproduced again. The resulting files `SRAMCellSP6T.html` and `SRAMCellDP8T.html` have been stored in the repo and the simulations have been disable in `generate.sh`

### git submodules

see [top README.md](../README.md) for a more information on how to initialize and update the submodules.

The `deps/c4m-pdk-ihpsg13g2` submodule needs to assemble the SPICE models for the simulations that will be run later on. For this old version a python version <3.12 needs to be used. In `deps/c4m-pdk-ihpsg13g2` run the following commands:

    % pdm use cpython@3.10
    % pdm install

This will create a local environment but also assemble the needed python models.

### setting up `pdm` environment

This is done using the `pdm` `install` command, to be run in this folder e.g.:

    % pdm use cpython@3.10
    % pdm install

In pyproject.toml an editable version of the dependencies managed by the gitmodules are used so that they are automatically kept up to date when the git submodules are updated.

## Example layout files

Two layout files have been provided as example to base the pad frame generation code on:

- `example_bondpad.gds`: single bondpad
- `example_padframe.oas`: 2X10 example pad frame, design of individual pads is a little different.

## The test structure generation script

The script `generate.sh` is used to execute all the steps for generating and verifying the test structures. It can be run though `pdm` in the following way:

    % pdm generate

Simulations are run for generating some of the documentation. This simulation that a ngspice binary with the propoer models for IHPSG13G2 is available in your path.
