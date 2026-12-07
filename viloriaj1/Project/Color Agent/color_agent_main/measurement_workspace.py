"""Provide a measurement workspace with a user-selected target, samples, and color analysis."""

import math  # Checks the user-entered tolerance before classifying a color difference.
from pathlib import Path  # Normalizes the filenames returned by the file picker.
import threading  # Loads measurement files without blocking the window.
import tkinter as tk  # Provides the desktop layout, scroll area, and color patches.
from tkinter import filedialog, ttk  # Uses native file dialogs and a selectable table.

from PIL import Image, ImageDraw, ImageTk  # Draws checkbox indicators and sizes plotted images.

from color_rendering import render_swatch_pages  # Sends the exact rendered sample colors to the chat.
from color_spaces import SPACES  # Shares the color spaces offered by the existing measurement tools.
from measurement_comparison import chroma_comparison, chromaticity_comparison, color_space_comparison, compare_readings, component_difference_comparison, delta_e_comparison, format_value, lab_3d_comparison, lightness_comparison, load_file_readings, plot_space_title, prepare_reading, spectral_comparison, spectral_difference_comparison, uv_chromaticity_comparison  # Shares the selected analysis between the workspace and chat.


BG = "#F4F0FF"  # Matches the lavender application window.
WHITE = "#FFFFFF"  # Gives plots and measured colors a neutral surround.
INK = "#21194F"  # Uses the same dark legible text as the chat.
MUTED = "#5F5578"  # Separates descriptions from measured values.
PURPLE = "#6F35D3"  # Connects primary actions to the navigation color.
BORDER = "#DFD5F3"  # Separates the white analysis cards from the page.
PASS = "#176447"  # Identifies a difference within the user-entered tolerance.
FAIL = "#A53D43"  # Identifies a difference above the user-entered tolerance.
FILE_TYPES = [("Measurement tables", ("*.csv", "*.tsv", "*.txt", "*.xlsx")), ("All files", "*.*")]  # Uses native filters for CSV, text, and Excel exports.
PLOT_LAYOUTS = ("Single", "Two Vertical", "Two Horizontal")  # Controls how the existing chart area arranges one or two plots.
PLOT_TYPES = ("Spectral Curve", "Spectral Difference", "Color Space", "CIELAB a*b*", "CIELAB 3D", "CIELCh Polar", "CIE xy", "CIE u'v'", "XYZ Components", "sRGB Channels", "ΔE00", "ΔL* Δa* Δb*", "Lightness L*", "Chroma C*")  # Offers multiple scientific views while keeping them inside the existing compact selectors.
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
        self.chart_images = {}  # Shares the latest scientific plots between the workspace and chat.
        self.chart_notes = {}  # Tracks why a selected graph was empty or incomplete.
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
        self._build_analysis()  # Creates the four panels in the selected concept.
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
        plots = tk.Frame(self.page, bg=BG)  # Reuses the existing compact plot-control row without changing the application shell.
        plots.pack(fill="x", pady=(0, 5))  # Keeps layout and plot choices close to the existing measurement controls.
        tk.Label(plots, text="Plots", font=self.small_font, bg=BG, fg=INK).pack(side="left", padx=(0, 6))  # Labels the chart controls.
        tk.Label(plots, text="Layout", font=self.small_font, bg=BG, fg=MUTED).pack(side="left", padx=(0, 3))  # Identifies the subplot arrangement.
        self.plot_mode = tk.StringVar(self, value=PLOT_LAYOUTS[1])  # Starts with two stacked plots, which fits the narrow workspace without shrinking them too far.
        self.layout_choice = ttk.Combobox(plots, state="readonly", width=13, values=PLOT_LAYOUTS, textvariable=self.plot_mode)  # Uses one compact selector instead of adding another toolbar.
        self.layout_choice.pack(side="left", padx=(0, 8))  # Leaves room for the two plot selectors.
        self.layout_choice.bind("<<ComboboxSelected>>", self._change_plot_mode)  # Reflows only the measurement analysis cards.
        tk.Label(plots, text="Plot A", font=self.small_font, bg=BG, fg=MUTED).pack(side="left", padx=(0, 3))  # Labels the first subplot.
        self.plot_a_type = tk.StringVar(self, value=PLOT_TYPES[0])  # Keeps the spectral curve as the first default plot.
        self.plot_a_choice = ttk.Combobox(plots, state="readonly", width=18, values=PLOT_TYPES, textvariable=self.plot_a_type)  # Lets the user choose what the first chart displays.
        self.plot_a_choice.pack(side="left", padx=(0, 8))  # Keeps the selector on the existing row.
        self.plot_a_choice.bind("<<ComboboxSelected>>", self._schedule_analysis)  # Redraws only the plot content.
        tk.Label(plots, text="Plot B", font=self.small_font, bg=BG, fg=MUTED).pack(side="left", padx=(0, 3))  # Labels the optional second subplot.
        self.plot_b_type = tk.StringVar(self, value=PLOT_TYPES[2])  # Uses the selected color space as the second default plot.
        self.plot_b_choice = ttk.Combobox(plots, state="readonly", width=18, values=PLOT_TYPES, textvariable=self.plot_b_type)  # Gives the second chart an independent plot type.
        self.plot_b_choice.pack(side="left")  # Finishes the compact plot-control row.
        self.plot_b_choice.bind("<<ComboboxSelected>>", self._schedule_analysis)  # Redraws the second plot without touching imported data.
        self.option_bar = tk.Frame(self.page, bg=BG)  # Holds the color-space and tolerance inputs.
        self.option_bar.pack(fill="x", pady=(0, 8))  # Keeps calculation settings in view above the table.
        tk.Label(self.option_bar, text="Color space", font=self.small_font, fg=INK, bg=BG).pack(side="left", padx=(0, 5))  # Labels the displayed component values.
        self.space = ttk.Combobox(self.option_bar, state="readonly", width=13, values=("CIE XYZ", *SPACES))  # Offers the existing conversion formats.
        self.space.set("CIELAB")  # Uses Lab initially because ΔE00 is calculated from Lab coordinates.
        self.space.pack(side="left", padx=(0, 9))  # Keeps the field with its label.
        self.space.bind("<<ComboboxSelected>>", self._schedule_analysis)  # Refreshes the displayed numeric format.
        tk.Label(self.option_bar, text="ΔE00 tolerance", font=self.small_font, fg=INK, bg=BG).pack(side="left", padx=(0, 4))  # Labels the user-editable threshold.
        self.tolerance = ttk.Spinbox(self.option_bar, from_=0, to=100, increment=.1, width=6, command=self._schedule_analysis)  # Gives a direct way to enter a numeric threshold.
        self.tolerance.set("1.00")  # Supplies an editable starting point for the tolerance.
        self.tolerance.pack(side="left")  # Places the tolerance next to its units.
        self.tolerance.bind("<Return>", self._schedule_analysis)  # Applies a typed value when Enter is pressed.
        self.tolerance.bind("<FocusOut>", self._schedule_analysis)  # Applies changes when the user leaves the field.

    def _build_library(self):  # Creates the checkable list where the user chooses readings and the target.
        panel, body = self._card(self.page, "Sample Library")  # Groups imported rows in a single compact panel.
        panel.pack(fill="x", pady=(0, 9))  # Keeps the library near the import and Target controls.
        self.library_card = panel  # Retains the panel position when color-space controls are hidden.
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

    def _build_analysis(self):  # Keeps the existing measurement cards while making the two plot cards user-selectable.
        self.analysis = tk.Frame(self.page, bg=BG)  # Separates analysis surfaces from the import controls.
        self.analysis.pack(fill="both", expand=True)  # Lets the cards use the width available below the library.
        color_card, self.colors = self._card(self.analysis, "Color Comparison")  # Preserves the existing Target and Sample color patches.
        self.plot_a_title = tk.StringVar(self, value="A. Wavelength · Spectral Curves")  # Labels the first selected plot.
        plot_a_card, plot_a_body = self._card(self.analysis, "", self.plot_a_title)  # Reuses the first scientific chart card.
        self.plot_b_title = tk.StringVar(self, value=f"B. {plot_space_title(self.space.get())}")  # Labels the optional second selected plot.
        plot_b_card, plot_b_body = self._card(self.analysis, "", self.plot_b_title)  # Reuses the second scientific chart card.
        delta_card, delta_body = self._card(self.analysis, "Color Values & Difference")  # Preserves the existing numerical comparison table.
        self.cards = (color_card, plot_a_card, plot_b_card, delta_card)  # Keeps all analysis surfaces inside Measurements only.
        self.plot_widgets = {}  # Associates each selectable plot slot with a canvas and explanation label.
        for key, body in (("plot_a", plot_a_body), ("plot_b", plot_b_body)):  # Builds two reusable chart slots without changing the outer GUI.
            plot = tk.Canvas(body, width=1, height=188, bg=WHITE, bd=0, highlightthickness=0)  # Keeps charts compact enough for the current window.
            plot.pack(fill="both", expand=True)  # Lets each plot use its card's visible width.
            note = tk.Label(body, font=self.small_font, fg=MUTED, bg=WHITE, anchor="w", justify="left", wraplength=360)  # Explains missing or filtered data.
            note.pack(fill="x")  # Keeps chart caveats attached to their plots.
            item = plot.create_image(0, 0, anchor="center")  # Reuses a single image item during resizes.
            self.plot_widgets[key] = (plot, note, item)  # Retains the widgets needed for in-place rendering.
            plot.bind("<Configure>", lambda event, k=key: self._fit_chart(k))  # Scales the chart when the subplot changes width.
            plot.bind("<Button-1>", lambda event, k=key: self._open_chart(k))  # Opens the clicked preview at full readable size.
            plot.configure(cursor="hand2")  # Signals that each compact chart is interactive.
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

    def _change_plot_mode(self, event=None):  # Reflows only the plot cards while retaining all imported readings and settings.
        self._arrange(self.viewport.winfo_width())  # Repositions the existing measurement cards for the selected subplot layout.
        self._schedule_analysis()  # Updates the plots without importing the file again.

    def _fit_layout(self, event):  # Gives the content exactly the viewport's width.
        self.viewport.itemconfigure(self.page_window, width=event.width)  # Prevents the cards from creating horizontal area outside the workspace.
        self.import_message.configure(wraplength=max(180, event.width - 28))  # Keeps import feedback readable when the window narrows.
        self.status.configure(wraplength=max(160, event.width - 49))  # Wraps file and worksheet errors within the library card.
        self._arrange(event.width)  # Reflows buttons and cards based on the width available.

    def _arrange(self, width):  # Changes only the Measurements card grid; the main application GUI remains untouched.
        wide = width >= 840  # Uses two columns only when the existing workspace can fit them comfortably.
        largest = max(118, *(button.winfo_reqwidth() + 5 for button in self.actions))  # Accounts for larger desktop fonts when wrapping the toolbar.
        count = min(5, max(1, (width - 24) // largest))  # Keeps every action within the actual viewport.
        layout = self.plot_mode.get()  # Reads the selected one- or two-plot arrangement.
        if (wide, count, layout) == getattr(self, "layout", None):  # Avoids unnecessary regridding during ordinary height changes.
            return  # Leaves the active layout in place.
        self.layout = (wide, count, layout)  # Remembers the current graph and toolbar arrangement.
        self.wide = wide  # Records whether the analysis cards can stand side by side.
        for index, button in enumerate(self.actions):  # Places every action in its original order.
            row, column = divmod(index, count)  # Assigns the button to the current number of columns.
            button.grid(row=row, column=column, padx=(0, 5), pady=(0, 3), sticky="w")  # Keeps each action within the workspace.
        for card in self.cards:  # Clears only the analysis-card positions before placing the selected plot layout.
            card.grid_forget()  # Leaves the main app header, sidebar, and navigation unchanged.
        color_card, plot_a_card, plot_b_card, delta_card = self.cards  # Names the four existing measurement surfaces.
        if wide:  # Uses the available desktop width without forcing the overall window larger.
            color_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))  # Keeps color patches visible above the plot area.
            delta_card.grid(row=0, column=1, sticky="nsew", pady=(0, 8))  # Keeps the numerical comparison beside the patches.
            if layout == PLOT_LAYOUTS[0]:  # Single plot gets the full analysis width.
                plot_a_card.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 8))  # Makes one chart easy to inspect.
                self.plot_widgets["plot_a"][0].configure(height=270)  # Gives the single chart more vertical room.
            elif layout == PLOT_LAYOUTS[1]:  # Two Vertical stacks the two selected plots at readable width.
                plot_a_card.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 8))  # Places Plot A first.
                plot_b_card.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, 8))  # Places Plot B directly below it.
                self.plot_widgets["plot_a"][0].configure(height=210)  # Keeps stacked plots compact.
                self.plot_widgets["plot_b"][0].configure(height=210)  # Matches both subplot heights.
            else:  # Two Horizontal places the charts side by side when the workspace is wide enough.
                plot_a_card.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))  # Places Plot A on the left.
                plot_b_card.grid(row=1, column=1, sticky="nsew", pady=(0, 8))  # Places Plot B on the right.
                self.plot_widgets["plot_a"][0].configure(height=220)  # Uses a readable compact height.
                self.plot_widgets["plot_b"][0].configure(height=220)  # Matches the first subplot.
        else:  # Small windows keep every card full width and scroll vertically.
            color_card.grid(row=0, column=0, sticky="nsew", pady=(0, 8))  # Preserves color patches first.
            delta_card.grid(row=1, column=0, sticky="nsew", pady=(0, 8))  # Preserves numerical differences next.
            plot_a_card.grid(row=2, column=0, sticky="nsew", pady=(0, 8))  # Shows the first selected plot.
            self.plot_widgets["plot_a"][0].configure(height=220 if layout != PLOT_LAYOUTS[0] else 270)  # Keeps the single plot larger.
            if layout != PLOT_LAYOUTS[0]:  # Displays Plot B only in the two-plot layouts.
                plot_b_card.grid(row=3, column=0, sticky="nsew", pady=(0, 8))  # Uses vertical stacking when horizontal room is unavailable.
                self.plot_widgets["plot_b"][0].configure(height=220)  # Keeps the second chart readable.
        self.plot_b_choice.configure(state="disabled" if layout == PLOT_LAYOUTS[0] else "readonly")  # Makes it clear that Plot B is unused in Single mode.
        self.analysis.grid_columnconfigure(0, weight=1, uniform="workspace" if wide else "")  # Gives the first column the available width.
        self.analysis.grid_columnconfigure(1, weight=int(wide), uniform="workspace" if wide else "")  # Balances columns only when both are visible.
        self._schedule_analysis()  # Reflows plots after changing the layout.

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
        layout = self.plot_mode.get()  # Reads whether one or two plots are active.
        plot_types = (self.plot_a_type.get(),) if layout == PLOT_LAYOUTS[0] else (self.plot_a_type.get(), self.plot_b_type.get())  # Reads only visible subplot choices.
        self.plot_a_title.set(f"A. {self._plot_title(self.plot_a_type.get(), space)}")  # Keeps Plot A's heading synchronized with its selector.
        self.plot_b_title.set(f"B. {self._plot_title(self.plot_b_type.get(), space)}")  # Keeps Plot B's heading synchronized even when temporarily hidden.
        signature = (self.target, tuple(key for key in self.library if key in self.checked), layout, plot_types, space, tolerance)  # Redraws whenever data or a visible plot choice changes.
        if signature != getattr(self, "plot_signature", None):  # Reuses plots during unrelated resize events.
            self.plot_signature = signature  # Records the latest requested analysis.
            self.chart_images.clear()  # Prevents hidden or previous charts from being sent to chat later.
            self.chart_notes.clear()  # Keeps explanations aligned with the active plots.
            self._set_chart("plot_a", *self._plot_result(self.plot_a_type.get(), readings, target, samples, tolerance, space))  # Renders the first chosen plot.
            if layout != PLOT_LAYOUTS[0]:  # Renders the optional second plot only when visible.
                self._set_chart("plot_b", *self._plot_result(self.plot_b_type.get(), readings, target, samples, tolerance, space))  # Renders the second chosen plot.
            else:  # Clears a Plot B image left from a previous two-plot layout.
                self.chart_images.pop("plot_b", None)  # Keeps Show in chat aligned with the visible layout.
                self.chart_notes.pop("plot_b", None)  # Removes stale Plot B notes.
                plot, note, item = self.plot_widgets["plot_b"]  # Finds the hidden second chart widgets.
                note.configure(text="")  # Clears stale text before the next two-plot view.
                plot.itemconfigure(item, image="")  # Clears stale Plot B artwork.
                plot.photo = None  # Releases the hidden Tk image.

    def _plot_title(self, plot_type, space):  # Gives each selector option a concise scientific heading.
        titles = {
            "Spectral Curve": "Wavelength · Spectral Curves",
            "Spectral Difference": "Spectral Difference · Sample − Target",
            "CIELAB a*b*": "CIELAB · a* vs b*",
            "CIELAB 3D": "CIELAB · L*, a*, b*",
            "CIELCh Polar": "CIELCh · Hue & Chroma",
            "CIE xy": "CIE xy · Chromaticity",
            "CIE u'v'": "CIE 1976 · u'v' Chromaticity",
            "XYZ Components": "CIE XYZ · Tristimulus Values",
            "sRGB Channels": "sRGB · Red, Green & Blue",
            "ΔE00": "ΔE00 · Samples vs Target",
            "ΔL* Δa* Δb*": "CIELAB Components · Sample − Target",
            "Lightness L*": "CIELAB · Lightness L*",
            "Chroma C*": "CIELAB · Chroma C*",
        }  # Keeps every dropdown label paired with an explicit scientific title.
        if plot_type == "Color Space":  # Color Space follows the existing coordinate selector.
            return plot_space_title(space)  # Reuses the validated space-specific title.
        return titles.get(plot_type, plot_type)  # Leaves future additions readable even before a custom title is added.

    def _plot_result(self, plot_type, readings, target, samples, tolerance, space):  # Routes one subplot selector to the relevant chart code.
        if plot_type == "Spectral Curve":
            return spectral_comparison(readings)  # Overlays selected wavelength series.
        if plot_type == "Spectral Difference":
            return spectral_difference_comparison(target, samples)  # Shows sample-minus-target residuals on shared wavelengths.
        if plot_type == "Color Space":
            return color_space_comparison(readings, space)  # Follows the existing color-space selector.
        if plot_type == "CIELAB a*b*":
            return color_space_comparison(readings, "CIELAB")  # Gives a direct Lab chromatic-plane shortcut.
        if plot_type == "CIELAB 3D":
            return lab_3d_comparison(readings)  # Shows L*, a*, and b* together.
        if plot_type == "CIELCh Polar":
            return color_space_comparison(readings, "CIELCh (ab)")  # Shows hue angle and chroma radius.
        if plot_type == "CIE xy":
            return chromaticity_comparison(readings)  # Shows x-y chromaticity directly.
        if plot_type == "CIE u'v'":
            return uv_chromaticity_comparison(readings)  # Shows the CIE 1976 uniform chromaticity coordinates.
        if plot_type == "XYZ Components":
            return color_space_comparison(readings, "CIE XYZ")  # Compares tristimulus channels.
        if plot_type == "sRGB Channels":
            return color_space_comparison(readings, "sRGB")  # Compares rendered display channels when available.
        if plot_type == "ΔE00":
            return delta_e_comparison(target, samples, tolerance)  # Reuses the existing verified CIEDE2000 calculation.
        if plot_type == "ΔL* Δa* Δb*":
            return component_difference_comparison(target, samples)  # Shows signed Lab component errors.
        if plot_type == "Lightness L*":
            return lightness_comparison(readings)  # Compares CIELAB lightness directly.
        if plot_type == "Chroma C*":
            return chroma_comparison(readings)  # Compares C*ab magnitude directly.
        return None, f"Plot type {plot_type} is not available."  # Fails visibly instead of silently choosing another graph.

    def _set_chart(self, key, image, note):  # Replaces one graph and its coverage note in the workspace.
        self.chart_images[key], self.chart_notes[key] = image, note  # Shares the active results with the chat output.
        self.plot_widgets[key][1].configure(text=note)  # Shows how many samples contributed to the graph.
        self._fit_chart(key)  # Renders the selected plot inside its panel.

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

    def _open_chart(self, key):  # Opens the selected Measurements chart in a separate larger window.
        original = self.chart_images.get(key)  # Uses the same full-resolution figure that feeds Chat and Ollama.
        if original is None:  # Leaves an empty or incompatible plot slot unchanged.
            return  # Avoids opening a blank popup.
        plot_type = self.plot_a_type.get() if key == "plot_a" else self.plot_b_type.get()  # Identifies the selector that produced this chart.
        title = self._plot_title(plot_type, self.space.get())  # Uses the same scientific title shown above the compact preview.
        self.app.open_chart_window(title, original)  # Reuses the shared expanded-chart window used by Chat previews.

    def _fit_chart(self, key):  # Sizes each scientific figure to its own card.
        plot, _, item = self.plot_widgets[key]  # Finds the canvas for the chosen chart.
        original = self.chart_images.get(key)  # Retrieves the latest scientific rendering.
        if original is None:  # Empty or incompatible selections have an explanation but no graph.
            plot.itemconfigure(item, image="")  # Clears any chart from a previous selection.
            plot.photo = None  # Releases the obsolete displayed copy.
            return  # Keeps the explanatory note visible below the blank chart slot.
        width, height = plot.winfo_width(), plot.winfo_height()  # Reads the exact canvas dimensions.
        if min(width, height) < 15:  # Waits until Tk has assigned usable geometry.
            return  # Avoids reducing a plot to a meaningless one-pixel image.
        image = original.copy()  # Preserves the full-resolution figure for chat and future resizing.
        image.thumbnail((width, height), Image.Resampling.LANCZOS)  # Scales the figure without stretching its axes.
        plot.photo = ImageTk.PhotoImage(image, master=self)  # Retains the displayed Tk image.
        plot.coords(item, width // 2, height // 2)  # Centers the plot inside the chosen card.
        plot.itemconfigure(item, image=plot.photo)  # Reuses the image item so a redraw does not stack duplicates.

    def send_to_chat(self):  # Publishes the current Target, selected readings, and visible plot layout in the main conversation.
        self._refresh_analysis()  # Captures the latest checked rows, tolerance, and plot choices before posting.
        target, samples = self._selection()  # Uses only the user's chosen reference and samples.
        readings = ([target] if target else []) + samples  # Keeps the target first in text and swatch images.
        tolerance = self._get_tolerance()  # Uses the same threshold shown in the workspace.
        space = self.space.get()  # Uses the currently selected coordinates in the transcript.
        lines = ["Measurements", f"Sample Library ({len(readings)} selected)", f"Target: {target.label}" if target else "Target: not set"]  # Carries the visible library selection into Chat and Ollama context.
        if tolerance is not None:  # Includes the threshold applied by the comparison table and ΔE00 plot.
            lines.append(f"ΔE00 tolerance: ≤ {tolerance:g}")  # Records the active tolerance in the chat.
        visible_types = [self.plot_a_type.get()] if self.plot_mode.get() == PLOT_LAYOUTS[0] else [self.plot_a_type.get(), self.plot_b_type.get()]  # Lists only plots visible in Measurements.
        lines.append("Plots: " + " + ".join(self._plot_title(kind, space) for kind in visible_types))  # Documents the active subplot choices.
        swatches = []  # Collects requested color patches when display colors are available.
        for reading in readings:  # Prints values for every selected sample.
            label = f"Target · {reading.label}" if reading is target else reading.label  # Preserves the Target role in the result.
            difference = compare_readings(target, reading) if reading is not target else None  # Compares only samples against the target.
            delta = f" · ΔE00 {difference.value:.3f}" if difference and difference.value is not None else ""  # Reports the verified color difference where available.
            lines.append(f"{label} · {format_value(reading, space)}{delta} · {reading.source}")  # Includes coordinate values and file source.
            if reading.display:  # Renders only samples with a valid display color.
                swatches.append((label, reading.display, reading.origin))  # Retains actual measured color and gamut information.
        images = render_swatch_pages(swatches)  # Keeps the existing color patches in chat.
        lines.extend(note for note in self.chart_notes.values() if note)  # Describes which readings contributed to each visible plot.
        visible_keys = ["plot_a"] if self.plot_mode.get() == PLOT_LAYOUTS[0] else ["plot_a", "plot_b"]  # Preserves the displayed subplot order in Chat.
        chart_previews = []  # Couples each compact preview with the scientific title used by its expand window.
        for key, kind in zip(visible_keys, visible_types):  # Reads only plots currently visible in Measurements.
            image = self.chart_images.get(key)  # Retrieves the full-resolution chart behind the compact workspace preview.
            if image is not None:  # Skips incompatible plot slots that contain only an explanatory note.
                chart_previews.append((self._plot_title(kind, space), image))  # Gives Chat a named clickable preview.
        chart_images = [image for _, image in chart_previews]  # Sends full chart pixels to Ollama vision even though Chat displays smaller previews.
        self.app.publish_comparison(
            "\n".join(lines), images, model_images=chart_images or images, chart_previews=chart_previews,
        )  # Keeps the chat compact while retaining full chart context for follow-up interpretation.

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
