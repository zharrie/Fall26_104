"""Read measurement tables and chart the spectra or coordinates selected in the chat."""

import csv  # Detects the separators used by instrument exports.
import io  # Keeps figure images and decoded CSV files in memory.
import re  # Recognizes measurement column names and wavelength headers.
import unicodedata  # Matches headers with or without accents.
from collections import Counter  # Scores candidate CSV delimiters.
from dataclasses import dataclass, replace  # Defines sample records and preserves metadata when renaming repeats.
from pathlib import Path  # Identifies the selected file and its format.

import numpy as np  # Normalizes numeric measurements and positions chart marks.
import pandas as pd  # Reads CSV and Excel tables and organizes rows and columns.
from matplotlib.backends.backend_agg import FigureCanvasAgg  # Renders figures off the UI thread without opening a window.
from matplotlib.figure import Figure  # Builds the graphs displayed in the conversation.
from PIL import Image  # Provides the image format already used by the chat.

from color_spaces import ILLUMINANTS, SPECTRAL_UNITS, measurement_xyz  # Shares supported instrument settings and coordinates across the tools.


CHARTS = ("Spectral curves", "XYZ components", "CIE xy chromaticity")  # Lists graphs available for a selection.
COLUMN_ROLES = ("Sample", "X", "Y", "Z", "Wavelength", "Spectral value")  # Names the column mappings shown in the dialog.
COLORS = ("#5227a2", "#087f83", "#b44528", "#2571ba", "#8d316a", "#5a740f", "#ae6008", "#35477a")  # Differentiates overlapping series.
MARKERS = ("o", "s", "^", "D", "v", "P", "X", "*")  # Differentiates series without relying on color alone.


@dataclass(frozen=True)  # Lets a worker safely use a snapshot of the user's selection.
class Measurement:  # Stores one selected sample, with XYZ, a spectrum, or both.
    name: str  # Identifies the measurement in the dialog and chat.
    xyz: tuple[float, float, float] | None  # Stores the original instrument scale until conversion.
    spectrum: tuple[tuple[float, float], ...]  # Stores sorted wavelength and value pairs.
    specular: str = ""  # Preserves the instrument's specular-component mode when available.
    created: str = ""  # Keeps the recorded date and time as written by the instrument.

    @property  # Exposes a comparison label without changing the recorded sample name.
    def label(self):  # Adds the measurement mode to outputs where it distinguishes samples.
        return f"{self.name} ({self.specular})" if self.specular else self.name  # Names the series in charts, conversions, and swatches.


def workbook_sheets(path):  # Lists the sheets in an Excel file for the user's selection.
    if Path(path).suffix.lower() == ".xlsx":  # CSV exports contain only one table.
        with pd.ExcelFile(path, engine="openpyxl") as book:  # Opens the workbook only long enough to read sheet names.
            return book.sheet_names  # Keeps the original order from Excel.
    return []  # Signals that no sheet picker is needed.


def _read_delimited(path):  # Reads common comma, semicolon, or tab separated instrument exports with pandas.
    data = Path(path).read_bytes()  # Reads the chosen file without altering it.
    for encoding in ("utf-8-sig", "utf-16", "cp1252"):  # Accepts common Windows and Excel encodings.
        try:  # Move to another encoding when decoding fails.
            text = data.decode(encoding)  # Converts the file contents to text.
            if "\x00" not in text:  # Rejects a UTF-16 export decoded incorrectly as UTF-8.
                break  # Keeps the first usable decoding.
        except UnicodeError:  # This encoding cannot represent the export.
            continue  # Attempts the next supported encoding.
    else:  # Every supported encoding failed or produced embedded null bytes.
        raise ValueError("The file could not be decoded as UTF-8, UTF-16, or Windows CSV.")  # Explains how to choose a supported export.

    def delimiter_score(delimiter):  # Prefers separators that give several records the same column count.
        reader = csv.reader(io.StringIO(text), delimiter=delimiter)  # Honors quoting and escaped delimiters.
        widths = [len(row) for _, row in zip(range(75), reader) if len(row) > 1]  # Samples records near the header.
        width, frequency = Counter(widths).most_common(1)[0] if widths else (0, 0)  # Finds the most common nontrivial record width.
        return frequency, width  # Gives repeated widths priority over unusually wide rows.

    delimiter = max((",", ";", "\t"), key=delimiter_score)  # Detects the separator without conflating decimal commas and delimiters.
    widths = (len(row) for row in csv.reader(io.StringIO(text), delimiter=delimiter))  # Includes short metadata lines and trailing columns.
    width = max(widths, default=0)  # Gives pandas enough columns to retain all records.
    if width < 2:  # A single-column document cannot hold either measurement representation.
        raise ValueError("This file needs a table with at least two columns.")  # Helps the user select a CSV, TSV, or Excel export.
    return pd.read_csv(  # Reads the records into a DataFrame without treating the first row as a header yet.
        io.StringIO(text), sep=delimiter, header=None, names=range(width),  # Keeps raw column positions for header detection.
        dtype=object, keep_default_na=False, engine="python",  # Preserves labels and locale-specific numeric text.
    )  # Returns the raw measurement table.


def _key(value):  # Normalizes header text while retaining its letters and numbers.
    raw = unicodedata.normalize("NFKD", str(value).casefold())  # Splits accented characters into base letters and marks.
    return re.sub(r"[^a-z0-9]", "", raw)  # Removes punctuation and diacritics for exact role matching.


def number(value):  # Parses a finite table value, including decimal-comma measurements.
    text = str(value).strip().removesuffix("%").replace("\u00a0", "").replace("\u202f", "").replace(" ", "")  # Removes whitespace and a literal percent suffix without altering the scale.
    if "," in text and "." in text:  # Handles numeric strings that use both decimal and grouping separators.
        decimal = "," if text.rfind(",") > text.rfind(".") else "."  # Treats the last separator as the decimal mark.
        grouping = "." if decimal == "," else ","  # Identifies the thousands grouping mark.
        text = text.replace(grouping, "").replace(decimal, ".")  # Normalizes the number to Python's decimal notation.
    try:  # Empty or nonnumeric cells are allowed in a measurement file.
        result = float(text.replace(",", "."))  # Handles both decimal conventions.
    except ValueError:  # Treats a label or blank cell as a missing numeric value.
        return None  # Lets the user view other measurements in the table.
    return result if np.isfinite(result) else None  # Excludes NaN and infinity from measurements.


def wavelength_columns(columns):  # Detects formats such as 400, 400 nm, 400[nm], or R_400.
    detected = {}  # Keeps the first column found for each wavelength.
    for column in columns:  # Tests the actual labels in the workbook or CSV.
        match = re.fullmatch(  # Requires a complete spectral label instead of guessing from any embedded number.
            r"\s*(?:(?:r|s|wl|reflectance|reflectancia|transmittance|transmitancia|spectral)[ _-]*)?(\d{3,4}(?:[.,]\d+)?)\s*(?:nm|\[\s*nm\s*\]|\(\s*nm\s*\))?\s*",  # Accepts the bracketed nanometer unit used by the instrument export.
            str(column), re.IGNORECASE,  # Handles Excel's numeric headers and case variations.
        )  # Ends the wavelength-header match.
        if match:  # Columns without a wavelength-like name are not spectral bands.
            wavelength = float(match[1].replace(",", "."))  # Converts the band center to nanometers.
            if 300 <= wavelength <= 2500:  # Excludes nonphysical band headers while allowing nonvisible instrument ranges.
                detected.setdefault(wavelength, column)  # Avoids repeating a wavelength in a single spectrum.
    return sorted(detected.items())  # Returns the wavelength axis in increasing order.


def _qualified_xyz(column):  # Parses headers such as X(2°/D65) and keeps the axis and its measurement conditions.
    match = re.fullmatch(r"\s*([xyz])\s*\(\s*(2|10)\s*[°º]?\s*/\s*([a-z][a-z0-9]*)\s*\)\s*", str(column), re.IGNORECASE)  # Matches a complete instrument XYZ header.
    if match:  # Returns the axis, illuminant, and observer only for qualified columns.
        return match[1].upper(), match[3].upper(), f"{match[2]}°"  # Uses the same labels as the measurement controls.
    return None  # Leaves plain XYZ columns available for manually chosen conditions.


def export_xyz_conditions(roles):  # Reads a consistent illuminant and observer from the mapped instrument XYZ columns.
    parsed = [_qualified_xyz(roles[axis]) for axis in "XYZ"]  # Checks whether each mapped axis includes measurement conditions.
    if not any(parsed):  # Plain XYZ headings do not identify a white point or observer.
        return None  # Leaves the measurement conditions editable.
    if not all(parsed) or [item[0] for item in parsed] != list("XYZ") or len({item[1:] for item in parsed}) != 1:  # Rejects mixed conditions or axes in the wrong position.
        raise ValueError("Choose matching X, Y, and Z headers for the same illuminant and observer.")  # Keeps a measurement triplet assigned to one CIE condition.
    return parsed[0][1:]  # Returns the illuminant and observer as a pair.


def guess_columns(columns):  # Suggests mappings for common English and Spanish measurement headers.
    aliases = {  # Uses strict aliases so chromaticity x or y is not confused with a labeled XYZ coordinate.
        "Sample": ("sample", "samplename", "sampleid", "measurement", "measurementname", "dataname", "name", "label", "id", "muestra", "nombremuestra", "nombredemuestra", "identificacion", "nombre"),  # Recognizes sample IDs and labels.
        "X": ("x", "ciex", "xyzx", "xxyz", "tristimulusx", "xtristimulus"),  # Recognizes the measured X coordinate.
        "Y": ("y", "ciey", "xyzy", "yxyz", "tristimulusy", "ytristimulus"),  # Recognizes the measured Y coordinate.
        "Z": ("z", "ciez", "xyzz", "zxyz", "tristimulusz", "ztristimulus"),  # Recognizes the measured Z coordinate.
        "Wavelength": ("wavelength", "wavelengthnm", "wl", "wlnm", "nm", "lambdanm", "longituddeonda", "longituddeondanm", "nanometros", "nanometers"),  # Recognizes the long-format wavelength axis.
        "Spectral value": ("reflectance", "reflectancia", "reflectancepercent", "reflectancefactor", "transmittance", "transmitancia", "transmittancepercent", "spectralvalue", "value", "valor", "intensity", "intensidad"),  # Recognizes the corresponding spectral values.
        "Specular": ("specularcomponent", "specularmode", "specular", "componenteespecular"),  # Identifies the recorded SCI or SCE measurement mode.
        "Created": ("createddate", "measurementdate", "datetime", "datecreated", "fechacreacion"),  # Identifies the instrument timestamp.
    }  # Ends the recognized aliases.
    names = {str(column): _key(column) for column in columns}  # Normalizes each actual column name once.
    guessed = {role: next((column for column, key in names.items() if key in choices), "") for role, choices in aliases.items()}  # Finds the first plain column for each role.
    groups = {}  # Builds separate XYZ groups for each observer and illuminant.
    for column in names:  # Checks for the instrument's qualified coordinate headers.
        qualified = _qualified_xyz(column)  # Parses the axis and conditions without guessing from the data.
        if qualified:  # A plain column is already handled by the aliases above.
            axis, illuminant, observer = qualified  # Identifies the measurement group for this column.
            groups.setdefault((illuminant, observer), {}).setdefault(axis, column)  # Keeps the first column for each axis in its group.
    preferred = next((group for (illuminant, _), group in groups.items() if illuminant in ILLUMINANTS and len(group) == 3), None)  # Picks the first complete, supported set of instrument XYZ headers.
    if preferred:  # A complete instrument group supplies recorded conditions for all three axes.
        guessed.update(preferred)  # Prefers the full qualified group to plain XYZ aliases.
    return guessed  # Returns both measurement mappings and optional metadata columns.


def load_table(path, sheet=None):  # Reads a CSV, TSV, TXT, or XLSX measurement table and identifies its header.
    extension = Path(path).suffix.lower()  # Chooses the reader based on the selected export format.
    if extension == ".xlsx":  # Excel workbooks can contain multiple measurement sheets.
        frame = pd.read_excel(path, sheet_name=sheet if sheet is not None else 0, header=None, dtype=object, keep_default_na=False, engine="openpyxl")  # Reads only the selected sheet.
    elif extension in {".csv", ".tsv", ".txt"}:  # Instruments often use any of these extensions for delimited text.
        frame = _read_delimited(path)  # Detects encoding and delimiter before calling pandas.
    else:  # Other document formats may not preserve structured numeric columns.
        raise ValueError("Choose a CSV, TSV, TXT, or XLSX measurement table.")  # Lists formats the parser supports.
    if frame.empty:  # Prevents selecting a header from an empty sheet.
        raise ValueError("The selected table is empty.")  # Explains the missing measurements.

    def header_score(row):  # Recognizes headers even when the export begins with instrument metadata.
        roles = guess_columns(row)  # Looks for known measurement roles in the candidate row.
        named_xyz = all(roles[axis] for axis in "XYZ")  # Checks for a complete XYZ header.
        named_spectrum = bool(roles["Wavelength"] and roles["Spectral value"])  # Checks for named long-format spectral columns.
        bands = len(wavelength_columns(row))  # Counts column labels representing spectral bands.
        return 10 * named_xyz + 10 * named_spectrum + 5 * bool(roles["Sample"]) + min(bands, 5) * (bands > 1)  # Prefers explicit roles to metadata or numerical rows.

    candidates = [index for index, row in enumerate(frame.head(30).itertuples(index=False, name=None)) if any(str(cell).strip() for cell in row)]  # Searches the top of the table for a populated row.
    if not candidates:  # Rejects a table that does not have a usable header near the top.
        raise ValueError("No measurement header was found in the first 30 rows.")  # Gives the user a clear correction.
    header = max(candidates, key=lambda index: header_score(frame.iloc[index]))  # Uses the earliest row when scores are tied.
    used = set()  # Keeps every mapped column unambiguous.
    names = []  # Stores the final header names in the original order.
    for position, value in enumerate(frame.iloc[header], 1):  # Assigns a name to each table column.
        base = str(value).strip() or f"Column {position}"  # Labels blank column headings by their position.
        name, duplicate = base, 2  # Starts duplicate suffixes at two.
        while name in used:  # Avoids joining data from identically labeled columns.
            name = f"{base} ({duplicate})"  # Generates a unique visible label.
            duplicate += 1  # Allows more than one duplicate.
        names.append(name)  # Keeps the label available in the column pickers.
        used.add(name)  # Reserves the label for its current column.
    table = frame.iloc[header + 1:].copy()  # Retains only data rows after the chosen header.
    table.columns = names  # Applies the display labels to the DataFrame.
    populated = table.apply(lambda column: column.astype(str).str.strip().ne("")).any(axis=1)  # Identifies rows with any actual values.
    return table.loc[populated].reset_index(drop=True)  # Returns a clean table in instrument order.


def measurements_from_table(table, roles, *, include_spectra=True):  # Builds readings from mapped XYZ and optionally includes wavelength bands.
    xyz_columns = tuple(roles[axis] for axis in "XYZ")  # Reads the user's coordinate mapping.
    if any(xyz_columns) and (not all(xyz_columns) or len(set(xyz_columns)) != 3):  # Requires distinct columns covering all three coordinates.
        raise ValueError("Choose three different X, Y and Z columns or clear all three.")  # Explains how to correct the mapping.
    export_xyz_conditions(roles)  # Prevents calculations from mixing qualified coordinates with different conditions.
    metadata = guess_columns(table.columns)  # Finds the instrument metadata even when callers map only numeric columns.
    wave, value = roles["Wavelength"], roles["Spectral value"]  # Reads the optional long-table mapping.
    long_format = bool(wave and value)  # Uses long-format data only with a complete pair of columns.
    wide_columns = wavelength_columns(table.columns) if include_spectra else []  # Imports wide-format bands only if the user requests spectra.
    if include_spectra and (wave or value) and (not long_format or wave == value):  # Validates the manual mapping only when importing wavelengths.
        raise ValueError("Choose different Wavelength and Spectral value columns, or clear both fields.")  # Describes the required mapping.
    bands = [(wavelength, column) for wavelength, column in wide_columns if column not in xyz_columns]  # Keeps coordinate columns out of spectra.
    parsed = []  # Collects separate wide-format samples.
    grouped = {}  # Collects long-format bands and XYZ for each sample label.
    for index, values in enumerate(table.to_dict("records"), 1):  # Preserves source row order in the dialog.
        name = str(values.get(roles["Sample"], "")).strip()  # Reads the selected sample label when available.
        specular = str(values.get(metadata["Specular"], "")).strip()  # Retains the instrument's specular-component value.
        created = str(values.get(metadata["Created"], "")).strip()  # Retains the timestamp without guessing its locale.
        coords = tuple(number(values.get(column)) for column in xyz_columns)  # Parses the three mapped cells.
        xyz = coords if all(value is not None for value in coords) else None  # Keeps only complete XYZ triplets.
        if long_format:  # Groups rows that contain one wavelength each.
            nm, reading = number(values.get(wave)), number(values.get(value))  # Parses a wavelength and its corresponding value.
            name = name or "Spectrum"  # Groups a single unlabeled spectrum together.
            key = (name, specular)  # Keeps SCI and SCE scans separate even when they share the same sample name.
            saved_xyz, pairs, saved_date = grouped.setdefault(key, (None, {}, ""))  # Looks up readings already seen for this sample and mode.
            if xyz is not None and saved_xyz is not None and not np.allclose(xyz, saved_xyz, rtol=1e-6, atol=1e-8):  # Detects repeated sample names with different XYZ measurements.
                raise ValueError(f"{name}: conflicting XYZ values. Map a unique sample ID for long-format data.")  # Prevents mixing different measurements.
            if include_spectra and nm is not None and 300 <= nm <= 2500 and reading is not None:  # Preserves long-format sample grouping even when the spectrum is excluded.
                if nm in pairs and not np.isclose(pairs[nm], reading):  # Conflicting readings at the same wavelength cannot be resolved safely.
                    raise ValueError(f"{name}: duplicate readings at {nm:g} nm. Map a unique sample ID or separate the scans.")  # Explains the conflicting measurements.
                pairs[nm] = reading  # Stores a single value per wavelength.
            grouped[key] = (saved_xyz if saved_xyz is not None else xyz, pairs, saved_date or created)  # Retains the first timestamp and available XYZ for the scan.
        else:  # Reads one complete measurement per source row.
            spectrum = tuple((nm, reading) for nm, column in bands if (reading := number(values.get(column))) is not None)  # Keeps finite wide-format readings in wavelength order.
            if xyz is not None or spectrum:  # Excludes summary or note rows without usable measurements.
                parsed.append(Measurement(name or f"Row {index}", xyz, spectrum, specular, created))  # Preserves conditions and repeated rows from the export.
    if long_format:  # Finalizes the groups after seeing all their band rows.
        parsed = [Measurement(name, xyz, tuple(sorted(pairs.items())), specular, created) for (name, specular), (xyz, pairs, created) in grouped.items() if xyz is not None or pairs]  # Returns one sorted series per sample and mode.
    counts = Counter((sample.name, sample.specular) for sample in parsed)  # Identifies repeated readings with the same sample name and mode.
    seen = Counter()  # Counts occurrences in their original order.
    result = []  # Builds unique display names for comparisons.
    for sample in parsed:  # Retains every row even when names are duplicated.
        key = (sample.name, sample.specular)  # Compares readings that would have the same label in the chat.
        seen[key] += 1  # Numbers repeats in instrument file order.
        name = f"{sample.name} ({seen[key]})" if counts[key] > 1 else sample.name  # Identifies repeated rows without hiding the measured mode.
        result.append(replace(sample, name=name))  # Updates the display name while keeping every measured field.
    return result  # Returns the selectable samples.


def figure_image(figure, *, size=None, dpi=100):  # Renders a Matplotlib figure as an independent RGB image.
    original_size = figure.get_size_inches()  # Records the dimensions before any display-specific render.
    original_dpi = figure.dpi  # Records the original text and graphics scale.
    if size is not None:  # Uses the pixel dimensions of the canvas or chat export when supplied.
        figure.set_dpi(dpi)  # Keeps text and line sizes readable as the viewport changes.
        figure.set_size_inches(size[0] / dpi, size[1] / dpi, forward=False)  # Lets Matplotlib fit the axes to the new aspect ratio.
    try:  # Keeps the shared figure usable for the next display surface.
        canvas = FigureCanvasAgg(figure)  # Uses the off-screen renderer without changing Tk layout.
        canvas.draw()  # Draws fresh labels, axes, and measurements at the requested size.
        return Image.fromarray(np.asarray(canvas.buffer_rgba())).convert("RGB")  # Returns an independent copy of the rendered pixels.
    finally:  # Restores the figure after a workspace, Chat, or popup render.
        if size is not None:  # Keeps the native size for existing chart callers.
            figure.set_dpi(original_dpi)  # Restores the original rendering density.
            figure.set_size_inches(original_size, forward=False)  # Restores the figure's starting dimensions.


def chart_measurements(measurements, chart, settings):  # Plots the selected samples and returns the image and a text description.
    figure = Figure(figsize=(7.2, 4.5), dpi=155, layout="constrained", facecolor="white")  # Leaves room for readable axes and labels.
    axes = figure.add_subplot()  # Creates the plot area.
    axes.spines[["right", "top"]].set_visible(False)  # Keeps the chart frame light.
    axes.grid(axis="y", alpha=0.18, linewidth=0.8)  # Provides quiet reference lines for comparing values.
    axes.set_axisbelow(True)  # Keeps grid lines behind the measurements.
    labels = [sample.label if len(sample.label) <= 30 else sample.label[:27] + "…" for sample in measurements]  # Includes the instrument mode where the chart label has room.
    if chart == CHARTS[0]:  # Plots each measured spectrum on its actual wavelength axis.
        for index, (sample, label) in enumerate(zip(measurements, labels)):  # Draws one trace per selected sample.
            if len(sample.spectrum) < 2:  # A curve needs at least two readings at different wavelengths.
                raise ValueError(f"{sample.name}: select a spectrum with at least two wavelength readings.")  # Names the incomplete sample.
            wavelengths, readings = np.asarray(sample.spectrum).T  # Separates the wavelength axis from the recorded values.
            axes.plot(wavelengths, readings, label=label, color=COLORS[index % len(COLORS)], marker=MARKERS[index % len(MARKERS)], markersize=4, linewidth=1.7)  # Shows the measured points as well as the connecting line.
        axes.set(xlabel="Wavelength (nm)", ylabel="Spectral value" if settings.spectral_units == SPECTRAL_UNITS[0] else settings.spectral_units)  # Labels the actual units without guessing.
        series = "spectrum" if len(measurements) == 1 else "spectra"  # Matches the description to the selected series count.
        units = "values as recorded" if settings.spectral_units == SPECTRAL_UNITS[0] else settings.spectral_units  # Describes the actual vertical axis.
        detail = f"{len(measurements)} {series} · wavelength in nm · {units}"  # Provides a text equivalent of the plot setup.
    else:  # Both coordinate plots share the same measurement-to-XYZ step.
        rows = []  # Collects the validated XYZ values and their data origins.
        for sample in measurements:  # Resolves XYZ using the chosen instrument or spectrum settings.
            try:  # Names invalid samples without losing the cause of the error.
                rows.append(measurement_xyz(sample, settings))  # Keeps the XYZ values in relative units.
            except ValueError as error:  # Adds the selected sample name to the validation message.
                raise ValueError(f"{sample.name}: {error}") from error  # Helps identify the faulty row.
        xyz = np.asarray([coords for coords, _ in rows])  # Stacks the selected measurements for plotting.
        sources = ", ".join(dict.fromkeys(source for _, source in rows))  # Summarizes which data supplied XYZ.
        detail = f"{settings.illuminant} · {settings.observer} observer · {sources}"  # States the colorimetric settings used in the plot.
        if chart == CHARTS[1]:  # Groups X, Y, and Z component bars by sample.
            index = np.arange(len(measurements))  # Gives each sample a unique group position.
            for channel, label in enumerate("XYZ"):  # Creates a labeled series for each coordinate.
                axes.bar(index + (channel - 1) * 0.24, xyz[:, channel] * settings.xyz_scale, width=0.24, label=label, color=COLORS[channel])  # Plots the components on the chosen scale.
            axes.set_xticks(index, labels, rotation=24 if len(labels) > 2 else 0)  # Makes sample labels readable for several groups.
            axes.set(xlabel="Sample", ylabel=f"XYZ (white Y={settings.xyz_scale})")  # Identifies the relative instrument scale.
        else:  # Plots relative chromaticity x and y for each measurement.
            totals = xyz.sum(axis=1)  # Calculates X+Y+Z for the normalization.
            if np.any(totals == 0):  # Pure black has no defined chromaticity coordinates.
                raise ValueError("CIE xy chromaticity is undefined for an XYZ sample with all three values equal to zero.")  # Avoids placing black at an invented coordinate.
            points = xyz[:, :2] / totals[:, None]  # Computes x and y from the three measured tristimulus values.
            for index, ((x, y), label) in enumerate(zip(points, labels)):  # Gives each sample a stable color and marker.
                axes.scatter(x, y, s=52, label=label, color=COLORS[index % len(COLORS)], marker=MARKERS[index % len(MARKERS)])  # Places the measured chromaticity on the graph.
            axes.set(xlabel="Chromaticity x", ylabel="Chromaticity y", xlim=(0, 1), ylim=(0, 1), aspect="equal")  # Keeps both chromaticity axes on the same scale.
    title = f"{chart} · {labels[0]}" if chart == CHARTS[0] and len(labels) == 1 else chart  # Identifies a single spectral trace directly.
    axes.set_title(title, loc="left", weight="semibold", color="#161b2d")  # Names the graph and identifies the selected sample where appropriate.
    if len(measurements) > 1 or chart == CHARTS[1]:  # Uses a legend only where it identifies distinct traces or channels.
        handles, legend_labels = axes.get_legend_handles_labels()  # Reads only the plotted labels.
        columns = min(4, len(handles))  # Keeps the legend compact when several samples are selected.
        legend = axes.legend(
            handles, legend_labels, loc="upper center", bbox_to_anchor=(0.5, -0.16),
            frameon=False, fontsize=8.8, ncols=max(1, columns), borderaxespad=0.0,
            columnspacing=1.0, handlelength=1.8, handletextpad=0.5,
        )  # Places labels below the axes so they no longer cover measured data.
        legend.set_in_layout(True)  # Reserves figure space for the legend outside the plot area.
    return figure_image(figure), detail  # Returns the plot with a copyable summary.
