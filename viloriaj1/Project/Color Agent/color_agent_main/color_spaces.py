"""Convert measured or spectral CIE data to standard color spaces."""

from dataclasses import dataclass  # Groups the measurement settings and conversion results.
from functools import lru_cache  # Checks the scientific dependency once per successful import.
from importlib import import_module  # Loads the active Python environment's colour module on demand.

import numpy as np  # Handles color coordinates and spectral integration as arrays.


ILLUMINANTS = ("D65", "D50", "D55", "D75", "A")  # Offers daylight and incandescent reference whites.
OBSERVERS = {"2°": "CIE 1931 2 Degree Standard Observer", "10°": "CIE 1964 10 Degree Standard Observer"}  # Maps display labels to CIE datasets.
SPACES = ("CIELAB", "CIELCh (ab)", "CIE xyY", "sRGB")  # Lists the conversion outputs available in the chat.
XYZ_SOURCES = ("File XYZ, then spectrum", "File XYZ only", "Calculate from spectrum")  # Lets the user choose how XYZ is obtained.
SPECTRAL_UNITS = ("As recorded", "Reflectance (%)", "Reflectance (0–1)", "Transmittance (%)", "Transmittance (0–1)")  # Distinguishes physical units from arbitrary values.


@dataclass(frozen=True)  # Keeps settings stable while a worker is computing a result.
class ColorSettings:  # Describes how to interpret one set of instrument readings.
    illuminant: str = "D65"  # Sets the source white point.
    observer: str = "2°"  # Selects the CIE standard observer.
    xyz_scale: int = 100  # Indicates whether the instrument uses Y=100 or Y=1 for white.
    xyz_source: str = XYZ_SOURCES[0]  # Gives precedence to XYZ already recorded by the instrument.
    spectral_units: str = SPECTRAL_UNITS[0]  # Requires explicit units for integrating a spectrum.


@dataclass(frozen=True)  # Prevents the chart or swatch from accidentally altering a result.
class DisplayColor:  # Groups a display-ready RGB triplet with its gamut information.
    rgb: tuple[int, int, int]  # Holds encoded 8-bit RGB channel values.
    clipped: bool  # Indicates that at least one channel is outside the sRGB gamut.

    @property  # Lets callers read the matching web color as an attribute.
    def hex(self):  # Formats the 8-bit RGB channels as an uppercase HEX color.
        return "#{:02X}{:02X}{:02X}".format(*self.rgb)  # Encodes all three channels, including leading zeros.


class ColourScienceUnavailable(ImportError):  # Identifies a missing, incompatible, or shadowed Colour Science installation.
    pass  # Uses ordinary ImportError behavior with a user-facing troubleshooting message.


@lru_cache(maxsize=1)  # Reuses a properly validated installation for future measurements.
def load_colour_science():  # Checks that the active colour module provides the Colour Science API.
    install = 'Run python -m pip install --upgrade "colour-science>=0.4.6,<0.5" with the Python interpreter selected in Visual Studio.'  # Gives the installation command for the required distribution.
    try:  # Defers the import so opening an instrument file does not require color conversion.
        module = import_module("colour")  # Loads the module used by Python in the active environment.
    except (ImportError, AttributeError) as error:  # Handles missing or broken installations and their import dependencies.
        raise ColourScienceUnavailable(f"Could not load Colour Science: {error}\n{install}") from error  # Explains how to repair the selected environment.
    required = ("XYZ_to_Lab", "Lab_to_LCHab", "delta_E", "XYZ_to_xy", "xy_to_XYZ")  # Lists the functions provided by the supported scientific package.
    if not all(callable(getattr(module, name, None)) for name in required):  # Rejects the similarly named package and local shadow files.
        origin = getattr(module, "__file__", None) or "unknown location"  # Identifies the exact module Python resolved.
        detail = f"Python loaded an incompatible colour module from {origin}. This app needs colour-science and its XYZ_to_Lab function."  # Explains the original missing-attribute error.
        raise ColourScienceUnavailable(f"{detail}\n{install}\nIf a project file named colour.py shadows the package, rename that file and restart the app.")  # Offers a fix for the shadowed-module case.
    return module  # Returns only a module that exposes the expected color transforms.


def _white_xy(settings):  # Looks up an illuminant's chromaticity for the selected standard observer.
    colour = load_colour_science()  # Loads the verified CIE reference-white dataset.

    return np.asarray(colour.CCS_ILLUMINANTS[OBSERVERS[settings.observer]][settings.illuminant])  # Retrieves the tabulated reference white.


def spectrum_xyz(spectrum, settings):  # Integrates a measured spectrum into relative XYZ with white Y=1.
    colour = load_colour_science()  # Loads standard illuminants and color-matching function data.

    if settings.spectral_units == SPECTRAL_UNITS[0]:  # Arbitrary spectral values cannot be interpreted as reflectance or transmittance.
        raise ValueError("Choose percent or 0–1 reflectance/transmittance units to calculate XYZ from a spectrum.")  # Explains the required input.
    pairs = np.asarray(spectrum, dtype=float).reshape(-1, 2)  # Collects wavelengths and measured values in two columns.
    if len(pairs) < 2 or not np.isfinite(pairs).all():  # Rejects incomplete or invalid spectra.
        raise ValueError("A finite wavelength series is required to calculate XYZ.")  # Prevents an undefined integration.
    cmfs = colour.MSDS_CMFS[OBSERVERS[settings.observer]]  # Selects the CIE color-matching functions.
    illuminant = colour.SDS_ILLUMINANTS[settings.illuminant]  # Selects the spectral power distribution of the reference illuminant.
    reference_waves = np.arange(360.0, 781.0)  # Defines the available observer integration grid in nanometers.
    measured_waves, values = pairs.T  # Separates the wavelength axis and instrument values.
    if (np.diff(measured_waves) <= 0).any():  # Requires sorted, unique wavelengths before interpolation.
        raise ValueError("Spectral wavelengths must be unique and in increasing order.")  # Avoids ambiguous values at the same wavelength.
    if measured_waves[0] > 400 or measured_waves[-1] < 700:  # Checks coverage of the central visible range.
        raise ValueError("Spectral conversion needs measurements covering at least 400–700 nm.")  # Identifies why XYZ cannot be calculated.
    overlap = (measured_waves[:-1] < 700) & (measured_waves[1:] > 400)  # Identifies intervals in the central visible range.
    if (np.diff(measured_waves)[overlap] > 20).any():  # Rejects large missing sections in the middle of the spectrum.
        raise ValueError("Spectral conversion requires gaps of 20 nm or less within 400–700 nm.")  # Asks for better spectral sampling.
    if (values < 0).any():  # Negative factors are not usable as physical reflectance or transmittance.
        raise ValueError("Reflectance or transmittance cannot be negative for spectral conversion.")  # Lets the user correct the recorded readings.
    if settings.spectral_units.endswith("(%)"):  # Identifies a table recorded on a percentage scale.
        values = values / 100.0  # Converts percent readings to factors for the calculation.
    wavelengths = reference_waves[(reference_waves >= measured_waves[0]) & (reference_waves <= measured_waves[-1])]  # Uses only the measured part of the CIE grid.
    weights = illuminant[wavelengths][:, None]  # Supplies one illuminant power per wavelength.
    matching = cmfs[wavelengths] * weights  # Weighs the three color-matching functions by the illuminant.
    factors = np.interp(wavelengths, measured_waves, values)  # Interpolates readings at 1 nm without extrapolation.
    normalization = np.sum(matching[:, 1])  # Sets a perfect diffuser on this wavelength interval to Y=1.
    return np.sum(matching * factors[:, None], axis=0) / normalization  # Returns the weighted X, Y, and Z coordinates.


def measurement_xyz(measurement, settings):  # Returns unit-scale XYZ and a readable description of its source.
    if measurement.xyz is not None and settings.xyz_source != XYZ_SOURCES[2]:  # Uses the instrument's XYZ when selected and present.
        values = np.asarray(measurement.xyz, dtype=float) / settings.xyz_scale  # Normalizes the readings to a Y=1 reference scale.
        if not np.isfinite(values).all() or (values < 0).any():  # Checks that measured XYZ can represent a physical color.
            raise ValueError("XYZ needs three finite, nonnegative values.")  # Explains how to correct the selected row.
        return values, "file XYZ"  # Records that the calculation uses the file coordinates.
    if settings.xyz_source != XYZ_SOURCES[1] and measurement.spectrum:  # Calculates from spectral values only when the selected method allows it.
        values = spectrum_xyz(measurement.spectrum, settings)  # Integrates the chosen wavelength series.
        start = max(360, measurement.spectrum[0][0])  # Reports the start of the measured CIE integration range.
        end = min(780, measurement.spectrum[-1][0])  # Reports the end of the measured CIE integration range.
        return values, f"spectrum {start:g}–{end:g} nm"  # Identifies the data and coverage used.
    raise ValueError("Select complete X, Y and Z columns or a usable measurement spectrum.")  # Explains why the selected row cannot be converted.


def to_srgb(xyz, settings):  # Adapts XYZ to D65 and creates a display color with a gamut flag.
    colour = load_colour_science()  # Loads the verified sRGB color space, transfer function, and Bradford adaptation.

    if settings.observer != "2°":  # Standard sRGB is based on the CIE 1931 2° observer.
        raise ValueError("sRGB rendering needs XYZ for the 2° observer. Select 2° and use compatible XYZ or recalculate from the spectrum.")  # Avoids treating 10° XYZ as 2° data.
    rgb_space = colour.RGB_COLOURSPACES["sRGB"]  # Retrieves the standard sRGB primaries and white point.
    source_white = _white_xy(settings)  # Looks up the color's current white point.
    adapted = colour.adaptation.chromatic_adaptation_VonKries(  # Adjusts appearance from the source illuminant to sRGB white.
        xyz, colour.xy_to_XYZ(source_white), colour.xy_to_XYZ(rgb_space.whitepoint), transform="Bradford",  # Uses a Y=1 white at both ends.
    )  # Completes the chromatic adaptation.
    linear = rgb_space.matrix_XYZ_to_RGB @ adapted  # Converts adapted XYZ to linear RGB channels.
    clipped = bool(np.any((linear < -0.0002) | (linear > 1.0002)))  # Flags out-of-gamut values while allowing matrix rounding error.
    encoded = colour.models.eotf_inverse_sRGB(np.clip(linear, 0, 1))  # Maps to displayable channels and applies the sRGB transfer function.
    rgb = tuple(int(value) for value in np.rint(255 * encoded))  # Rounds the encoded channels to 8-bit integers.
    return DisplayColor(rgb, clipped)  # Returns both the swatch color and the clipping flag.


def xyz_to_lab(xyz, settings):  # Calculates CIELAB under the reading's configured white point.
    colour = load_colour_science()  # Loads the validated implementation of the CIE Lab transform.

    return colour.XYZ_to_Lab(xyz, illuminant=_white_xy(settings))  # Converts coordinates normalized to a Y=1 white.


def convert_xyz(xyz, space, settings):  # Converts XYZ to the requested output and formats its components for chat.
    if space == "sRGB":  # Uses the display conversion when an RGB color was requested.
        swatch = to_srgb(xyz, settings)  # Converts and records whether RGB clipping was required.
        flag = " · clipped to sRGB gamut" if swatch.clipped else ""  # Discloses approximation outside the display gamut.
        return f"RGB {swatch.rgb} · {swatch.hex}{flag}"  # Prints the channels and their HEX equivalent.
    if space == "CIE xyY":  # Computes chromaticity and keeps relative luminance.
        if np.sum(xyz) == 0:  # Black lies at the origin and has undefined xy chromaticity.
            return "x undefined · y undefined · Y 0"  # Reports the valid luminance without inventing a chromaticity.
        x, y = np.asarray(xyz)[:2] / np.sum(xyz)  # Computes x and y from XYZ independently of the color library.
        luminance = xyz[1]  # Preserves the recorded relative Y in the xyY result.
        return f"x {x:.5f} · y {y:.5f} · Y {luminance * settings.xyz_scale:.5g}"  # Prints chromaticity and luminance on the selected XYZ scale.
    lab = xyz_to_lab(xyz, settings)  # Uses the same reference-white conversion as the comparison workspace.
    if space == "CIELCh (ab)":  # Converts the a*–b* plane to polar coordinates.
        lightness, chroma, hue = load_colour_science().Lab_to_LCHab(lab)  # Computes lightness, chroma, and hue angle using the verified module.
        hue_text = f"{hue:.2f}°" if chroma > 1e-8 else "undefined"  # Neutral grays have no meaningful hue.
        return f"L* {lightness:.3f} · C* {chroma:.3f} · h° {hue_text}"  # Prints the cylindrical CIELAB coordinates.
    lightness, a, b = lab  # Reads the three Cartesian CIELAB coordinates.
    return f"L* {lightness:.3f} · a* {a:.3f} · b* {b:.3f}"  # Prints CIELAB with precision suitable for comparing samples.
