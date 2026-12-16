"""Render measured colors as large, labeled sRGB patches for the chat."""

from matplotlib.figure import Figure  # Builds a figure without opening an extra plot window.
from matplotlib.patches import Rectangle  # Draws a solid patch with the calculated color.

from color_spaces import measurement_xyz, to_srgb  # Reuses the same XYZ and display conversions as the rest of the app.
from measurement_charts import figure_image  # Converts a Matplotlib figure to an embeddable image.


def render_colors(measurements, settings):  # Creates labeled color-patch images and returns the display colors used.
    swatches = []  # Keeps measured names, source descriptions, and displayable colors together.
    for measurement in measurements:  # Converts every sample requested in the dialog.
        try:  # Attach the sample name to color conversion failures.
            xyz, source = measurement_xyz(measurement, settings)  # Reads recorded XYZ or integrates its spectrum.
            display = to_srgb(xyz, settings)  # Adapts to D65 and encodes the color for a standard sRGB display.
        except ValueError as error:  # Describes which sample needs corrected settings or data.
            raise ValueError(f"{measurement.name}: {error}") from error  # Preserves the underlying validation error.
        swatches.append((measurement.label, display, source))  # Saves the result for the image and copyable chat text.

    return render_swatch_pages(swatches), swatches  # Returns the visual result and text equivalents.


def render_swatch_pages(swatches):  # Draws already calculated sRGB samples as large comparison patches.
    images = []  # Supports multiple panels without shrinking many samples into one unreadable grid.
    for start in range(0, len(swatches), 4):  # Shows at most four large patches per image.
        group = swatches[start:start + 4]  # Takes samples in the same order as the table.
        columns = min(2, len(group))  # Keeps one sample large and uses two columns for comparisons.
        rows = (len(group) + columns - 1) // columns  # Allocates enough rows for the page.
        figure = Figure(figsize=(6.6, 2.5 * rows), dpi=160, facecolor="white")  # Creates a high-resolution, neutral display background.
        figure.subplots_adjust(left=0.045, right=0.955, bottom=0.07 / rows, top=1 - 0.06 / rows, wspace=0.095, hspace=0.32)  # Leaves room for names and HEX labels.
        for index, (name, display, _) in enumerate(group, 1):  # Draws each sample with its exact calculated sRGB fill.
            axes = figure.add_subplot(rows, columns, index)  # Allocates a wide area for a patch and its caption.
            axes.set_xlim(0, 1)  # Uses normalized horizontal coordinates.
            axes.set_ylim(0, 1)  # Uses normalized vertical coordinates.
            axes.set_axis_off()  # Removes the chart frame and ticks from a color sample.
            axes.add_patch(  # Fills a large rectangle with the display color.
                Rectangle((0, 0.32), 1, 0.68, facecolor=display.hex, edgecolor="#d1d5db", linewidth=0.8),  # Keeps light patches visible on white.
            )  # Completes the color patch.
            label = name if len(name) <= 28 else name[:25] + "…"  # Keeps names legible within the patch width.
            axes.text(0.01, 0.24, label, va="top", fontsize=13, weight="semibold", color="#161b2d")  # Identifies the measurement beneath the color.
            flag = " · gamut clipped" if display.clipped else ""  # Labels approximate displays of out-of-gamut colors.
            axes.text(0.01, 0.10, f"{display.hex}{flag}", va="top", fontsize=10, color="#41495b")  # Prints the display color and its status.
        images.append(figure_image(figure))  # Converts the panel to an image that Tk can show inside the chat.
    return images  # Returns a separate image for each group of four patches.
