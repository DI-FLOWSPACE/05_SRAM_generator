# SRAM Blocks With Radiation Hardening Test Chip

This folder contains the source code for the March 2026 test chip tape-out.

## Setup

For reproducing the files as for tape-out one needs to be on the `FlowSpace/TO_Mar2026` branch with all the submodules on the right version. See [top README.md](../README.md) on how to get this branch. If you haven't checked out the repo yet one can do it the following way:

    % git clone -b FlowSpace/TO_Mar2026 --recursive git@github.com:DI-FLOWSPACE/05_SRAM_generator.git
    % cd 05_SRAM_generator/sramradhard_testchip

`pdm` is used to manage the development environment; git submodules are used to handle the code dependency that are under development without necessarily.

### klayout

In order to run dummy fill and run DRC the klayout has to be installed on your machine.

### pdm

You need `pdm` in your path in order to be able to setup and execute code in this folder.

One option is to install it directly in your path using pip:

    % pip install --user pdm

This assumes `~/local/bin` is in your search path.

Another option is to do it via `pipx`

    % pip install --user pipx
    % pipx install pdm

Versions of `pipx` and `pdm` provided as binary distribution packages are likely too old.

### setting up `pdm` environment

This is done using the `pdm` `install` command, to be run in this folder e.g.:

    % pdm install

In pyproject.toml an editable version of the dependencies managed by the gitmodules are used so that they are automatically kept up to date when the git submodules are updated.

## The test structure generation script

The script `generate.sh` is used to generate the test structure. It can be run though `pdm` in the following way:

    % pdm generate

