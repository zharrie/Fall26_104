"""Prepare selected instrument readings and compare them under compatible CIE conditions."""

from dataclasses import dataclass, replace  # Stores readings and their independently selected measurement settings.
from functools import lru_cache  # Reuses the CIE diagram background across selections.
from pathlib import Path  # Keeps the recorded source filename with each reading.

import numpy as np  # Handles color coordinates, differences, and plotting data.
from matplotlib.figure import Figure  # Builds plots without opening another window.
from matplotlib.path import Path as FigurePath  # Clips the illustrative chromaticity background to the spectral locus.

from color_spaces import (  # Reuses color-space conversions and the scientific dependency check.
    ColorSettings, ColourScienceUnavailable, DisplayColor, ILLUMINANTS, SPECTRAL_UNITS,  # Imports the shared settings and dependency error.
    convert_xyz, load_colour_science, measurement_xyz, to_srgb, xyz_to_lab,  # Imports the same conversions that power chat output.
)  # Ends the shared color-space imports.
from measurement_charts import COLORS, MARKERS, Measurement, export_xyz_conditions, figure_image, guess_columns, load_table, measurements_from_table, workbook_sheets  # Reuses the instrument importer and plotting utilities.


@dataclass(frozen=True, eq=False)  # Keeps per-reading settings and calculated coordinates together without comparing arrays for equality.
class Reading:  # Represents one imported measurement in the comparison library.
    measurement: Measurement  # Holds the original measurements and the sample's name and specular mode.
    source: str  # Identifies the source document or worksheet.
    settings: ColorSettings  # Identifies the observer, white, scale, and spectral units for this reading.
    xyz: np.ndarray | None  # Stores unit-scale XYZ if available for the selected source.
    lab: np.ndarray | None  # Stores the CIELAB coordinates used for ΔE00.
    display: DisplayColor | None  # Stores the actual sRGB preview when the reading has compatible XYZ.
    origin: str  # Describes whether XYZ came from the file or an integrated spectrum.
    issue: str = ""  # Explains unavailable conversions while leaving spectra usable.
    dependency_missing: bool = False  # Distinguishes an environment problem from invalid measurement values.

    @property  # Lets the interface display the same label in the table and chart.
    def label(self):  # Returns the sample name with its recorded measurement mode.
        return self.measurement.label  # Preserves the name from the selected source.


@dataclass(frozen=True)  # Keeps comparison results in a predictable structure for the table and chat.
class Difference:  # Stores a valid difference or an explanation for withholding it.
    value: float | None  # Stores the CIEDE2000 distance when conditions match.
    components: tuple[float, float, float] | None  # Stores sample-minus-target L*, a*, and b*.
    note: str = ""  # Describes why a distance cannot be calculated.


def prepare_reading(sample, settings, source):  # Prepares each reading without discarding its recorded data on conversion errors.
    xyz, origin = None, ""  # Keeps the original XYZ and source if a later color conversion fails.
    try:  # Separates file loading from the optional scientific calculations.
        xyz, origin = measurement_xyz(sample, settings)  # Resolves recorded XYZ or spectral integration.
        lab = xyz_to_lab(xyz, settings)  # Converts using the active CIE illuminant and observer.
    except ColourScienceUnavailable as error:  # Retains imported bands and measured XYZ when Python loaded the wrong module.
        return Reading(sample, source, settings, xyz, None, None, origin, str(error), dependency_missing=True)  # Lets raw plots work and reports the environment issue.
    except ValueError as error:  # Keeps the source reading even when its values are invalid for the chosen conversion.
        return Reading(sample, source, settings, xyz, None, None, origin, str(error))  # Records the measurement problem beside the row.
    if settings.observer != "2°":  # A 10° observer cannot be shown accurately as standard sRGB.
        return Reading(sample, source, settings, xyz, lab, None, origin, "sRGB preview requires 2° XYZ")  # Keeps valid Lab data available for compatible comparisons.
    return Reading(sample, source, settings, xyz, lab, to_srgb(xyz, settings), origin)  # Keeps the scientific values and display color together.

def load_readings(path, sheet=None):  # Imports a delimited table or a specific worksheet into independent library readings.
    table = load_table(path, sheet)  # Reads the requested CSV or Excel worksheet.
    roles = guess_columns(table.columns)  # Maps known sample, XYZ and spectral column names.
    if not all(roles[axis] for axis in "XYZ"):  # Leaves incomplete XYZ out of automatic conversion.
        roles.update(dict.fromkeys("XYZ", ""))  # Allows import of a valid spectral-only table.
    if not all(roles[role] for role in ("Wavelength", "Spectral value")):  # Avoids grouping wide tables as long spectra.
        roles.update(dict.fromkeys(("Wavelength", "Spectral value"), ""))  # Clears an incomplete spectral mapping.
    conditions = export_xyz_conditions(roles)  # Reads the instrument white and observer from the actual XYZ headers.
    if conditions and conditions[0] not in ILLUMINANTS:  # Keeps an unsupported illuminant from silently using a default.
        raise ValueError(f"Unsupported recorded illuminant {conditions[0]}. Use Advanced import to map the spectrum.")  # Directs the user to the manual import path.
    samples = measurements_from_table(table, roles)  # Imports every usable source row without selecting it for comparison.
    if not samples:  # Reports files that require manual column mapping.
        raise ValueError("No XYZ or spectrum was recognized. Choose the sheet and columns in Advanced import.")  # Preserves a recovery path for other export formats.
    white_point, observer = conditions or ("D65", "2°")  # Uses documented defaults only when the headers lack measurement conditions.
    settings = ColorSettings(illuminant=white_point, observer=observer)  # Starts with the documented instrument scale of white Y=100.
    if any(sample.specular.upper() in {"SCI", "SCE"} and sample.spectrum and 1 < max(value for _, value in sample.spectrum) <= 150 for sample in samples):  # Detects percent-scale reflectance in SCI/SCE exports.
        settings = replace(settings, spectral_units=SPECTRAL_UNITS[1])  # Gives the spectral curve its reflectance units.
    source = f"{Path(path).name} / {sheet}" if sheet is not None else Path(path).name  # Keeps Excel readings traceable to their sheet.
    if not conditions:  # Distinguishes inferred conditions from settings recorded by the instrument.
        source += " · default settings"  # Labels the assumed import conditions in the library.
    return [prepare_reading(sample, settings, source) for sample in samples]  # Converts rows independently while preserving file order.


def load_file_readings(path):  # Imports every measurement-bearing worksheet and reports sheets that could not be imported.
    sheets = workbook_sheets(path) or [None]  # Enumerates all Excel sheets or the single delimited table.
    readings, skipped = [], []  # Keeps successful rows and individual sheet failures.
    for sheet in sheets:  # Checks each worksheet rather than stopping after the first.
        try:  # Allows valid sheets in the same workbook to remain usable.
            readings.extend(load_readings(path, sheet))  # Adds every measurement in this table.
        except Exception as error:  # Preserves other measurements if a sheet reader fails or a table needs manual mapping.
            label = f"{Path(path).name} / {sheet}" if sheet else Path(path).name  # Identifies the exact table that could not be imported.
            skipped.append(f"{label}: {error}")  # Reports the reason beside the loaded data.
    return readings, skipped  # Returns every valid reading with the skipped-table diagnostics.


def compare_readings(target, sample):  # Computes a CIEDE2000 difference only for comparable measurements.
    if target is None:  # A target is always a choice made by the user.
        return Difference(None, None, "Choose a target")  # Leaves the color comparison undefined until a target exists.
    if target.lab is None or sample.lab is None:  # ΔE00 needs CIELAB for both readings.
        return Difference(None, None, "XYZ or Lab unavailable")  # Avoids inventing a difference from incomplete data.
    if (target.settings.illuminant, target.settings.observer) != (sample.settings.illuminant, sample.settings.observer):  # Checks that both readings use the same CIE reference conditions.
        return Difference(None, None, "Different illuminants or observers")  # Explains how to obtain comparable coordinates.
    modes = {reading.measurement.specular.strip().upper() for reading in (target, sample) if reading.measurement.specular.strip()}  # Identifies the known measurement geometries.
    if len(modes) > 1:  # SCI and SCE can measure substantially different reflectance on the same physical sample.
        return Difference(None, None, "Different specular modes")  # Avoids giving a tolerance result for measurements taken in different modes.
    delta = float(load_colour_science().delta_E(target.lab, sample.lab, method="CIE 2000"))  # Computes the standard color difference from the two Lab triplets.
    components = tuple(float(value) for value in sample.lab - target.lab)  # Reports the signed differences in sample-minus-target order.
    return Difference(delta, components)  # Exposes the values for the comparison table and chat.


def format_value(reading, space):  # Formats a library reading in the selected color space.
    if reading.dependency_missing and (reading.xyz is None or space in {"CIELAB", "CIELCh (ab)", "sRGB"}):  # Leaves raw XYZ and xyY available without the library.
        return "Requires colour-science"  # Keeps the detailed environment message in the library instead of repeating it on each patch.
    if reading.xyz is None:  # Some readings contain a spectrum but no usable tristimulus values.
        return reading.issue or "XYZ unavailable"  # Shows the reason instead of a fabricated color coordinate.
    if space == "CIE XYZ":  # Shows the file's selected instrument scale when requested.
        x, y, z = reading.xyz * reading.settings.xyz_scale  # Scales XYZ back to the source display convention.
        return f"X {x:.3f} · Y {y:.3f} · Z {z:.3f}"  # Reports each coordinate with a clear label.
    if space == "sRGB" and reading.display is None:  # Avoids attempting an unavailable or incompatible display conversion.
        return reading.issue  # Explains the condition that prevents the preview.
    if space in {"CIELAB", "CIELCh (ab)"} and reading.lab is None:  # Avoids retrying a color function that failed when preparing the reading.
        return reading.issue or "Lab unavailable"  # Shows the actual setup or measurement requirement.
    return convert_xyz(reading.xyz, space, reading.settings)  # Uses the shared color conversion and number formatting.


def _chart_axes(x_label, y_label):  # Creates a neutrally styled chart that fits a measurement panel.
    figure = Figure(figsize=(5.15, 3.02), dpi=155, facecolor="white", layout="constrained")  # Leaves room for labels in both a sidebar card and the chat.
    axes = figure.add_subplot()  # Adds the chart's only plotting area.
    axes.set(xlabel=x_label, ylabel=y_label)  # Identifies the measured variables and units.
    axes.spines[["top", "right"]].set_visible(False)  # Uses only the two axes needed to read the values.
    axes.tick_params(labelsize=9.5, colors="#49415F")  # Keeps plotted values readable in a compact comparison panel.
    axes.grid(alpha=.14, linewidth=.75)  # Adds reference lines behind the measured data.
    axes.set_axisbelow(True)  # Keeps the grid separate from the visible series.
    return figure, axes  # Returns the plot container and its axes.


def spectral_comparison(readings):  # Overlays checked samples and the target on their actual wavelength axes.
    available = [reading for reading in readings if len(reading.measurement.spectrum) >= 2]  # Skips readings without a usable curve.
    if not available:  # Does not draw a chart with no spectral measurements.
        return None, "No spectrum in the selected readings."  # Shows why the spectral panel is empty.
    figure, axes = _chart_axes("Wavelength (nm)", "Spectral value")  # Labels the shared wavelength axis.
    units = {reading.settings.spectral_units.split(" (")[0] for reading in available}  # Checks whether the displayed series share a physical quantity.
    if len(units) > 1:  # Does not overlay unmatched units on one scale.
        return None, "Choose readings with compatible spectral units."  # Explains why the spectra have not been combined.
    known = next(iter(units)) in {"Reflectance", "Transmittance"}  # Leaves arbitrary data on its recorded scale.
    if known:  # Shows percentage units for both percent and factor inputs.
        axes.set_ylabel(f"{next(iter(units))} (%)")  # Identifies the quantity and common comparison units.
    for index, reading in enumerate(available):  # Plots every selected reading with a compatible spectrum.
        waves, values = np.asarray(reading.measurement.spectrum).T  # Keeps the actual recorded wavelength spacing.
        if known and reading.settings.spectral_units.endswith("(0–1)"):  # Converts fractions to the chart's percentage scale.
            values = values * 100  # Keeps percent and fractional exports comparable.
        label = reading.label if len(reading.label) <= 24 else reading.label[:21] + "…"  # Fits comparably sized legend entries in the plot.
        axes.plot(waves, values, label=label, color=COLORS[index % len(COLORS)], linewidth=1.7, linestyle=("-", "--", ":", "-.")[index % 4])  # Distinguishes sample traces by line style and color.
    _sample_legend(figure, axes)  # Limits the visible legend without limiting the plotted spectra.
    note = _plot_coverage(len(available), len(readings), "wavelength data")  # Identifies how many selected readings contributed a spectrum.
    return figure_image(figure), note  # Supplies the complete plot to the workspace and the chat.


def _lab_chroma_hue(lab):  # Converts Lab rectangular chromatic components to C* and h° without requiring another library call.
    chroma = float(np.hypot(lab[1], lab[2]))  # Uses the standard C*ab distance from the neutral axis.
    hue = float(np.degrees(np.arctan2(lab[2], lab[1])) % 360.0)  # Reports hue angle in the conventional 0–360° range.
    return chroma, hue  # Shares the same values across polar and scalar comparison charts.


def spectral_difference_comparison(target, samples):  # Shows sample-minus-target spectral differences over the wavelengths they share.
    if target is None or len(target.measurement.spectrum) < 2:  # A spectral difference needs a target spectrum.
        return None, "Choose a target with wavelength data to display spectral differences."  # Explains the required reference.
    target_unit = target.settings.spectral_units.split(" (")[0]  # Compares the physical spectral quantity before drawing differences.
    target_waves, target_values = np.asarray(target.measurement.spectrum, dtype=float).T  # Reads the target spectrum on its recorded wavelength axis.
    if target_unit in {"Reflectance", "Transmittance"} and target.settings.spectral_units.endswith("(0–1)"):
        target_values = target_values * 100  # Normalizes fractional reflectance/transmittance to percentage for a readable difference scale.
    figure, axes = _chart_axes("Wavelength (nm)", "Sample − target")  # Uses zero as the visual reference for a perfect spectral match.
    axes.axhline(0, color="#766A87", linewidth=.9)  # Makes positive and negative deviations immediately visible.
    plotted, skipped = 0, []  # Tracks usable sample spectra and incompatible selections.
    for index, sample in enumerate(samples):  # Preserves the library selection order.
        if len(sample.measurement.spectrum) < 2 or sample.settings.spectral_units.split(" (")[0] != target_unit:
            skipped.append(sample.label)  # Does not subtract unrelated or missing spectral quantities.
            continue
        waves, values = np.asarray(sample.measurement.spectrum, dtype=float).T  # Reads the sample on its actual instrument grid.
        if target_unit in {"Reflectance", "Transmittance"} and sample.settings.spectral_units.endswith("(0–1)"):
            values = values * 100  # Uses the same percentage scale as the target.
        low, high = max(target_waves.min(), waves.min()), min(target_waves.max(), waves.max())  # Restricts comparison to measured overlap.
        grid = target_waves[(target_waves >= low) & (target_waves <= high)]  # Prefers the target's real measurement bands.
        if len(grid) < 2:
            skipped.append(sample.label)  # Avoids fabricating a curve where the spectra do not overlap sufficiently.
            continue
        target_interp = np.interp(grid, target_waves, target_values)  # Aligns both spectra on the same wavelength positions.
        sample_interp = np.interp(grid, waves, values)  # Interpolates only inside the measured overlap.
        label = sample.label if len(sample.label) <= 24 else sample.label[:21] + "…"  # Keeps compact legends readable.
        axes.plot(grid, sample_interp - target_interp, label=label, color=COLORS[index % len(COLORS)], linewidth=1.65, linestyle=("-", "--", ":", "-.")[index % 4])  # Draws the signed spectral residual.
        plotted += 1
    if not plotted:
        return None, "No selected samples have compatible wavelength data with the current target."  # Keeps an empty plot from implying a valid comparison.
    axes.set_ylabel(f"Δ {target_unit} (%)" if target_unit in {"Reflectance", "Transmittance"} else "Spectral difference")  # Names the difference scale explicitly.
    _sample_legend(figure, axes)  # Identifies each residual curve.
    note = f"{plotted} sample{'s' if plotted != 1 else ''} plotted as sample minus target."  # States the subtraction direction.
    if skipped:
        note += f" {len(skipped)} selected sample{'s were' if len(skipped) != 1 else ' was'} skipped for missing, non-overlapping, or incompatible spectral data."  # Discloses omissions.
    return figure_image(figure), note  # Returns the compact residual chart.


def uv_chromaticity_comparison(readings):  # Plots CIE 1976 u'v' chromaticity directly from XYZ.
    eligible = [reading for reading in readings if reading.xyz is not None and (reading.xyz[0] + 15 * reading.xyz[1] + 3 * reading.xyz[2]) > 0]  # Excludes undefined chromaticities only.
    if not eligible:
        return None, "Select readings with nonzero XYZ to plot CIE 1976 u'v'."  # Explains what the plot requires.
    figure, axes = _chart_axes("u'", "v'")  # Labels the uniform chromaticity coordinates.
    for index, reading in enumerate(eligible):
        x, y, z = reading.xyz  # Uses the normalized XYZ already prepared for the reading.
        denominator = x + 15 * y + 3 * z  # Applies the CIE 1976 UCS denominator.
        u_prime, v_prime = 4 * x / denominator, 9 * y / denominator  # Converts XYZ to u'v'.
        label = reading.label if len(reading.label) <= 22 else reading.label[:19] + "…"  # Fits names beside the chart.
        axes.scatter(u_prime, v_prime, color=COLORS[index % len(COLORS)], marker=MARKERS[index % len(MARKERS)], s=45, edgecolors="white", linewidths=.8, label=label, zorder=4)  # Marks each measured chromaticity.
    axes.set_aspect("equal", adjustable="datalim")  # Keeps u' and v' unit lengths comparable.
    _sample_legend(figure, axes)  # Labels the selected readings.
    return figure_image(figure), _plot_coverage(len(eligible), len(readings), "defined u', v'")  # Reports the actual plotted coverage.


def lab_3d_comparison(readings):  # Displays L*, a*, and b* together in a compact static 3D scatter plot.
    eligible = [reading for reading in readings if reading.lab is not None]  # Keeps only readings with valid Lab coordinates.
    if not eligible:
        return None, "Select readings with CIELAB coordinates to display the 3D Lab plot."  # Avoids placeholder points.
    figure = Figure(figsize=(5.15, 3.02), dpi=155, facecolor="white", layout="constrained")  # Matches the existing chart-card dimensions.
    axes = figure.add_subplot(projection="3d")  # Uses a true Matplotlib 3D coordinate system without changing the GUI.
    for index, reading in enumerate(eligible):
        lightness, a_star, b_star = reading.lab  # Reads the three CIELAB coordinates.
        label = reading.label if len(reading.label) <= 22 else reading.label[:19] + "…"  # Keeps the legend compact.
        axes.scatter(a_star, b_star, lightness, color=COLORS[index % len(COLORS)], marker=MARKERS[index % len(MARKERS)], s=38, label=label, depthshade=True)  # Places each sample in Lab space.
    axes.set(xlabel="a*", ylabel="b*", zlabel="L*")  # Names all three CIELAB dimensions.
    axes.tick_params(labelsize=8)  # Keeps three axes legible inside the compact panel.
    axes.view_init(elev=23, azim=-58)  # Chooses a readable fixed viewpoint for the static dashboard image.
    _sample_legend(figure, axes)  # Identifies plotted readings without changing navigation or layout.
    return figure_image(figure), _plot_coverage(len(eligible), len(readings), "CIELAB coordinates")  # Returns the rendered 3D view.


def component_difference_comparison(target, samples):  # Compares signed ΔL*, Δa*, and Δb* values against the selected target.
    if target is None or target.lab is None:
        return None, "Choose a target with CIELAB coordinates to display component differences."  # Requires a Lab reference.
    results, skipped = [], []  # Stores only scientifically comparable Lab pairs.
    target_mode = target.measurement.specular.strip().upper()  # Preserves the same specular compatibility rule as ΔE00.
    for sample in samples:
        sample_mode = sample.measurement.specular.strip().upper()  # Reads the sample's measurement geometry when present.
        compatible = sample.lab is not None and (target.settings.illuminant, target.settings.observer) == (sample.settings.illuminant, sample.settings.observer) and not (target_mode and sample_mode and target_mode != sample_mode)  # Requires matched CIE conditions and geometry.
        if not compatible:
            skipped.append(sample.label)  # Withholds signed differences when conditions do not match.
            continue
        results.append((sample.label, np.asarray(sample.lab) - np.asarray(target.lab)))  # Uses sample-minus-target order throughout.
    if not results:
        return None, "No selected samples have compatible Lab coordinates with the current target."  # Prevents an empty comparison chart.
    figure, axes = _chart_axes("Sample", "Difference")  # Uses grouped bars for the three signed components.
    positions = np.arange(len(results))  # Gives each comparable sample one category.
    width = .22  # Fits ΔL*, Δa*, and Δb* side by side.
    labels = ("ΔL*", "Δa*", "Δb*")  # Names the standard signed Lab component differences.
    for component, label in enumerate(labels):
        values = [float(delta[component]) for _, delta in results]  # Extracts one component across all samples.
        axes.bar(positions + (component - 1) * width, values, width=width, label=label)  # Lets Matplotlib assign restrained default colors.
    axes.axhline(0, color="#766A87", linewidth=.85)  # Shows the target baseline.
    axes.set_xticks(positions, [name if len(name) <= 16 else name[:13] + "…" for name, _ in results], rotation=18 if len(results) > 3 else 0)  # Keeps sample labels readable.
    _sample_legend(figure, axes)  # Identifies the three components without covering their bars.
    note = f"Signed Lab differences for {len(results)} sample{'s' if len(results) != 1 else ''} (sample minus target)."  # Defines the sign convention.
    if skipped:
        note += f" {len(skipped)} selected sample{'s were' if len(skipped) != 1 else ' was'} not comparable under the current conditions."  # Reports omitted readings.
    return figure_image(figure), note  # Returns the grouped component chart.


def lightness_comparison(readings):  # Compares L* values for all selected readings.
    eligible = [reading for reading in readings if reading.lab is not None]  # Requires valid CIELAB lightness.
    if not eligible:
        return None, "Select readings with CIELAB coordinates to compare L*."  # Explains the missing input.
    figure, axes = _chart_axes("Reading", "L*")  # Uses a simple categorical lightness chart.
    positions = np.arange(len(eligible))  # Gives each reading one bar.
    values = [float(reading.lab[0]) for reading in eligible]  # Reads CIELAB lightness directly.
    bars = axes.bar(positions, values, color=[COLORS[index % len(COLORS)] for index in range(len(eligible))], width=.66)  # Uses the same stable palette as the other plots.
    axes.set_xticks(positions, [reading.label if len(reading.label) <= 16 else reading.label[:13] + "…" for reading in eligible], rotation=18 if len(eligible) > 3 else 0)  # Fits names in the compact card.
    axes.set_ylim(0, max(100, max(values) * 1.08))  # Uses the conventional Lab lightness scale while allowing nonstandard data to remain visible.
    for bar, value in zip(bars, values):
        axes.text(bar.get_x() + bar.get_width() / 2, value, f"{value:.1f}", ha="center", va="bottom", fontsize=8)  # Labels exact L* values.
    return figure_image(figure), _plot_coverage(len(eligible), len(readings), "CIELAB L*")  # Reports coverage.


def chroma_comparison(readings):  # Compares C*ab magnitude for all selected Lab readings.
    eligible = [reading for reading in readings if reading.lab is not None]  # Requires a* and b* coordinates.
    if not eligible:
        return None, "Select readings with CIELAB coordinates to compare chroma C*."  # Explains the required input.
    figure, axes = _chart_axes("Reading", "C*ab")  # Uses bars for direct magnitude comparison.
    positions = np.arange(len(eligible))  # Gives each reading one category.
    values = [_lab_chroma_hue(reading.lab)[0] for reading in eligible]  # Computes C*ab from a* and b*.
    bars = axes.bar(positions, values, color=[COLORS[index % len(COLORS)] for index in range(len(eligible))], width=.66)  # Uses the same sample palette.
    axes.set_xticks(positions, [reading.label if len(reading.label) <= 16 else reading.label[:13] + "…" for reading in eligible], rotation=18 if len(eligible) > 3 else 0)  # Keeps labels visible.
    axes.set_ylim(bottom=0)  # Chroma magnitude cannot be negative.
    for bar, value in zip(bars, values):
        axes.text(bar.get_x() + bar.get_width() / 2, value, f"{value:.1f}", ha="center", va="bottom", fontsize=8)  # Labels exact C* values.
    return figure_image(figure), _plot_coverage(len(eligible), len(readings), "CIELAB a*, b*")  # Reports coverage.


@lru_cache(maxsize=1)  # The CIE 1931 diagram geometry stays fixed between selections.
def _cie_background():  # Builds a CIE 1931 spectral locus with an illustrative display-color background.
    colour = load_colour_science()  # Loads the verified CIE observer and sRGB matrices.
    observer = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"]  # Uses the standard 2° color-matching functions.
    locus = colour.XYZ_to_xy(observer[np.arange(380.0, 701.0, 2.0)])  # Converts spectral samples to chromaticity coordinates.
    locus = np.vstack((locus, locus[0]))  # Closes the locus along the line of purples.
    xx, yy = np.meshgrid(np.linspace(0, .8, 265), np.linspace(.001, .9, 285))  # Builds a fixed plotting grid in x and y.
    points = np.column_stack((xx.ravel(), yy.ravel()))  # Prepares coordinates for the inside-locus mask.
    inside = FigurePath(locus).contains_points(points).reshape(xx.shape)  # Clips the background to the actual observer locus.
    xyz = np.stack((xx / yy, np.ones_like(xx), (1 - xx - yy) / yy), axis=-1)  # Maps a unit luminance to each chromaticity location.
    matrix = colour.RGB_COLOURSPACES["sRGB"].matrix_XYZ_to_RGB  # Converts the illustrative background to display primaries.
    linear = xyz @ matrix.T  # Converts the whole grid with a single NumPy operation.
    linear = np.clip(linear / np.maximum(1, linear.max(axis=-1, keepdims=True)), 0, 1)  # Keeps the background displayable without claiming measured brightness.
    color = colour.models.eotf_inverse_sRGB(linear)  # Encodes the illustrative colors for the display.
    return locus, np.dstack((color, inside * .80))  # Returns the boundary and masked display image.


def chromaticity_comparison(readings):  # Plots actual selected 2° measurements over the CIE 1931 locus.
    eligible = [reading for reading in readings if reading.xyz is not None and reading.xyz.sum() > 0]  # Skips only undefined or missing chromaticity values.
    if not eligible:  # An empty or incompatible selection cannot be plotted against this observer.
        return None, "Select a reading with nonzero XYZ to plot CIE chromaticity."  # Explains which readings can populate the diagram.
    figure, axes = _chart_axes("x", "y")  # Labels the two chromaticity axes.
    cie1931 = all(reading.settings.observer == "2°" for reading in eligible)  # Uses the CIE 1931 background only for 2° coordinates.
    backdrop_available = cie1931  # Tracks whether the optional CIE 1931 background can be drawn.
    if cie1931:  # Provides the spectral locus when the color library is available.
        try:  # Keeps recorded XYZ chromaticity usable even without Colour Science.
            locus, backdrop = _cie_background()  # Reuses a correct 2° background when installed.
        except ColourScienceUnavailable:  # Falls back to a regular x-y plot with the actual measured points.
            backdrop_available = False  # Suppresses only the illustrative background.
        else:  # The validated observer data is available.
            axes.imshow(backdrop, extent=(0, .8, 0, .9), origin="lower", interpolation="bilinear", aspect="auto")  # Draws illustrative chromaticity colors.
            axes.plot(locus[:, 0], locus[:, 1], color="#453A54", linewidth=.75)  # Draws the spectral locus and line of purples.
    for index, reading in enumerate(eligible):  # Includes every selected chromaticity point that is defined.
        x, y = reading.xyz[:2] / reading.xyz.sum()  # Computes x and y directly from measured tristimulus values.
        label = reading.label if len(reading.label) <= 22 else reading.label[:19] + "…"  # Reserves room within the legend.
        axes.scatter(x, y, color=COLORS[index % len(COLORS)], marker=MARKERS[index % len(MARKERS)], s=43, edgecolors="white", linewidths=.8, label=label, zorder=5)  # Keeps points visible against the gamut illustration.
    axes.set(xlim=(0, .8), ylim=(0, .9), aspect="equal")  # Makes the CIE axes comparable in scale.
    _sample_legend(figure, axes)  # Labels points while keeping the legend from obscuring them.
    note = _plot_coverage(len(eligible), len(readings), "defined x, y")  # Reflects actual points plotted.
    if not cie1931:  # Explains the neutral background when readings may use the 10° observer.
        observers = ", ".join(dict.fromkeys(reading.settings.observer for reading in eligible))  # Identifies the observers actually represented.
        note += f" Coordinates shown as recorded for observers {observers}."  # Avoids implying that 10° points belong to a 2° diagram.
    elif not backdrop_available:  # Explains why the measured points appear without the illustrative locus.
        note += " The spectral background requires colour-science."  # Preserves useful raw data while identifying the missing component.
    return figure_image(figure), note  # Returns the selected x, y view with its measurement note.



def delta_e_comparison(target, samples, tolerance=None):  # Plots the same verified ΔE00 results already shown in the comparison table.
    if target is None:  # A color difference needs an explicit reference.
        return None, "Choose a target to display the ΔE00 comparison plot."  # Keeps the chart honest when no reference is set.
    results = []  # Collects only samples that can be compared under compatible conditions.
    skipped = []  # Tracks why a selected sample could not receive a ΔE00 value.
    for sample in samples:  # Preserves the user's selected sample order.
        difference = compare_readings(target, sample)  # Reuses the exact CIEDE2000 validation and calculation used by the table.
        if difference.value is None:  # Leaves incompatible measurements out of the numerical bar chart.
            skipped.append(sample.label)  # Records that the sample remains selected but is not plotted.
            continue  # Moves to the next sample without inventing a value.
        results.append((sample.label, difference.value))  # Stores the verified comparison value.
    if not results:  # Avoids showing an empty set of axes as if a comparison succeeded.
        return None, "No selected samples have a compatible ΔE00 comparison with the current target."  # Points the user back to target/settings compatibility.
    figure, axes = _chart_axes("Sample", "ΔE00")  # Uses the same compact chart styling as the other measurement plots.
    positions = np.arange(len(results))  # Gives each comparable sample one bar position.
    values = [value for _, value in results]  # Separates the measured distances for plotting and labels.
    bars = axes.bar(positions, values, color="#6F35D3", width=.64)  # Uses the application purple without changing the surrounding GUI.
    axes.set_xticks(positions, [label if len(label) <= 18 else label[:15] + "…" for label, _ in results], rotation=18 if len(results) > 3 else 0)  # Keeps sample names readable.
    if tolerance is not None:  # Shows the same acceptance threshold used by the difference table.
        axes.axhline(tolerance, color="#A53D43", linestyle="--", linewidth=1.1, label=f"Tolerance {tolerance:g}")  # Makes the threshold visible without recoloring every bar.
        _sample_legend(figure, axes)  # Identifies the threshold line below the plotting area.
    for bar, value in zip(bars, values):  # Labels each bar with its exact calculated distance.
        axes.text(bar.get_x() + bar.get_width() / 2, value, f"{value:.2f}", ha="center", va="bottom", fontsize=8)  # Keeps the chart useful at compact sizes.
    axes.set_ylim(bottom=0)  # ΔE00 is a nonnegative distance.
    note = f"{len(results)} sample{'s' if len(results) != 1 else ''} compared with target {target.label}."  # States exactly what was plotted.
    if skipped:  # Discloses selected readings omitted by compatibility checks.
        note += f" {len(skipped)} selected sample{'s were' if len(skipped) != 1 else ' was'} not comparable under the current conditions."  # Avoids silent omission.
    return figure_image(figure), note  # Returns the chart in the same image format as the existing workspace plots.

def _sample_legend(figure, axes):  # Keeps series labels outside the data area so compact plots remain readable.
    handles, labels = axes.get_legend_handles_labels()  # Reads the actual plotted entries.
    size = min(8, len(handles))  # Fits the legend to the dashboard card.
    if size:  # Avoids an unnecessary legend on an empty chart.
        columns = min(4, size)  # Uses a compact horizontal legend instead of covering plotted marks.
        legend = axes.legend(
            handles[:size], labels[:size], loc="upper center", bbox_to_anchor=(0.5, -0.20),
            frameon=False, fontsize=8.0, ncols=columns, borderaxespad=0.0,
            columnspacing=0.9, handlelength=1.6, handletextpad=0.45,
        )  # Places the legend below the axes but inside the figure card.
        legend.set_in_layout(True)  # Lets Matplotlib reserve room for the external legend.


def _plot_coverage(plotted, selected, required):  # Explains incomplete coordinates or abbreviated legends without dropping measured rows silently.
    note = f"{plotted} of {selected} selected readings plotted." if plotted != selected else f"{plotted} selected readings plotted."  # States the true number of displayed readings.
    if plotted != selected:  # Gives a direct reason when a selected row lacks usable data.
        note += f" Other readings lack {required}."  # Names the field required for this graph.
    if plotted > 8:  # The series remain visible even when every legend entry would not fit.
        note += " The legend lists the first 8 names."  # Separates plotted data from legend display.
    return note  # Returns an explanation for the chart and the chat.


def plot_space_title(space):  # Labels each chart with the measurements it actually represents.
    titles = {  # Maps the selected color space to an appropriate graph.
        "CIELAB": "CIELAB · a* vs b*",  # Shows Cartesian chromatic components.
        "CIELCh (ab)": "CIELCh · Hue & Chroma",  # Shows hue angle around the chroma radius.
        "CIE xyY": "CIE xyY · Chromaticity (x, y)",  # Shows the chromaticity part of xyY.
        "CIE XYZ": "CIE XYZ · Tristimulus Values",  # Compares three tristimulus coordinates.
        "sRGB": "sRGB · Red, Green & Blue",  # Shows display-encoded channel values.
    }  # Ends the label mapping.
    return titles[space]  # Uses the same naming in the workspace and chat.


def color_space_comparison(readings, space):  # Selects a meaningful visualization for the current color space.
    if space == "CIE xyY":  # Uses measured x and y for chromaticity.
        return chromaticity_comparison(readings)  # Retains the CIE locus where observer conditions permit it.
    if space in {"CIELAB", "CIELCh (ab)"}:  # The two Lab-based models use the reading's recorded Lab coordinates.
        eligible = [reading for reading in readings if reading.lab is not None]  # Preserves samples with calculated chromatic components.
    elif space == "sRGB":  # sRGB channels require a compatible display conversion.
        eligible = [reading for reading in readings if reading.display is not None]  # Excludes unavailable 10° preview values.
    else:  # The XYZ chart requires valid tristimulus coordinates.
        eligible = [reading for reading in readings if reading.xyz is not None]  # Keeps samples with complete XYZ.
    if not eligible:  # Keeps the graph empty when the requested coordinates are unavailable.
        if any(reading.dependency_missing for reading in readings):  # Distinguishes an import-environment error from a missing sample selection.
            return None, "This plot requires colour-science in the selected Python environment. See the library message."  # Points to the actionable setup message.
        return None, f"Select readings with {space} coordinates to display this plot."  # Explains what data the plot needs.
    colors = [COLORS[index % len(COLORS)] for index, _ in enumerate(eligible)]  # Assigns stable series colors within the selected readings.
    if space == "CIELAB":  # Shows the a* and b* components of the Lab measurements.
        figure, axes = _chart_axes("a* · green to red", "b* · blue to yellow")  # Labels the two opponent-color axes.
        axes.axvline(0, color="#A79ABB", linewidth=.7)  # Marks the neutral a* axis.
        axes.axhline(0, color="#A79ABB", linewidth=.7)  # Marks the neutral b* axis.
        for index, reading in enumerate(eligible):  # Places every selected Lab reading on the chart.
            axes.scatter(reading.lab[1], reading.lab[2], label=reading.label, color=colors[index], marker=MARKERS[index % len(MARKERS)], s=44, zorder=3)  # Marks the measured chromatic components.
        axes.set_aspect("equal", adjustable="datalim")  # Gives a* and b* equal unit lengths.
    elif space == "CIELCh (ab)":  # Shows the polar form of the Lab chromatic plane.
        figure = Figure(figsize=(5.15, 3.02), dpi=155, facecolor="white", layout="constrained")  # Keeps radial labels inside the figure panel.
        axes = figure.add_subplot(projection="polar")  # Uses hue for angle and chroma for distance from neutral.
        axes.set_title("Hue h° · Chroma C*", fontsize=10)  # Identifies what the angle and radial scale represent.
        axes.tick_params(labelsize=8.5)  # Keeps hue markings legible within the compact card.
        for index, reading in enumerate(eligible):  # Includes every selected Lab-derived hue and chroma pair.
            chroma, hue = _lab_chroma_hue(reading.lab)  # Converts rectangular Lab coordinates to polar form without another dependency call.
            axes.scatter(np.deg2rad(hue), chroma, label=reading.label, color=colors[index], marker=MARKERS[index % len(MARKERS)], s=44, zorder=3)  # Positions the sample by hue and chroma.
    else:  # Uses grouped bars for the three independent XYZ or display channels.
        rgb = space == "sRGB"  # Determines whether coordinates are RGB-encoded or relative XYZ.
        labels = tuple("RGB" if rgb else "XYZ")  # Names the three categories in the plotted order.
        figure, axes = _chart_axes("Channel", "sRGB (0–255)" if rgb else "XYZ (white Y = 100)")  # States the scale used for each set of bars.
        ticks = np.arange(3)  # Allocates one group per channel.
        width = min(.23, .84 / len(eligible))  # Fits all selected samples side by side in each group.
        for index, reading in enumerate(eligible):  # Includes every selected reading with coordinates for this space.
            values = reading.display.rgb if rgb else reading.xyz * 100  # Uses encoded RGB or normalizes XYZ to one displayed white scale.
            offset = (index - (len(eligible) - 1) / 2) * width  # Centers the sample bars around each channel tick.
            axes.bar(ticks + offset, values, width=width, color=colors[index], label=reading.label)  # Plots all measured or rendered channel values.
        axes.set_xticks(ticks, labels)  # Names the horizontal channel categories.
        if rgb:  # Keeps the sRGB scale fixed across selections.
            axes.set_ylim(0, 255)  # Preserves the full encoded display-channel range.
    _sample_legend(figure, axes)  # Shows the sample names that fit without obscuring the selected data.
    note = _plot_coverage(len(eligible), len(readings), f"{space} coordinates")  # Names the relevant omitted quantity when needed.
    if space == "sRGB" and any(reading.display.clipped for reading in eligible):  # Distinguishes display values from out-of-gamut source colors.
        note += " Out-of-gamut colors use clipped sRGB channels."  # Explains the approximation in the chart.
    return figure_image(figure), note  # Returns the space-specific graph and its coverage.
