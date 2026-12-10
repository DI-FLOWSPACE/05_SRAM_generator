# SRAM Bit Cell Test Chip

This folder contains the source code for the Nov. 22, 2024 test chip tape-out. It uses the latest version of submodules and resulting design may deviate from the tape-out. If one want the exact same layout as on the tape-out one needs to switch to [FlowSpace/TO_Nov2024 branch](https://github.com/DI-FLOWSPACE/05_SRAM_generator/tree/FlowSpace/TO_Nov2024/sramcell_testchip) and follow the instructions in that version of this file.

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

## Example layout files

Two layout files have been provided as example to base the pad frame generation code on:

- `example_bondpad.gds`: single bondpad
- `example_padframe.oas`: 2X10 example pad frame, design of individual pads is a little different.

## The test structure generation script

The script `generate_layout.py` is used to generate the test structure. It can be run though `pdm` in the following way:

    % pdm generate

Simulations are run for generating some of the documentation. This simulation that a ngspice binary with the propoer models for IHPSG13G2 is available in your path.

Density checks are failing; filed [issue IHP-Open-PDK#1372](https://github.com/IHP-GmbH/IHP-Open-PDK/issues/1372).

When running the DRC with latest version of the submodules some DRC errors were seen. There are min. Metal1 space error but they only seem ot be in structures using oldsramtech so it seems a problem with that. For future use it seems best to remove the structures using oldsramtech. There are also min. Metal2 and Metal3 spacing errors and this seems to be a propblem with the connected out cell and the connection to it. This issue has been filed as [c4m-flexcell#4](https://gitlab.com/Chips4Makers/c4m-flexmem/-/work_items/4).

`pdm designsim` fails as the python notebooks in the PDK seems to not be up to date.  This issue has been filed as [c4m-pdk-ihpsg13g2#](https://gitlab.com/Chips4Makers/c4m-pdk-ihpsg13g2/-/work_items/7).

Currently no proper LVS is in place for this design so this is likely one of the things to do befire doing a new tape-out with this structure. It should not be a huge task when at the other testchip that have LVS checks.
