import pya

def replace_cell(input_gds, output_gds, replacement_gds, cell_name):
    # Load the input and replacement layouts
    input_layout = pya.Layout()
    input_layout.read(input_gds)

    replacement_layout = pya.Layout()
    replacement_layout.read(replacement_gds)

    # Check if the cell exists in both layouts
    if cell_name not in input_layout.cell_names() or cell_name not in replacement_layout.cell_names():
        raise ValueError(f"Cell '{cell_name}' not found in one or both layouts")

    # Get the cells
    input_cell = input_layout.cell(cell_name)
    replacement_cell = replacement_layout.cell(cell_name)

    # Create a new layout for the output
    output_layout = pya.Layout()
    output_layout.dbu = input_layout.dbu

    # Copy all cells except the one to be replaced
    for cell in input_layout.each_cell():
        if cell.name != cell_name:
            output_layout.insert_cell(cell)

    # Insert the replacement cell
    output_layout.insert_cell(replacement_cell)

    # Save the output
    output_layout.write(output_gds)
    print(f"Successfully replaced cell '{cell_name}' and saved to {output_gds}")

