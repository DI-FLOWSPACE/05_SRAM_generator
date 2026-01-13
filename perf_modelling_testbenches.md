# The testbenches for timing/power modelling as a function of SRAM size

A [tarball](perf_modelling_testbenches.tgz) is kept with the testbenches for the performance modelling. It contains the following files:

- `PerfStructures.oas`  
  The layout of the cells in the testbenches; the layout has multiple top cells.
- `PerfStructures.spi`  
  The SPICE netlist for the cells in the layout file.
- `PerfStructures_lvs.spi`  
  The netlist used for LVS with klayout. It is a wrapper around `PerfStructures.spi` with subcells for the transistor models so klayout sees transistor devices (`M*`) and not SPICE subcircuits (`X*`)
- `testbenches/*.spi`  
  These are all the generated testbenches to simulate timing for different cells. These testbenches are built around circuits available in `PerfStructures.spi` so that file is included in the testbenches. Some testbenches are using one cell from that file and other testbenches more than one cell; for example combining different word line driver strength with varying number of columns for the word line.

  These files have the path to the `.lib` file with the transistor models hard coded and will need to be changed according to one's setup. Additionally the included testbenches are using the typical corner and need to be updated for simulating the best case or worst case (timing) corner.
- `run_tb.sh`  
  The script to run a single testbench. The testbench to run has to be given as argument to the script. The latter is the name of the `*.spi` file without the `.spi` suffix and without the `testbenches/` prefix.

  A simple testbench `inv1_tb` is included with purpose of verifying one's setup. It can be run with:

      % ./run_tb.sh inv1_tb
- `run_all_tb.sh`:  
  This script will run all the testbenches one after the other and likely take a few hours to complete as currently no parallel run of the testbenches is implemented.
- `AnalyzeSims.ipynb`:  
  A python notebook to analyze the results of the output of the simulations and generate plots from the results. This analysis will be used to fix subcell sizing in the SRAM generator and model the timing of the generated SRAM blocks. The computed timing will in it's turn be used as input for generation of the corresponding liberty file.

Currently `PerfStructures.spi` is the pre-layout netlist; e.g. without extracted parasitics or area/perimeter values (e.g. `as`/`ad`/`ps`/`pd`) for the active area regions of the transistors. Idea is that `PerfStructures.spi` can be replaced with the netlists with PEX outputs using the layout in `PerfStructures.oas`. Then one can run the testbenches to get post layout results. The presence of multiple top level cells in the design may cause some complications though.

From experience with (65nm) SRAM generator development @imec, I do expect PEX to influence the results for the following results:
- For the row decoders there are pre-decoded signals that go from bottom to top of the decoder in the layout. Due to the capacitance of these lines and capacitive coupling between the lines, glitches on the decoder output may be seen if the decoder is enabled too fast. The purpose of the testbenches is to find out when pre-decoders have settled and the output can be enabled with the `wl_en` signal.

  It has to be investigated if results are impacted by RC vs RCC parasitic extraction due to capacitive coupling between adjacent lines. Current testbench may need to be extended to catch the highest possible impact of this effect by triggering toggling two adjacent signals with higher capacitive coupling.

  The compiler is not finished and bigger row decoders will be added later; likely with height four times as high and thus parasitic capacitances also around four times as high.
- On the word line you get a distributed RC with R mainly coming from the metal3 word line and C mainly coming from the gate capacitance of the pass gates of the bitcells connected to this word line. The word line is driven on the left side by a buffer and for a high number of columns, the distributed RC on the word line will act as a low pass filter when looking at the signal on the right side of the word line. So from a certain number of columns on, increasing the drive strength of the buffer on the left will not improve the delay anymore on the right side of the word line.

  I believe this is an interesting test case to compare results of the open source tools with proprietary tools as I think everything has to be right to get accurate results; including the hierarchy handling and possible parasitic RC element reduction to speed up simulations.
- For the bit line, the load will increase with adding more rows on the bit line. During read, one word line is enabled and the enabled cell will discharge one of the bit lines. The other word lines wil be disabled. Also here you get a distributed RC on the bit line. In this case the R is coming from the metal2 bit line, the C is coming from the metal2 bit line, the sidewall and bottom diodes of the active area regions conected to the bit line and the gate to active area overlap capacitance for all the disabled word lines for these same active areas. Comparing results of different simulators will then I think be a good test case for the modeling of these parasitic diodes and the gate to active area capacitance.

  Due to the limited drive strength of the SRAM bitcell, no significant effect of the distributed RC filtering is expected on the bit lines. The discharge time is expected to be high compared to the distributed RC time constant. It should be verified though if this assumption is correct.

Of course when doing the simulation other interesting effects may pop up.
