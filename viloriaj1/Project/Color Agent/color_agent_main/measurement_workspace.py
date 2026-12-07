"""Provide a measurement workspace with a user-selected target, samples, and color analysis."""

import math  # Checks the user-entered tolerance before classifying a color difference.
from pathlib import Path  # Normalizes the filenames returned by the file picker.
import threading  # Loads measurement files without blocking the window.
import tkinter as tk  # Provides the desktop layout, scroll area, and color patches.
from tkinter import filedialog, ttk  # Uses native file dialogs and a selectable table.

from PIL import Image, ImageDraw, ImageTk  # Draws checkbox indicators and sizes plotted images.

from color_rendering import render_swatch_pages  # Sends the exact rendered sample colors to the chat.
from color_spaces import SPACES  # Shares the color spaces offered by the existing measurement tools.
from measurement_charts import figure_image  # Renders the chart at its actual display or export size.
from measurement_comparison import color_space_comparison, compare_readings, delta_e_comparison, format_value, load_file_readings, plot_space_title, prepare_reading, spectral_comparison  # Uses the existing import, conversion, and comparison calculations.


BG = "#F4F0FF"  # Matches the lavender application window.
WHITE = "#FFFFFF"  # Gives plots and measured colors a neutral surround.
INK = "#21194F"  # Uses the same dark legible text as the chat.
MUTED = "#5F5578"  # Separates descriptions from measured values.
PURPLE = "#6F35D3"  # Connects primary actions to the navigation color.
BORDER = "#DFD5F3"  # Separates the white analysis cards from the page.
PASS = "#176447"  # Identifies a difference within the user-entered tolerance.
FAIL = "#A53D43"  # Identifies a difference above the user-entered tolerance.
FILE_TYPES = [("Measurement tables", ("*.csv", "*.tsv", "*.txt", "*.xlsx")), ("All files", "*.*")]  # Uses native filters for CSV, text, and Excel exports.
CHART_VIEWS = ("Spectrum", "Color Space", "Target Match")  # Gives each common chart a dedicated button.
COMPACT_ROWS = 6  # Keeps the library short until the user expands it.


class MeasurementWorkspace(tk.Frame):  # Displays selected measurements without sending them to Ollama.

    def __init__(self, app):  # Builds the workspace without preselecting a file, target, or sample.
        super().__init__(app.root, bg=BG)  # Places the analysis screen inside the main application.
        self.app = app  # Provides chat, advanced import, and window ownership.
        self.library = {}  # Stores imported readings in file order by their table row IDs.
        self.checked = set()  # Tracks exactly the rows selected by the user.
        self.target = None  # Leaves the target unset until the user explicitly chooses one.
        self.next_id = 0  # Assigns a unique row ID even when filenames or sample names repeat.
        self.checked_art = self._checkbox(True)  # Keeps the checked table indicator available.
        self.unchecked_art = self._checkbox(False)  # Keeps the unchecked indicator visible beside each sample.
        self.refresh_job = None  # Groups rapid selection changes before rerendering the analysis.
        self.chart_figure = None  # Keeps the Matplotlib chart available for responsive drawing and export.
        self.chart_draw_job = None  # Groups resize events into a single render.
        self.importing = False  # Keeps a second file request from interrupting the current import.
        self.expanded_library = False  # Lets the user reveal more rows when the library is large.
        self.title_font = app.font.copy()  # Gives Measurements a clear hierarchy inside the application.
        self.title_font.configure(size=21, weight="bold")  # Distinguishes the screen title from the sample table.
        self.heading_font = app.font.copy()  # Uses the same font family as the chat.
        self.heading_font.configure(size=12, weight="bold")  # Emphasizes the sections of the analysis.
        self.small_font = app.font.copy()  # Uses compact labels for settings and calculated values.
        self.small_font.configure(size=10)  # Keeps units, conditions, and hexadecimal codes legible.
        style = ttk.Style(self)  # Defines a table style without changing the chat's controls.
        style.configure("Workspace.Treeview", rowheight=max(24, self.small_font.metrics("linespace") + 9), background=WHITE, fieldbackground=WHITE, foreground=INK)  # Fits the row height to the actual desktop font.
        style.configure("Workspace.Treeview.Heading", font=self.small_font, padding=(4, 4))  # Keeps column names compact.
        style.configure("Workspace.TButton", font=self.small_font, padding=(9, 5), background=WHITE, foreground=INK, bordercolor=BORDER)  # Styles secondary actions to match the comparison cards.
        style.map("Workspace.TButton", background=[("active", "#EDE3FF")], foreground=[("disabled", MUTED)])  # Identifies hover and disabled states beside the main import action.
        style.map("Workspace.Treeview", background=[("selected", "#E8DBFF")], foreground=[("selected", INK)])  # Highlights the focused row separately from its checkbox.
        self._build_scroll_area()  # Makes the complete panel usable on small windows.
        self._build_controls()  # Adds import, selection, analysis, and output actions.
        self._build_library()  # Shows every imported reading with a real toggle.
        self._build_analysis()  # Builds the chart, swatches, and difference table.
        self._refresh_analysis()  # Shows explicit empty states until the user picks data.

    def _checkbox(self, checked):  # Draws a checkbox indicator that works with or without special font glyphs.
        size = max(16, self.app.font.metrics("linespace") - 2)  # Scales the checkbox with the desktop font.
        art = Image.new("RGBA", (size, size))  # Keeps the area outside the box transparent.
        draw = ImageDraw.Draw(art)  # Uses simple pixel drawing for the small native table indicator.
        draw.rounded_rectangle((1, 1, size - 2, size - 2), radius=3, fill=PURPLE if checked else WHITE, outline=PURPLE, width=1)  # Shows a clear checked or unchecked state.
        if checked:  # Draws the tick only in a selected row.
            draw.line((size * .23, size * .50, size * .43, size * .70, size * .77, size * .30), fill=WHITE, width=max(2, size // 8), joint="curve")  # Makes the state readable without color.
        return ImageTk.PhotoImage(art, master=self)  # Keeps the reusable indicator in Tk image format.

    def _build_scroll_area(self):  # Builds a fixed-width viewport for the workspace's responsive content.
        self.viewport = tk.Canvas(self, width=1, height=1, bg=BG, bd=0, highlightthickness=0)  # Uses only the space allocated by the application.
        bar = ttk.Scrollbar(self, orient="vertical", command=self.viewport.yview, style="ColorAgent.Vertical.TScrollbar")  # Provides access to every panel in compact windows.
        self.viewport.configure(yscrollcommand=bar.set)  # Reports the visible part of the panel to the scrollbar.
        bar.pack(side="right", fill="y")  # Keeps the scrollbar next to the analysis.
        self.viewport.pack(side="left", fill="both", expand=True)  # Expands the workspace inside the existing application grid.
        self.page = tk.Frame(self.viewport, bg=BG, padx=12, pady=8)  # Gives content breathing room around the panel edges.
        self.page_window = self.viewport.create_window(0, 0, window=self.page, anchor="nw")  # Anchors the content in the scrolling view.
        self.viewport.bind("<Configure>", self._fit_layout)  # Stacks chart panels when the available width is small.
        self.page.bind("<Configure>", lambda event: self.viewport.configure(scrollregion=self.viewport.bbox("all")))  # Updates scrolling as measured data expands the view.
        self.app.root.bind("<MouseWheel>", self._wheel, add="+")  # Enables scrolling over cards in the currently visible workspace.
        self.app.root.bind("<Button-4>", self._wheel, add="+")  # Handles wheel up on Linux.
        self.app.root.bind("<Button-5>", self._wheel, add="+")  # Handles wheel down on Linux.

    def _wheel(self, event):  # Scrolls the workspace while leaving the chat and table with their native behavior.
        widget = event.widget  # Finds the control underneath the pointer.
        if isinstance(widget, ttk.Treeview):  # The table already scrolls through its rows.
            return None  # Preserves native table scrolling.
        while widget is not self and widget is not None:  # Checks whether the event came from a workspace control.
            widget = widget.master  # Walks toward the main window.
        if widget is self:  # Scrolls the dashboard only when the pointer is inside it.
            up = event.num == 4 or (event.num != 5 and event.delta > 0)  # Interprets both platform wheel event types.
            self.viewport.yview_scroll(-1 if up else 1, "units")  # Keeps long analysis pages easy to navigate.
            return "break"  # Stops other handlers from scrolling twice.
        return None  # Leaves chat or other window scrolling untouched.

    def _card(self, parent, title, variable=None):  # Creates a bordered analysis panel with a fixed or dynamic title.
        frame = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1, bd=0)  # Gives the analysis area a neutral background.
        tk.Label(frame, text=title, textvariable=variable, font=self.heading_font, bg=WHITE, fg=INK, anchor="w").pack(fill="x", padx=12, pady=(8, 3))  # Labels the information inside the card.
        body = tk.Frame(frame, bg=WHITE, padx=10, pady=5)  # Keeps chart and data dimensions within the card.
        body.pack(fill="both", expand=True)  # Allows the analysis body to use its assigned grid space.
        return frame, body  # Lets callers add their own content and position the card.

    def _build_controls(self):  # Groups import and comparison settings above the list of measurements.
        tk.Label(self.page, text="Measurements", font=self.title_font, bg=BG, fg=INK).pack(anchor="w")  # Names the workspace.
        tk.Label(self.page, text="Select your readings, set a target, and compare measured colors.", font=self.small_font, bg=BG, fg=MUTED, anchor="w", justify="left", wraplength=460).pack(fill="x", pady=(1, 8))  # Describes the order of the main actions.
        self.toolbar = tk.Frame(self.page, bg=BG)  # Keeps action buttons aligned without overlapping at narrow widths.
        self.toolbar.pack(fill="x", pady=(0, 8))  # Places actions above the measurement library.
        self.actions = [  # Keeps controls in the same order when they wrap.
            self.app._button(self.toolbar, "Import files", self.open_files),  # Opens several selected CSV or Excel files in one action.
            ttk.Button(self.toolbar, text="Advanced import", command=self.app.open_measurement_mapping, style="Workspace.TButton"),  # Lets users choose columns, worksheets, and conditions explicitly.
            ttk.Button(self.toolbar, text="Set Target", command=self.set_target, style="Workspace.TButton"),  # Assigns the focused row as the comparison reference.
            ttk.Button(self.toolbar, text="Show in chat", command=self.send_to_chat, style="Workspace.TButton"),  # Publishes the selected analyses inside the chat.
            ttk.Button(self.toolbar, text="Clear library", command=self.clear, style="Workspace.TButton"),  # Removes in-memory readings when the user wants a new comparison.
        ]  # Ends the action definitions.
        self.target_button, self.chat_button, self.clear_button = self.actions[2:]  # Keeps action states in sync with the user's selection.
        self.import_message = tk.Label(self.page, text="Choose CSV or Excel files to load readings.", font=self.small_font, bg=BG, fg=MUTED, anchor="w", justify="left", wraplength=505)  # Shows import feedback next to the import buttons.
        self.import_message.pack(fill="x", pady=(0, 7))  # Keeps completion and errors visible without opening the sample list.

    def _build_library(self):  # Creates the checkable list where the user chooses readings and the target.
        panel, body = self._card(self.page, "Sample Library")  # Groups imported rows in a single compact panel.
        panel.pack(fill="x", pady=(0, 9))  # Keeps the library near the import and Target controls.
        tools = tk.Frame(body, bg=WHITE)  # Separates selection controls from the table itself.
        tools.pack(fill="x")  # Aligns selection state and actions across the card.
        self.library_message = tk.Label(tools, text="", bg=WHITE, fg=MUTED, font=self.small_font, justify="left")  # Shows how many readings are imported and checked.
        self.library_message.pack(side="left", padx=(0, 5))  # Gives the library status a stable location.
        self.all_button = ttk.Button(tools, text="Select all", command=self.toggle_all, style="Workspace.TButton")  # Gives the user a deliberate way to compare the whole file.
        self.all_button.pack(side="right")  # Keeps the action available next to the checkboxes.
        self.expand_button = ttk.Button(tools, text="Expand list", command=self.toggle_library_height, style="Workspace.TButton")  # Gives the user a larger viewport for long files.
        self.expand_button.pack(side="right", padx=(0, 6))  # Leaves Select all available as an independent selection action.
        holder = tk.Frame(body, bg=WHITE)  # Gives scrollbars their own space.
        holder.pack(fill="x", pady=(5, 2))  # Keeps the table within the available card width.
        columns = {"Sample": 172, "Mode": 55, "XYZ setup": 118, "Bands": 48, "Source": 182}  # Shows identity and conditions before the user compares samples.
        self.table = ttk.Treeview(holder, columns=tuple(columns), show="tree headings", height=2, selectmode="browse", style="Workspace.Treeview")  # Uses row focus for Target and the checkbox for sample selection.
        self.table.heading("#0", text="Use")  # Identifies the checkbox column.
        self.table.column("#0", width=52, minwidth=40, stretch=False)  # Aligns every checkbox without expanding the data table.
        for name, width in columns.items():  # Defines the remaining measurable fields.
            self.table.heading(name, text=name)  # Gives each field a readable label.
            self.table.column(name, width=width, minwidth=38, stretch=name in {"Sample", "Source"}, anchor="w")  # Leaves longer names and sources room to expand.
        ybar = ttk.Scrollbar(holder, orient="vertical", command=self.table.yview)  # Allows a long import to stay in a compact table.
        xbar = ttk.Scrollbar(holder, orient="horizontal", command=self.table.xview)  # Retains every column on small displays.
        self.table.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)  # Keeps scrollbar positions synchronized.
        self.table.grid(row=0, column=0, sticky="nsew")  # Fills the table's assigned area.
        ybar.grid(row=0, column=1, sticky="ns")  # Reserves a column for the vertical scrollbar.
        xbar.grid(row=1, column=0, sticky="ew")  # Shows the horizontal range on narrow layouts.
        holder.grid_columnconfigure(0, weight=1)  # Allows the table to grow without widening the workspace.
        self.table.bind("<Button-1>", self._table_click)  # Toggles only a directly clicked checkbox.
        self.table.bind("<space>", self._table_space)  # Lets the user mark a focused row with the keyboard.
        self.table.bind("<<TreeviewSelect>>", lambda event: self._refresh_controls())  # Enables Set Target after the user focuses a row.
        self.status = tk.Label(body, bg=WHITE, fg=MUTED, anchor="w", justify="left", font=self.small_font, wraplength=535)  # Displays import and comparison feedback without a blocking popup.
        self.status.pack(fill="x", pady=(3, 0))  # Keeps recovery instructions next to the measurement data.

    def _build_analysis(self):  # Places the chart above the detailed color comparison cards.
        self.analysis = tk.Frame(self.page, bg=BG)  # Separates analysis surfaces from the sample library.
        self.analysis.pack(fill="x")  # Gives each analysis card the available width.
        chart_card = self._build_chart()  # Builds one full-width chart and its view buttons.
        color_card, self.colors = self._card(self.analysis, "Color Comparison")  # Keeps the measured color patches.
        delta_card, delta_body = self._card(self.analysis, "Color Values & Difference")  # Keeps the numerical comparison table.
        self.cards = (chart_card, color_card, delta_card)  # Retains the cards for responsive positioning.
        self.differences = ttk.Treeview(delta_body, columns=("Sample", "ΔL*", "Δa*", "Δb*", "ΔE00", "Result"), show="headings", height=4, style="Workspace.Treeview")  # Holds one row per selected sample.
        for name, size in zip(("Sample", "ΔL*", "Δa*", "Δb*", "ΔE00", "Result"), (105, 42, 42, 42, 52, 100)):  # Reserves room for signed numerical values and their result.
            self.differences.heading(name, text=name)  # Identifies component differences and the CIEDE2000 result.
            self.differences.column(name, width=size, minwidth=33, stretch=name in {"Sample", "Result"}, anchor="w" if name in {"Sample", "Result"} else "e")  # Aligns decimal values for scanning.
        self.differences.tag_configure("inside", foreground=PASS)  # Identifies samples within the chosen tolerance.
        self.differences.tag_configure("outside", foreground=FAIL)  # Highlights samples exceeding the tolerance.
        self.differences.pack(side="left", fill="both", expand=True)  # Lets the difference table use the rest of its card.
        delta_bar = ttk.Scrollbar(delta_body, orient="vertical", command=self.differences.yview)  # Supports more selected samples than fit on screen.
        delta_bar.pack(side="right", fill="y")  # Places the scrollbar outside the result cells.
        self.differences.configure(yscrollcommand=delta_bar.set)  # Synchronizes the scrollbar with the result table.
        self._arrange(920)  # Places controls immediately before the first window-size event.

    def _build_chart(self):  # Creates the chart selector, settings, and expandable drawing area.
        self.chart_view = tk.StringVar(self, value=CHART_VIEWS[0])  # Starts with a spectrum of the selected readings.
        self.chart_title = tk.StringVar(self, value="Spectral Curves")  # Names the chart that is currently displayed.
        card, body = self._card(self.analysis, "", self.chart_title)  # Uses the active chart title as the card heading.
        tools = tk.Frame(body, bg=WHITE)  # Groups the three view buttons and the expand action.
        tools.pack(fill="x", pady=(0, 5))  # Keeps actions above the chart even in a short window.
        for view in CHART_VIEWS:  # Gives each supported chart a one-click selection.
            button = tk.Radiobutton(
                tools, text=view, variable=self.chart_view, value=view, command=self._choose_chart,  # Keeps the choice exclusive.
                indicatoron=False, font=self.small_font, bg=WHITE, fg=INK, selectcolor="#E8DBFF",  # Highlights the active choice.
                activebackground="#EDE3FF", relief="flat", highlightbackground=BORDER, highlightthickness=1, padx=7, pady=4,  # Keeps the controls compact and keyboard focus visible.
            )  # Ends the view-button options.
            button.pack(side="left", padx=(0, 4))  # Places the tab beside the other views.
        self.expand_chart = ttk.Button(tools, text="View larger", command=self._open_chart, style="Workspace.TButton")  # Opens the same chart in a resizable window.
        self.expand_chart.pack(side="right")  # Places the expand action where it stays visible above the chart.
        settings = tk.Frame(body, bg=WHITE)  # Holds the settings for the active chart.
        settings.pack(fill="x")  # Keeps the relevant settings above the graph.
        self.space_controls = tk.Frame(settings, bg=WHITE)  # Shows coordinate settings with the Color Space view.
        self.tolerance_controls = tk.Frame(settings, bg=WHITE)  # Shows tolerance settings with the Target Match view.
        tk.Label(self.space_controls, text="Color space", font=self.small_font, fg=INK, bg=WHITE).pack(side="left", padx=(0, 5))  # Labels the displayed component values.
        self.space = ttk.Combobox(self.space_controls, state="readonly", width=13, values=("CIE XYZ", *SPACES))  # Offers the existing conversion formats.
        self.space.set("CIELAB")  # Uses Lab initially because ΔE00 is calculated from Lab coordinates.
        self.space.pack(side="left", padx=(0, 9))  # Keeps the field with its label.
        self.space.bind("<<ComboboxSelected>>", self._schedule_analysis)  # Refreshes the displayed numeric format.
        tk.Label(self.tolerance_controls, text="ΔE00 tolerance", font=self.small_font, fg=INK, bg=WHITE).pack(side="left", padx=(0, 4))  # Labels the user-editable threshold.
        self.tolerance = ttk.Spinbox(self.tolerance_controls, from_=0, to=100, increment=.1, width=6, command=self._schedule_analysis)  # Gives a direct way to enter a numeric threshold.
        self.tolerance.set("1.00")  # Supplies an editable starting point for the tolerance.
        self.tolerance.pack(side="left")  # Places the tolerance next to its units.
        self.tolerance.bind("<Return>", self._schedule_analysis)  # Applies a typed value when Enter is pressed.
        self.tolerance.bind("<FocusOut>", self._schedule_analysis)  # Applies changes when the user leaves the field.
        self.chart = tk.Canvas(body, width=1, height=380, bg=WHITE, bd=0, highlightthickness=0, cursor="hand2")  # Reserves a large drawing surface.
        self.chart_item = self.chart.create_image(0, 0, anchor="nw")  # Lets each rendered chart fill the canvas from its top-left corner.
        self.chart.bind("<Configure>", self._schedule_chart_draw)  # Redraws the figure when the window changes size.
        self.chart.bind("<Button-1>", lambda event: self._open_chart())  # Also opens the chart when its drawing is clicked.
        self.chart_note = tk.Label(body, font=self.small_font, fg=MUTED, bg=WHITE, anchor="w", justify="left", wraplength=480)  # Explains data coverage or the next step.
        self.chart_note.pack(fill="x", pady=(3, 1))  # Keeps the explanation beside its chart.
        return card  # Lets the analysis layout place the chart above the detailed results.

    def _choose_chart(self):  # Switches graphs and brings the selected plot into view.
        self._refresh_analysis()  # Builds the chart using the current sample selection.
        if self.chart_figure is None:  # Keeps the library in view when the user still needs to select data.
            return
        self.update_idletasks()  # Lets the chart and its settings settle before measuring their positions.
        chart_card = self.cards[0]  # Locates the active chart section within the scrollable page.
        top = self.analysis.winfo_y() + chart_card.winfo_y()  # Measures where the chart starts on the page.
        visible_top = self.viewport.canvasy(0)  # Reads the current scroll position in the same coordinates.
        if top < visible_top or top + chart_card.winfo_height() > visible_top + self.viewport.winfo_height():  # Checks whether the selected graph needs scrolling.
            self.viewport.yview_moveto(top / max(1, self.page.winfo_height()))  # Shows the chart heading, controls, and as much of the plot as fits.

    def _fit_layout(self, event):  # Fits the workspace and chart to the available viewport.
        self.viewport.itemconfigure(self.page_window, width=event.width)  # Prevents horizontal scrolling.
        self.import_message.configure(wraplength=max(180, event.width - 28))  # Wraps import feedback within the view.
        self.status.configure(wraplength=max(160, event.width - 49))  # Wraps file and worksheet errors within the library card.
        self.chart_note.configure(wraplength=max(160, event.width - 49))  # Keeps chart guidance within its card.
        self.chart.configure(height=min(460, max(320, round((event.width - 46) * .48))))  # Gives wide charts more vertical room.
        self._arrange(event.width)  # Reflows the toolbar and comparison cards.

    def _arrange(self, width):  # Arranges the toolbar and comparison cards for the current width.
        wide = width >= 840  # Uses two columns only for the detail cards when there is room.
        largest = max(118, *(button.winfo_reqwidth() + 5 for button in self.actions))  # Accounts for desktop fonts when wrapping actions.
        count = min(5, max(1, (width - 24) // largest))  # Keeps each action within the viewport.
        if (wide, count) == getattr(self, "layout", None):  # Avoids regridding on ordinary height changes.
            return
        self.layout = (wide, count)  # Retains the current toolbar and detail arrangement.
        for index, button in enumerate(self.actions):  # Places each action in its original order.
            row, column = divmod(index, count)  # Assigns the next grid position.
            button.grid(row=row, column=column, padx=(0, 5), pady=(0, 3), sticky="w")  # Keeps actions inside the window.
        chart_card, color_card, delta_card = self.cards  # Identifies the chart and the two detail cards.
        chart_card.grid(row=0, column=0, columnspan=2 if wide else 1, sticky="ew", pady=(0, 8))  # Gives the chart all columns.
        color_card.grid(row=1, column=0, sticky="nsew", padx=(0, 8 if wide else 0), pady=(0, 8))  # Places the measured colors under the chart.
        delta_card.grid(row=1 if wide else 2, column=int(wide), sticky="nsew", pady=(0, 8))  # Shows differences beside the colors or below them.
        self.analysis.grid_columnconfigure(0, weight=1, uniform="workspace" if wide else "")  # Gives the first column the available width.
        self.analysis.grid_columnconfigure(1, weight=int(wide), uniform="workspace" if wide else "")  # Balances the detail cards on wider screens.

    def open_files(self):  # Imports selected files while showing progress and all detected rows.
        if self.importing:  # Prevents parallel file pickers from racing to update the same library.
            return  # Lets the active import finish first.
        selected = filedialog.askopenfilenames(parent=self.app.root, title="Choose measurement files", filetypes=FILE_TYPES)  # Opens the native multi-file picker.
        if not selected:  # Returns when the user cancels the file picker.
            return  # Keeps the existing library and selection intact.
        if isinstance(selected, str):  # Accepts a single Windows path or a Tcl-formatted list of paths.
            selected = (selected,) if Path(selected).is_file() else self.tk.splitlist(selected)  # Preserves spaces inside filenames.
        self.importing = True  # Prevents conflicting library actions before the results arrive.
        self._refresh_controls()  # Disables repeated imports and clearing while reading.
        self.import_message.configure(text=f"Reading {len(selected)} file(s)…", fg=INK)  # Immediately confirms that the chosen file reached the app.
        worker = threading.Thread(target=self._read_files, args=(tuple(selected),), daemon=True)  # Reads CSV and Excel outside the Tk event loop.
        worker.start()  # Keeps the application responsive during import.

    def _read_files(self, paths):  # Reads each chosen file and all of its eligible worksheets.
        imported, messages, errors = [], [], []  # Tracks parts that imported successfully and any skipped sources.
        for path in paths:  # Preserves the order in which files were chosen.
            try:  # Does not let one bad source suppress other files.
                readings, skipped = load_file_readings(path)  # Imports all valid rows across the workbook.
                imported.extend(readings)  # Adds the discovered measurements to the batch.
                messages.append(f"{Path(path).name}: {len(readings)}")  # Records the actual count for each selected file.
                errors.extend(skipped)  # Identifies individual worksheets that could not be read.
            except Exception as error:  # Handles invalid formats and file-level failures.
                errors.append(f"{Path(path).name}: {error}")  # Preserves a visible explanation instead of silently doing nothing.
        self.app.events.put(("workspace_import", (imported, messages, errors)))  # Returns all results through the Tk event queue.

    def finish_file_import(self, readings, messages, errors):  # Applies the completed import to the visible library.
        self.importing = False  # Re-enables import controls once the worker has finished.
        if readings:  # Loads all imported samples without prechecking them.
            self.add_readings(readings)  # Makes the new readings visible in the library.
            count = len(readings)  # Reports the number of samples rather than the number of bands or worksheets.
            detail = " · ".join(messages[:3])  # Keeps a short per-file count near the import action.
            self.import_message.configure(text=f"Imported {count} reading{'s' if count != 1 else ''}. {detail}", fg=INK)  # Confirms that the file imported successfully.
        else:  # Makes a completed but unsuccessful read clearly different from a canceled file picker.
            self.import_message.configure(text="No measurements were imported. See the details below.", fg=FAIL)  # Makes the failure visible above the table.
        setup_issue = next((reading.issue for reading in readings if reading.dependency_missing), "")  # Finds an environment issue without confusing it with a bad CSV.
        if setup_issue:  # Confirms raw import succeeded even if some color calculations are unavailable.
            self.import_message.configure(text=f"Imported {len(readings)} reading(s). Lab and sRGB require Colour Science setup below.", fg=FAIL)  # Gives the user a visible next step next to Import files.
        details = [*errors, setup_issue] if setup_issue else errors  # Keeps file diagnostics and environment diagnostics in one place.
        if details:  # Reports recoverable failures without discarding the imported data.
            self.status.configure(text="\n".join(details))  # Shows the specific module path and package command when applicable.
        self._refresh_controls()  # Restores valid library actions for the final state.

    def import_mapped(self, samples, settings, source):  # Adds only the rows manually chosen in the advanced importer.
        readings = [prepare_reading(sample, settings, source) for sample in samples]  # Honors the selected worksheet, XYZ source, and units.
        self.add_readings(readings)  # Adds the requested data before any comparison is selected.

    def add_readings(self, readings):  # Populates the table while leaving the new comparisons entirely up to the user.
        for reading in readings:  # Preserves source order across files and sheets.
            key = str(self.next_id)  # Allocates a never-reused row ID.
            self.next_id += 1  # Keeps IDs stable if several files have identical sample names.
            self.library[key] = reading  # Stores the prepared reading with its original source.
            sample, settings = reading.measurement, reading.settings  # Reads the metadata shown in the row.
            setup = f"{settings.illuminant} / {settings.observer} / {settings.xyz_scale}" if reading.xyz is not None else "Spectrum only"  # Displays the effective XYZ setup or an available spectrum.
            self.table.insert("", "end", iid=key, image=self.unchecked_art, values=(sample.name, sample.specular, setup, len(sample.spectrum), reading.source))  # Makes every newly imported row visibly unchecked.
        setup_issue = next((reading.issue for reading in readings if reading.dependency_missing), "")  # Provides the setup details after quick or advanced import.
        tip = "Check the samples to compare. To assign a Target, click its row and choose Set Target."  # Explains the two independent selection actions.
        self.status.configure(text=setup_issue or tip)  # Shows either the missing dependency or the normal selection guidance.
        if readings:  # Brings the start of a completed batch into view.
            self.table.see(str(self.next_id - len(readings)))  # Reveals the imported rows without checking one.
        self._fit_library_height()  # Shows several readings at once and keeps the full library scrollable.
        self._refresh_controls()  # Updates the count without marking rows automatically.
        self._schedule_analysis()  # Updates the empty or previous selection without resetting it.

    def toggle_library_height(self):  # Lets the user expand or collapse the visible reading list.
        self.expanded_library = not self.expanded_library  # Stores the choice without changing checked samples.
        self._fit_library_height()  # Updates the table viewport while preserving every imported row.

    def _fit_library_height(self):  # Gives the expanded list room for the full import while keeping a scrollbar for very long files.
        visible = min(len(self.library), 18) if self.expanded_library else min(len(self.library), COMPACT_ROWS)  # Increases the visible portion of a longer library.
        self.table.configure(height=max(2, visible))  # Keeps even the collapsed table useful for a small file.
        title = "Collapse list" if self.expanded_library else "Expand list"  # Describes the next action.
        self.expand_button.configure(text=title, state="normal" if len(self.library) > COMPACT_ROWS else "disabled")  # Enables expansion only when rows extend beyond the compact viewport.

    def _table_click(self, event):  # Toggles the clicked checkbox without treating every row click as consent to compare it.
        key = self.table.identify_row(event.y)  # Finds the reading at the click location.
        if key and self.table.identify_column(event.x) == "#0":  # Acts only on the Use field of a data row.
            self.table.focus(key)  # Keeps keyboard navigation aligned with the clicked row.
            self.table.selection_set(key)  # Identifies the row for the optional Target action.
            self.table.focus_set()  # Allows Space to toggle the same row next.
            self._toggle(key)  # Applies the user's explicit sample choice.
            return "break"  # Prevents the tree control from performing a separate click action.
        return None  # Leaves ordinary focus and row highlighting available.

    def _table_space(self, event):  # Provides a keyboard equivalent to clicking the Use checkbox.
        if self.table.focus():  # Requires a row to be focused before toggling it.
            self._toggle(self.table.focus())  # Changes just the focused sample.
        return "break"  # Stops the tree from altering row focus.

    def _toggle(self, key):  # Updates one checked sample while keeping the chosen target fixed.
        if key == self.target:  # The reference is included independently of sample checkboxes.
            self.status.configure(text="This row is the Target. Choose a different row to replace the reference.")  # Explains why the target cannot be toggled as a sample.
            return  # Keeps the target available in the comparison.
        if key in self.checked:  # Removes a sample when its active box is clicked.
            self.checked.remove(key)  # Lets the user narrow the comparison.
        else:  # Adds the chosen reading to the comparison.
            self.checked.add(key)  # Records the user's selection.
        self._after_selection()  # Updates the table and all analysis panels.

    def toggle_all(self):  # Selects or clears the user-imported samples as one explicit action.
        possible = set(self.library) - {self.target}  # Keeps the target separate from the other readings.
        self.checked = set() if self.checked == possible else possible  # Toggles between none and all eligible samples.
        self._after_selection()  # Reflects the new selection without moving the Target.

    def set_target(self):  # Marks the currently focused library row as the reference the user chose.
        selected = self.table.selection()  # Reads the visible focused row.
        if selected:  # Requires the user to pick a row first.
            if selected[0] == self.target:  # Lets the user remove the target without clearing the library.
                self.target = None  # Returns the selected samples to a comparison without a reference.
                self.status.configure(text="Target cleared. The selected samples remain checked.")  # Confirms the selected action.
            else:  # Assigns the newly selected row as the reference.
                self.target = selected[0]  # Changes the Target only on a direct command.
                self.checked.discard(self.target)  # Avoids comparing the target against itself.
                self.status.configure(text=f"Target: {self.library[self.target].label}")  # Confirms the new reference.
            self._after_selection()  # Recalculates differences against the specified target.

    def _after_selection(self):  # Updates checkbox and target indicators in place.
        for key in self.library:  # Reflects checked rows without rebuilding the table.
            chosen = key == self.target or key in self.checked  # Keeps the target visibly included.
            self.table.item(key, image=self.checked_art if chosen else self.unchecked_art, text="T" if key == self.target else "")  # Marks the reference separately from samples.
        self._refresh_controls()  # Updates available actions and the selection count.
        self._schedule_analysis()  # Coalesces related selection events before rebuilding the charts.

    def _refresh_controls(self):  # Makes available actions reflect what the user has imported and checked.
        selected = self.table.selection()  # Reads the row the user may assign or clear.
        title = "Clear Target" if selected and selected[0] == self.target else "Set Target"  # Identifies the next action for the focused row.
        self.target_button.configure(text=title, state="normal" if selected else "disabled")  # Requires an explicit row for either target action.
        self.chat_button.configure(state="normal" if self.checked or self.target else "disabled")  # Requires the user to choose readings before sending a result.
        self.actions[0].configure(state="disabled" if self.importing else "normal")  # Prevents another quick import while the current file loads.
        self.actions[1].configure(state="disabled" if self.importing else "normal")  # Avoids overlapping quick and manual file operations.
        self.clear_button.configure(state="normal" if self.library and not self.importing else "disabled")  # Keeps the active import from adding rows to a just-cleared library.
        all_checked = bool(self.checked) and len(self.checked) == len(self.library) - int(self.target is not None)  # Identifies an all-sample selection.
        self.all_button.configure(text="Clear selection" if all_checked else "Select all", state="normal" if len(self.library) > int(self.target is not None) else "disabled")  # Labels the batch toggle for the next click.
        self.library_message.configure(text=f"{len(self.library)} readings · {len(self.checked)} selected" + (" · Target set" if self.target else ""))  # Shows which readings will contribute to the comparison.

    def _selection(self):  # Returns the target and selected samples in a consistent display order.
        target = self.library.get(self.target)  # Locates the user's reference, if one is set.
        samples = [reading for key, reading in self.library.items() if key in self.checked]  # Keeps only the rows checked by the user.
        return target, samples  # Passes both roles explicitly to calculation and rendering.

    def _get_tolerance(self):  # Parses the editable numeric threshold without hiding invalid input.
        try:  # Allows decimal commas during entry.
            value = float(self.tolerance.get().replace(",", "."))  # Parses the user's current tolerance.
        except ValueError:  # An unfinished value cannot be used for a pass/fail decision.
            return None  # Leaves the measured delta visible without classifying it.
        return value if math.isfinite(value) and value >= 0 else None  # Accepts only finite, nonnegative thresholds.

    def _schedule_analysis(self, event=None):  # Groups rapid selection and layout changes into one redraw.
        if self.refresh_job is None:  # Schedules at most one refresh at a time.
            self.refresh_job = self.after(35, self._refresh_analysis)  # Lets Tk finish updating the selection before plotting.

    def _refresh_analysis(self):  # Recomputes the visible analysis from the explicitly selected readings.
        if self.refresh_job is not None:  # Prevents a duplicate refresh when Show in chat needs the latest data immediately.
            self.after_cancel(self.refresh_job)  # Clears the scheduled update if it is still pending.
            self.refresh_job = None  # Makes a later redraw possible.
        self._refresh_controls()  # Initializes actions even when no CSV has been imported yet.
        target, samples = self._selection()  # Uses the reference and checked sample rows only.
        readings = ([target] if target is not None else []) + samples  # Places the target first in every visualization.
        tolerance = self._get_tolerance()  # Reads the current acceptance threshold for both the table and ΔE00 chart.
        space = self.space.get()  # Uses the existing color-space selector for Color Space plots.
        self._show_colors(target, samples, tolerance)  # Preserves the existing measured-color preview.
        self._show_differences(target, samples, tolerance)  # Preserves the existing numerical difference table.
        view = self.chart_view.get()  # Reads the single active chart choice.
        signature = (self.target, frozenset(self.checked), view, space, tolerance)  # Identifies the data and options used by this chart.
        if signature == getattr(self, "chart_signature", None):  # Keeps the existing figure when the selection did not change.
            return
        self.chart_signature = signature  # Records the calculation shown in the chart.
        if view != getattr(self, "settings_view", None):  # Moves controls only when the view changes.
            self.settings_view = view  # Records which options are in view.
            self.space_controls.pack_forget()  # Clears the previous color-space controls.
            self.tolerance_controls.pack_forget()  # Clears the previous tolerance controls.
            if view == "Color Space":  # Shows the coordinate selector beside the chart.
                self.space_controls.pack(fill="x")
            elif view == "Target Match":  # Shows the threshold used to classify color differences.
                self.tolerance_controls.pack(fill="x")
        if view == "Color Space":  # Offers only the color-space selector for this view.
            title = plot_space_title(space)  # Names the selected coordinate system.
            figure, note = color_space_comparison(readings, space, as_figure=True)  # Creates the matching visualization.
        elif view == "Target Match":  # Offers the comparison tolerance with the selected Target.
            title = "Target Match · ΔE00"  # Identifies the verified color-difference metric.
            figure, note = delta_e_comparison(target, samples, tolerance, as_figure=True)  # Compares compatible samples to the Target.
        else:  # Uses the measured wavelength series for Spectrum.
            title = "Spectral Curves"  # Names the wavelength graph without requiring a color conversion.
            figure, note = spectral_comparison(readings, target=target, as_figure=True)  # Uses the wavelengths recorded in the selected samples.
        self.chart_title.set(title)  # Keeps the plot title synchronized with the active view.
        self.chart_figure = figure  # Shares the active Matplotlib figure with the expand action and Chat.
        self.chart_note.configure(text=note)  # Describes the displayed data or how to populate the chart.
        self.expand_chart.configure(state="normal" if figure is not None else "disabled")  # Disables expansion while waiting for valid data.
        self.chart.itemconfigure(self.chart_item, image="")  # Clears the previous plot before drawing the new selection.
        self.chart.photo = None  # Releases the previous Tk chart image.
        if figure is None:  # Leaves the guidance in a compact card when no data can be plotted.
            self.chart.pack_forget()
        else:  # Shows the drawing area after any view-specific settings.
            self.chart.pack(fill="x", before=self.chart_note)
            self._schedule_chart_draw()  # Waits for Tk to give the canvas its final dimensions.

    def _show_colors(self, target, samples, tolerance):  # Draws large selected color patches and their values.
        for widget in self.colors.winfo_children():  # Removes previews for samples no longer checked.
            widget.destroy()  # Replaces old swatch controls with the current selection.
        if not target and not samples:  # Leaves the analysis empty until the user chooses a reading.
            tk.Label(self.colors, text="Select samples in the library to see their measured colors.", bg=WHITE, fg=MUTED, font=self.small_font, wraplength=260, justify="left").pack(anchor="w", pady=9)  # Shows the direct action needed to populate the card.
            return  # Avoids substituting demonstration data for a real measurement.
        values = ([(target, True)] if target else []) + [(sample, False) for sample in samples]  # Separates the target from the comparison samples.
        grid = tk.Frame(self.colors, bg=WHITE)  # Lets all selected patches flow into rows of two.
        grid.pack(fill="x")  # Expands the patches across the color comparison card.
        for column in (0, 1):  # Gives both patch columns equal width.
            grid.grid_columnconfigure(column, weight=1, uniform="patch")  # Prevents a long sample name from squeezing a neighboring patch.
        for index, (reading, reference) in enumerate(values):  # Builds a true display-color patch for each selected reading.
            tile = tk.Frame(grid, bg=WHITE, padx=4, pady=3)  # Provides visual spacing between two comparisons.
            tile.grid(row=index // 2, column=index % 2, sticky="nsew")  # Reflows larger sample sets into more rows.
            role = "Target" if reference else "Sample"  # Names the role the user assigned to this reading.
            tk.Label(tile, text=f"{role} · {reading.label}", bg=WHITE, fg=INK, font=self.small_font, anchor="w", wraplength=174, justify="left").pack(fill="x")  # Preserves the sample name and specular mode.
            if reading.display:  # Uses the actual calculated display color only when sRGB is valid.
                tk.Frame(tile, bg=reading.display.hex, height=54, highlightbackground=BORDER, highlightthickness=1).pack(fill="x", pady=3)  # Paints the complete patch in its computed sRGB color.
                clipped = " · gamut clipped" if reading.display.clipped else ""  # Discloses colors that require an sRGB approximation.
                tk.Label(tile, text=f"{reading.display.hex}{clipped}", bg=WHITE, fg=MUTED, font=self.small_font, anchor="w").pack(fill="x")  # Provides a readable color identifier.
            tk.Label(tile, text=format_value(reading, self.space.get()), bg=WHITE, fg=INK, font=self.small_font, anchor="w", wraplength=173, justify="left").pack(fill="x")  # Prints the same coordinates the user can send to the chat.
            if not reference:  # A Target is the reference point, not a sample tolerance result.
                delta = compare_readings(target, reading)  # Gets the comparison for this sample under matched conditions.
                if delta.value is not None:  # Shows a verified distance only when measurements can be compared.
                    color = INK if tolerance is None else PASS if delta.value <= tolerance else FAIL  # Matches the status color to the threshold result.
                    tk.Label(tile, text=f"ΔE00 {delta.value:.3f}", bg=WHITE, fg=color, font=self.heading_font, anchor="w").pack(fill="x", pady=(3, 0))  # Makes the distance easy to read near the measured color.

    def _show_differences(self, target, samples, tolerance):  # Lists component differences and tolerance results for all chosen samples.
        self.differences.delete(*self.differences.get_children())  # Clears results from the previous selection.
        for reading in samples:  # Adds one comparison row per checked sample.
            difference = compare_readings(target, reading)  # Validates the conditions before calculating CIEDE2000.
            if difference.value is None:  # Shows why a distance was not calculated.
                self.differences.insert("", "end", values=(reading.label, "—", "—", "—", "—", difference.note))  # Avoids displaying a false pass or fail.
                continue  # Leaves the next sample independently comparable.
            status = "Set tolerance" if tolerance is None else "Within tolerance" if difference.value <= tolerance else "Above tolerance"  # States the threshold decision in words.
            tag = "" if tolerance is None else "inside" if difference.value <= tolerance else "outside"  # Colors the result without relying solely on color.
            components = tuple(f"{value:+.2f}" for value in difference.components)  # Expresses component differences as Sample minus Target.
            self.differences.insert("", "end", values=(reading.label, *components, f"{difference.value:.3f}", status), tags=(tag,))  # Stores the result without changing selection.

    def _open_chart(self):  # Expands the current selection in an independent window.
        self._refresh_analysis()  # Applies a recently edited selection before opening the chart.
        if self.chart_figure is not None:  # Requires a chart with usable data.
            self.app.open_chart_window(self.chart_title.get(), self.chart_figure)  # Gives the popup the figure itself.

    def _schedule_chart_draw(self, event=None):  # Batches chart resizes while the window is being dragged.
        if self.chart_draw_job is not None:  # Keeps only the last pending redraw.
            self.after_cancel(self.chart_draw_job)
        self.chart_draw_job = self.after(75, self._draw_chart)  # Waits briefly for the canvas geometry to settle.

    def _draw_chart(self):  # Draws the selected figure at the workspace canvas size.
        self.chart_draw_job = None  # Allows future resize events to schedule a redraw.
        size = (self.chart.winfo_width(), self.chart.winfo_height())  # Gets the actual drawing surface in pixels.
        if self.chart_figure is None or min(size) < 40:  # Waits until usable data and canvas dimensions are available.
            return
        picture = figure_image(self.chart_figure, size=size, dpi=self.winfo_fpixels("1i"))  # Reflows the axes and text for this display.
        self.chart.photo = ImageTk.PhotoImage(picture, master=self)  # Holds the displayed image while the canvas uses it.
        self.chart.itemconfigure(self.chart_item, image=self.chart.photo)  # Replaces the pixels without changing the layout.

    def send_to_chat(self):  # Publishes the current Target, selected readings, and chart in the main conversation.
        self._refresh_analysis()  # Captures the latest checked rows, tolerance, and plot choices before posting.
        target, samples = self._selection()  # Uses only the user's chosen reference and samples.
        readings = ([target] if target else []) + samples  # Keeps the target first in text and swatch images.
        tolerance = self._get_tolerance()  # Uses the same threshold shown in the workspace.
        space = self.space.get()  # Uses the currently selected coordinates in the transcript.
        lines = ["Measurements", f"Sample Library ({len(readings)} selected)", f"Target: {target.label}" if target else "Target: not set"]  # Carries the visible library selection into Chat and Ollama context.
        if tolerance is not None:  # Includes the threshold applied by the comparison table and ΔE00 plot.
            lines.append(f"ΔE00 tolerance: ≤ {tolerance:g}")  # Records the active tolerance in the chat.
        title = self.chart_title.get()  # Uses the same chart title in Measurements and Chat.
        lines.append(f"Chart: {title}")  # Identifies the selected analysis in the transcript.
        swatches = []  # Collects requested color patches when display colors are available.
        for reading in readings:  # Prints values for every selected sample.
            label = f"Target · {reading.label}" if reading is target else reading.label  # Preserves the Target role in the result.
            difference = compare_readings(target, reading) if reading is not target else None  # Compares only samples against the target.
            delta = f" · ΔE00 {difference.value:.3f}" if difference and difference.value is not None else ""  # Reports the verified color difference where available.
            lines.append(f"{label} · {format_value(reading, space)}{delta} · {reading.source}")  # Includes coordinate values and file source.
            if reading.display:  # Renders only samples with a valid display color.
                swatches.append((label, reading.display, reading.origin))  # Retains actual measured color and gamut information.
        images = render_swatch_pages(swatches)  # Keeps the existing color patches in chat.
        note = self.chart_note.cget("text")  # Captures the chart coverage or selection guidance.
        if note:  # Adds the same chart context to the transcript.
            lines.append(note)
        chart_previews = []  # Holds the figure and its chat image if a valid chart is selected.
        chart_images = []  # Holds the chart image used by local vision follow-ups.
        if self.chart_figure is not None:  # Exports the selected graph at a readable resolution.
            image = figure_image(self.chart_figure, size=(1440, 900), dpi=144)  # Produces a detailed image for both Chat and Ollama.
            chart_previews.append((title, image, self.chart_figure))  # Keeps the figure for a responsive expanded view.
            chart_images.append(image)  # Gives Ollama the plotted data shown in Chat.
        self.app.publish_comparison(
            "\n".join(lines), images, model_images=chart_images or images, chart_previews=chart_previews,
        )  # Keeps the selected chart and swatches together with the measured values.

    def clear(self):  # Clears only the in-memory measurement library for a new comparison.
        self.library.clear()  # Discards the loaded rows from the workspace.
        self.checked.clear()  # Discards the sample selection.
        self.target = None  # Removes the previously chosen reference.
        self.table.delete(*self.table.get_children())  # Clears the visible table without deleting source files.
        self.expanded_library = False  # Restores the compact list for the next import.
        self._fit_library_height()  # Returns the library to its empty layout.
        self.import_message.configure(text="Choose CSV or Excel files to load readings.", fg=MUTED)  # Resets the file summary when the library is cleared.
        self.status.configure(text="Import measurement files to start a comparison.")  # Guides the next library action.
        self._refresh_analysis()  # Clears stale patches, charts, and differences.
