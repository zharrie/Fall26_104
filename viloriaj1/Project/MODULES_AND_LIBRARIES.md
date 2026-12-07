# Color Science Agent modules and libraries

## Project modules

|Module|Purpose|
|-|-|
|`color\_agent\_main.py`|Starts the app and connects the main window, chat, measurements, import dialog, and background tasks.|
|`ai\_agent\_module.py`|Builds prompts, sends questions to Ollama, streams replies, and retains recent conversation turns.|
|`chat\_view.py`|Displays chat bubbles, scrollable text, and previews of charts, swatches, and PDF figures.|
|`local\_references.py`|Searches local documents and CSV excerpts for chat context. Finds, renders, and cites PDF figures such as the CIELAB poster.|
|`measurement\_workspace.py`|Lets the user import readings, choose samples and a target, pick a graph, and send the results to chat.|
|`measurement\_charts.py`|Reads measurement tables, identifies columns and wavelengths, and renders Matplotlib figures as images.|
|`measurement\_comparison.py`|Prepares readings, checks measurement conditions, calculates CIEDE2000 color differences, and builds the Spectrum, Color Space, and Target Match plots.|
|`color\_spaces.py`|Handles CIE XYZ and color-space conversions, spectral integration, and the conversion to display sRGB.|
|`color\_rendering.py`|Draws sRGB swatches with sample names and hexadecimal color values.|

## Third-party libraries

|Library|Why the project uses it|
|-|-|
|**NumPy** (`numpy`)|Works with numerical arrays for spectra, tristimulus coordinates, color conversion, and plotting.|
|**pandas** (`pandas`)|Reads instrument exports into tables for column mapping and sample selection.|
|**openpyxl** (`openpyxl`)|Gives pandas an engine for reading Excel worksheets and `.xlsx` cells.|
|**Matplotlib** (`matplotlib`)|Draws measurement charts and color swatches. Its Agg renderer produces images for the workspace and chat.|
|**Colour Science** (`colour-science`, imported as `colour`)|Supplies CIE illuminants and observer data, converts XYZ to Lab, supports sRGB rendering, and calculates CIEDE2000.|
|**Pillow** (`pillow`, imported as `PIL`)|Loads and resizes artwork, charts, swatches, and PDF images for display in Tkinter.|
|**PyMuPDF** (`pymupdf`, also available as `fitz`)|Extracts text from PDFs and renders the requested page or figure as an image.|
|**python-docx** (`python-docx`, imported as `docx`)|Reads paragraphs from Word reference documents for local search.|
|**Ollama Python client** (`ollama`)|Streams text replies from the Ollama service and sends chart images with measurement follow-up questions.|
|**HTTPX** (`httpx`)|Provides the connection error type used to explain failures to reach Ollama.|

## Python standard library modules

|Module|Why the project uses it|
|-|-|
|`tkinter`|Builds windows, canvases, dialogs, and themed controls through `ttk`.|
|`threading`|Runs file operations and model requests without blocking the interface.|
|`queue`|Passes background results to the main Tkinter thread.|
|`pathlib`|Locates reference documents, measurements, images, and temporary files.|
|`tempfile`|Creates a temporary folder for chart images used in Ollama follow-ups.|
|`csv`|Parses CSV rows and checks delimiters used in measurement files.|
|`io`|Passes decoded table text to pandas through an in-memory stream.|
|`re`|Matches question terms, filenames, measurement headers, and instrument models.|
|`unicodedata`|Normalizes accents and other characters for search and column matching.|
|`collections`|Uses `Counter` to count search terms and compare candidate CSV delimiters.|
|`itertools`|Limits how many CSV rows are included in a chat excerpt.|
|`math`|Validates numeric tolerances and helps score reference matches.|
|`dataclasses`|Groups structured data such as readings, settings, and color differences.|
|`functools`|Caches the successful Colour Science dependency check.|
|`importlib`|Loads Colour Science when a conversion or comparison needs it.|
|`hashlib`|Creates stable filenames for rendered PDF figures.|
|`os`|Reads the optional `OLLAMA\_HOST` setting.|
|`errno`|Recognizes connection-refused error codes.|
|`sys`|Detects the platform for display scaling and keyboard shortcuts.|
|`ctypes`|Calls the Windows display-scaling APIs before Tkinter opens.|



