"""Starts the Color Science Agent interface and connects the chat to Ollama."""

import re  # Matches source lines produced by the model.
import sys  # Detects Windows for high-DPI configuration.
import tempfile  # Stores measurement charts temporarily so Ollama can inspect the charts already shown in Chat.
import threading  # Runs reference search and model requests in the background.
import tkinter as tk  # Provides the desktop widgets.
from pathlib import Path  # Builds paths independently of the current working directory.
from queue import Empty, SimpleQueue  # Passes events from the worker thread to the chat.
from tkinter import font as tkfont  # Adjusts the system font without requiring a particular font family.
from tkinter import filedialog, ttk  # Provides the native file picker and themed controls.

from PIL import Image, ImageOps, ImageTk  # Loads and resizes the artwork.

from ai_agent_module import NO_REFERENCE, OllamaChat, ollama_error_message  # Connects the chat to Ollama and formats connection failures.
from chat_view import ChatView  # Displays conversation bubbles and their inline visuals.
from local_references import (  # Retrieves text, CSV data, and images from local documents.
    build_measurement_context,  # Builds context from measurement files.
    build_reference_index,  # Prepares document excerpts for search.
    find_pdf_visual,  # Finds and renders a PDF image or page.
    is_image_request,  # Separates image requests from text questions.
    retrieve_reference_context,  # Selects excerpts relevant to the question.
)  # Ends the reference imports.


ASSETS = Path(__file__).resolve().parent / "Images"  # Locates the artwork packaged with the app.
BACKGROUND = "#F4F0FF"  # Sets the lavender window background.
CHAT_BACKGROUND = "#FCFCFE"  # Sets the light chat background.
INK = "#21194F"  # Sets the primary text color.
PURPLE = "#6F35D3"  # Colors the Send button and user messages.
SIDEBAR = "#24105E"  # Sets the dark background for the sidebar controls.
PLACEHOLDER = "Type your question here..."  # Labels the empty input field.
WELCOME_TEXT = (  # Defines the welcome message shown as chat text.
    "Hello! 👋\nI'm your Color Science Agent.\n"  # Introduces the assistant.
    "Ask me about color science, measurements, spectral data, analysis, or related topics."  # Lists the supported topics.
)  # Ends the welcome text.


def enable_windows_dpi():  # Enables crisp rendering on high-DPI Windows displays.
    if sys.platform != "win32":  # Applies DPI configuration only on Windows.
        return  # Leaves Tk's default scaling on Linux and macOS.
    import ctypes  # Loads native Windows libraries from Python.

    try:  # Tries the API used by current versions of Windows.
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Sets system-aware DPI scaling for the process.
    except (AttributeError, OSError):  # Handles older Windows versions without this API.
        ctypes.windll.user32.SetProcessDPIAware()  # Uses the older DPI API as a fallback.


def load_art(filename):  # Loads packaged artwork and closes the original file.
    with Image.open(ASSETS / filename) as source:  # Opens the requested asset.
        return source.convert("RGB")  # Returns a converted image independent of the open file.


class ColorScienceApp:  # Manages the window, conversation, and events from documents or Ollama.

    def __init__(self, root, bot=None):  # Sets up one session and builds the initial window.
        self.root = root  # Stores the Tkinter root window.
        self.bot = bot if bot is not None else OllamaChat()  # Uses the local Ollama assistant by default.
        self.events = SimpleQueue()  # Receives results without calling Tkinter from the worker thread.
        self.reference_chunks = None  # Defers reference indexing until the first technical question.
        self.busy = False  # Allows the user to send a question at startup.
        self.answer_parts = []  # Stores the fragments of the current reply.
        self.answer_bubble = None  # Tracks the current assistant bubble while a reply streams into it.
        self.measurement_dialog = None  # Reuses the advanced file picker and its active worksheet.
        self.measurement_workspace = None  # Creates the analysis workspace when the user opens it.
        self.recent_measurement_context = ""  # Keeps the latest Measurements result visible to follow-up questions in Chat.
        self.recent_measurement_images = []  # Keeps temporary paths for the latest charts so the vision model can inspect them.
        self.measurement_context_dir = tempfile.TemporaryDirectory(prefix="color_science_agent_")  # Isolates temporary chart files from the project and user documents.
        self.in_workspace = False  # Starts in the ordinary chat conversation.
        self.font = tkfont.nametofont("TkDefaultFont", root=root).copy()  # Copies the system's default UI font.
        self.font.configure(size=12)  # Sets a readable font size for questions and replies.
        self.button_font = self.font.copy()  # Uses a separate font for button labels.
        self.button_font.configure(size=11, weight="bold")  # Emphasizes each button's label.
        self._style_scrollbars()  # Styles the scrollbars without changing Tk's theme.

        root.title("Color Science Agent")  # Sets the title shown on the desktop.
        root.geometry("1280x850")  # Sets the initial size to fit both side panels.
        root.minsize(680, 510)  # Sets the minimum window size for the chat and its controls.
        root.configure(bg=BACKGROUND)  # Applies the app background color to the root window.
        root.grid_rowconfigure(1, weight=1)  # Lets the conversation area grow vertically.
        root.grid_columnconfigure(1, weight=1)  # Lets the chat take the available horizontal space.

        self.robot = ImageTk.PhotoImage(ImageOps.contain(load_art("robot.png"), (36, 36)), master=root)  # Loads the assistant avatar.
        self._build_header()  # Builds the illustrated header.
        self._build_sidebar()  # Builds the chat, session, and measurement actions.
        self._build_chat()  # Sets up the scrollable conversation history.
        self._build_capabilities()  # Displays the original capabilities panel.
        self._build_input()  # Adds the input field and Send button.
        self._add_message("assistant", WELCOME_TEXT)  # Inserts one welcome message as ordinary chat text.
        root.bind("<Configure>", self._layout_changed)  # Adjusts the layout when the window resizes.
        root.after_idle(self._layout_changed)  # Applies the actual window size after startup layout.
        self.poll_job = root.after(35, self._poll_events)  # Starts polling for worker events on the UI thread.
        root.protocol("WM_DELETE_WINDOW", self.close)  # Cleans up pending UI callbacks when the window closes.

    def _style_scrollbars(self):  # Styles the scrollbars in both the transcript and editor.
        style = ttk.Style(self.root)  # Defines a scrollbar style for this window.
        style.configure(  # Gives the scrollbar a narrow, low-contrast appearance.
            "ColorAgent.Vertical.TScrollbar", background="#C7B7E6", troughcolor="#F5F1FC",  # Uses lavender colors for the scrollbar and trough.
            bordercolor="#F5F1FC", arrowcolor=INK, width=11,  # Keeps the arrows and the track visible.
        )  # Keeps Tk's defaults for remaining scrollbar options.

    def _build_header(self):  # Fits the original header artwork to the available space while preserving its proportions.
        self.header_art = load_art("header.jpg")  # Loads the original robot, title, and waves.
        self.header = tk.Canvas(self.root, height=160, bg=BACKGROUND, highlightthickness=0)  # Reserves a canvas for the artwork.
        self.header.grid(row=0, column=0, columnspan=3, sticky="ew")  # Spans the header across all columns.
        self.header_item = self.header.create_image(0, 0, anchor="n")  # Creates one reusable canvas image item.
        self.header.bind("<Configure>", self._draw_header)  # Redraws the header when the canvas size changes.

    def _draw_header(self, event):  # Resizes and centers the header artwork.
        art = ImageOps.contain(self.header_art, (max(1, event.width), max(1, event.height)), Image.Resampling.LANCZOS)  # Preserves the aspect ratio.
        self.header_photo = ImageTk.PhotoImage(art, master=self.root)  # Keeps the Tk image alive while it is displayed.
        self.header.coords(self.header_item, event.width // 2, (event.height - art.height) // 2)  # Centers the artwork on the canvas.
        self.header.itemconfigure(self.header_item, image=self.header_photo)  # Updates the existing canvas item.

    def _button(self, parent, text, command):  # Creates a styled button with keyboard focus and active and disabled states.
        return tk.Button(  # Uses a native button with mouse and keyboard support.
            parent, text=text, command=command, font=self.button_font,  # Connects the button label to its action.
            bg=PURPLE, fg="white", activebackground="#5421A7", activeforeground="white",  # Sets the normal and active colors.
            disabledforeground="#E2D9F6", relief="flat", bd=0, padx=14, pady=8, takefocus=True,  # Sets padding, focus navigation, and the disabled text color.
            highlightthickness=2, highlightbackground=BACKGROUND, highlightcolor="#A78BFA",  # Gives keyboard focus a visible outline.
        )  # Returns the button for the caller to place.

    def _build_sidebar(self):  # Builds the sidebar with navigation buttons and the color graphic.
        panel = tk.Frame(self.root, bg=SIDEBAR, padx=8, pady=10)  # Groups the buttons and the graphic.
        panel.grid(row=1, column=0, rowspan=2, sticky="ns", padx=(8, 8), pady=(0, 8))  # Extends the sidebar alongside the chat and editor.
        self.chat_button = self._button(panel, "Chat", self.show_chat)  # Returns to the main conversation from the workspace.
        self.chat_button.pack(fill="x", pady=(0, 7))  # Makes the Chat button fill the sidebar width.
        self.new_button = self._button(panel, "New Session", self.new_session)  # Starts a new conversation.
        self.new_button.pack(fill="x", pady=(0, 7))  # Places New Session below Chat.
        self.measure_button = self._button(panel, "Measurements", self.open_measurements)  # Opens the local measurement picker.
        self.measure_button.pack(fill="x", pady=(0, 8))  # Keeps the measurement action visible even in a narrow window.
        for button in (self.chat_button, self.new_button, self.measure_button):  # Uses an unobtrusive outline on the dark sidebar.
            button.configure(highlightbackground=SIDEBAR)  # Keeps keyboard focus visible without a bright idle border.
        self._update_nav()  # Highlights the currently visible view.
        self.sidebar_art = load_art("sidebar.jpg")  # Keeps the full gamut graphic and swatches available for resizing.
        self.sidebar_canvas = tk.Canvas(panel, width=148, height=1, bg=SIDEBAR, highlightthickness=0, bd=0)  # Allocates a separate region for the artwork.
        self.sidebar_canvas.pack(fill="both", expand=True)  # Gives the artwork only the space left below all three buttons.
        self.sidebar_item = self.sidebar_canvas.create_image(0, 0, anchor="n")  # Creates one reusable artwork item.
        self.sidebar_canvas.bind("<Configure>", self._fit_sidebar)  # Scales the illustrations within their own region.

    def _fit_sidebar(self, event):  # Keeps the entire sidebar graphic inside the space left by the buttons.
        if event.width < 10 or event.height < 10:  # Skips a region too small to show useful artwork.
            self.sidebar_canvas.itemconfigure(self.sidebar_item, image="")  # Hides the artwork until the sidebar has space again.
            return  # Avoids scaling to dimensions too small to display.
        art = ImageOps.contain(self.sidebar_art, (min(148, event.width - 4), min(318, event.height - 4)), Image.Resampling.LANCZOS)  # Fits the graphic without clipping or distortion.
        self.sidebar_photo = ImageTk.PhotoImage(art, master=self.root)  # Retains the display copy for Tkinter.
        self.sidebar_canvas.coords(self.sidebar_item, event.width // 2, 3)  # Centers the graphic below the buttons.
        self.sidebar_canvas.itemconfigure(self.sidebar_item, image=self.sidebar_photo)  # Replaces the displayed image in place.

    def _build_capabilities(self):  # Shows the original capabilities panel when there is enough space beside the chat.
        art = ImageOps.contain(load_art("capabilities.jpg"), (296, 405), Image.Resampling.LANCZOS)  # Scales the original artwork for the panel.
        photo = ImageTk.PhotoImage(art, master=self.root)  # Converts the artwork to a Tkinter image.
        self.capabilities = tk.Label(self.root, image=photo, bg=BACKGROUND, bd=0)  # Creates a panel for the informational artwork.
        self.capabilities.image = photo  # Keeps the image alive for the session.
        self.capabilities.grid(row=1, column=2, sticky="n", padx=(0, 8))  # Places the capabilities panel on the right.

    def _build_chat(self):  # Creates a scrollable chat of separate conversation bubbles and pictures.
        self.chat = ChatView(self.root, self.font, self.robot, CHAT_BACKGROUND)  # Shares the app font and robot avatar with the chat view.
        self.chat.grid(row=1, column=1, sticky="nsew", padx=(0, 8), pady=(0, 8))  # Gives the conversation the center column.

    def _build_input(self):  # Adds a multiline editor, a placeholder, and the Send button.
        panel = tk.Frame(self.root, bg="white", padx=8, pady=7, highlightthickness=1, highlightbackground="#DDD6FE", highlightcolor="#A78BFA")  # Draws an outline around the editor area.
        panel.grid(row=2, column=1, columnspan=2, sticky="ew", padx=(0, 8), pady=(0, 8))  # Places the editor below the transcript.
        self.chat_input_panel = panel  # Lets the workspace use the full area while the editor is hidden.
        portrait = ImageOps.contain(load_art("scientist.jpg"), (100, 84), Image.Resampling.LANCZOS)  # Gives the scientist portrait a larger area beside the editor.
        photo = ImageTk.PhotoImage(portrait, master=self.root)  # Converts the portrait to the image displayed beside the editor.
        icon = tk.Label(panel, image=photo, bg="white", bd=0)  # Creates a label for the illustration to the left of the input.
        icon.image = photo  # Keeps the portrait in memory while it is displayed.
        icon.pack(side="left", padx=(0, 8))  # Adds space between the portrait and the input.
        self.send_button = self._button(panel, "Send", self.send_text)  # Binds the button to the send action.
        self.send_button.configure(width=7)  # Gives the button a comfortable target size.
        self.send_button.pack(side="right", padx=(8, 0))  # Keeps the button at the right edge as the window resizes.
        editor = tk.Frame(panel, bg="white")  # Groups the input field and its placeholder.
        editor.pack(side="left", fill="both", expand=True)  # Expands the editor to use the available space.
        self.input = tk.Text(editor, height=3, width=1, wrap="word", bg="white", fg=INK, insertbackground=INK, font=self.font, bd=0, highlightthickness=0)  # Creates the editable multiline text field.
        editor_scroll = ttk.Scrollbar(editor, orient="vertical", command=self.input.yview, style="ColorAgent.Vertical.TScrollbar")  # Supports scrolling through longer questions.
        editor_scroll.pack(side="right", fill="y")  # Gives the input scrollbar its own space.
        self.input.configure(yscrollcommand=editor_scroll.set)  # Keeps the scrollbar in sync with the input as it changes.
        self.input.pack(side="left", fill="both", expand=True)  # Fills the editor with the text field.
        self.placeholder = tk.Label(editor, text=PLACEHOLDER, font=self.font, fg="#70698A", bg="white", bd=0, anchor="nw", justify="left")  # Displays the hint separately from the question text.
        self.placeholder.bind("<Button-1>", self._focus_input)  # Lets the user click the hint to focus the editor.
        self.input.bind("<Configure>", self._fit_placeholder)  # Keeps the hint within the editor at larger display scales.
        self.input.bind("<FocusIn>", self._update_placeholder)  # Hides the hint when the editor gains focus.
        self.input.bind("<FocusOut>", self._update_placeholder)  # Restores the hint when an empty editor loses focus.
        self.input.bind("<Return>", self._enter_pressed)  # Sends the question with Enter.
        self.input.bind("<Shift-Return>", self._insert_newline)  # Inserts a newline with Shift+Enter.
        self._update_placeholder()  # Shows the placeholder at startup.

    def _layout_changed(self, event=None):  # Gives the chat more space in small windows and restores the panel in larger ones.
        if event is not None and event.widget is not self.root:  # Filters out size events from child widgets.
            return  # Handles only changes to the root window.
        width = self.root.winfo_width()  # Reads the new window width.
        height = self.root.winfo_height()  # Reads the height available for the capabilities panel.
        if not self.in_workspace and width >= 1024 and height >= 650:  # Shows capabilities only beside a sufficiently large chat.
            self.capabilities.grid()  # Restores the panel to its previous grid position.
        else:  # Gives the conversation priority in a compact window.
            self.capabilities.grid_remove()  # Temporarily hides the capabilities panel.
        self.header.configure(height=min(188, max(88, round(width * 193 / 1536))))  # Adjusts the header height to the window width.

    def _focus_input(self, event=None):  # Moves keyboard focus to the question editor.
        self.input.focus_set()  # Activates the text cursor in the input field.

    def _update_placeholder(self, event=None):  # Shows the placeholder only when the editor is empty and unfocused.
        focused = event.type == tk.EventType.FocusIn if event else self.root.focus_get() is self.input  # Checks whether the editor is gaining focus.
        if focused or self.input.get("1.0", "end-1c"):  # Checks whether the hint would overlap active input.
            self.placeholder.place_forget()  # Removes the hint from the editor.
        else:  # Shows the hint when the unfocused editor is empty.
            self.placeholder.place(in_=self.input, x=3, y=1, relwidth=1, width=-6)  # Restricts the hint to the text field, before the scrollbar.

    def _fit_placeholder(self, event):  # Wraps the hint when the available editor width shrinks.
        self.placeholder.configure(wraplength=max(1, event.width - 6))  # Keeps the hint readable without covering the scroll control.

    def _enter_pressed(self, event):  # Sends the question and prevents Enter from inserting a newline.
        self.send_text()  # Calls the same send action as the button.
        return "break"  # Stops Tk's default Enter behavior.

    def _insert_newline(self, event):  # Inserts a newline in the question when Shift+Enter is pressed.
        if self.input.tag_ranges("sel"):  # Checks for selected text to replace.
            self.input.delete("sel.first", "sel.last")  # Removes the selected text.
        self.input.insert("insert", "\n")  # Inserts a newline at the cursor.
        self.input.see("insert")  # Keeps the cursor in view after the insertion.
        return "break"  # Stops Tk from inserting a second newline.

    def _add_message(self, role, text):  # Adds a bubble for a new question, reply, or status message.
        return self.chat.add_message(role, text)  # Keeps the bubble widget available for streamed updates.

    def _display_answer(self, text):  # Replaces the visible reply without creating another message.
        self.chat.update_message(self.answer_bubble, text)  # Reflows the current assistant bubble to fit the new text.

    def _append_answer(self, parts):  # Adds a batch of streamed text to the active reply.
        self.answer_parts.extend(parts)  # Retains the complete reply for display and local source attribution.
        self._display_answer("".join(self.answer_parts))  # Updates the bubble once for this batch.

    def _show_image(self, visual):  # Adds a PDF image below its source citation.
        try:  # Handles a missing or unreadable rendered image.
            with Image.open(visual["path"]) as source:  # Opens the PNG rendered by PyMuPDF.
                original = source.convert("RGB")  # Copies the pixels before closing the file.
        except OSError as error:  # Keeps the response usable if the source file could not be read.
            self._display_answer(f"Could not display the PDF image: {error}")  # Reports the display failure in the assistant bubble.
            return  # Leaves the conversation without a broken image.
        caption = f"{visual['pdf_name']} · page {visual['page_number']}"  # Identifies the document and page in the bubble.
        self._display_answer(f"Found in {caption}.")  # Replaces the temporary status with the verified PDF source.
        title = visual.get("figure_title")  # Uses the printed title when the course poster supplied the figure.
        if title:  # Lets the reader inspect the coordinate labels at a larger size.
            self.chat.add_image(
                original, preview=True, title=title,  # Keeps the cited figure visible in the conversation.
                on_open=lambda: self.open_chart_window(title, original),  # Opens the original crop at the window size.
            )  # Gives the poster figure the same expand action as measurement charts.
        else:  # Displays other PDF images with their existing layout.
            self.chat.add_image(original)  # Keeps the image underneath its source citation.

    def _set_busy(self, busy):  # Enables or disables actions that could interrupt a reply.
        self.busy = busy  # Shares the busy state between buttons and keyboard shortcuts.
        state = "disabled" if busy else "normal"  # Selects the corresponding Tk button state.
        self.send_button.configure(state=state)  # Prevents another send while a question is being processed.
        self.new_button.configure(state=state)  # Prevents a reset while an answer is still being prepared.
        self.measure_button.configure(state=state)  # Prevents a measurement tool from replacing an active reply.

    def _update_nav(self):  # Indicates whether Chat or Measurements is the active workspace.
        self.chat_button.configure(bg=SIDEBAR if self.in_workspace else PURPLE)  # Highlights Chat when the conversation is visible.
        self.measure_button.configure(bg=PURPLE if self.in_workspace else SIDEBAR)  # Highlights Measurements while analysis is visible.
        self.new_button.configure(bg=SIDEBAR)  # Treats New Session as an action rather than a separate screen.

    def show_chat(self):  # Restores the chat view without losing the measurement library.
        self.in_workspace = False  # Restores the chat grid and sidebar selection.
        if self.measurement_workspace is not None:  # The user may return to chat before opening any readings.
            self.measurement_workspace.grid_remove()  # Hides analysis while retaining imported readings and choices.
        self.chat.grid()  # Restores the current transcript.
        self.chat_input_panel.grid()  # Restores the input editor and scientist illustration.
        self._layout_changed()  # Shows the capabilities panel when the window has room.
        self._update_nav()  # Highlights the Chat action.
        self._focus_input()  # Makes it easy to continue typing.

    def open_measurements(self):  # Opens the full-screen measurement workspace from the side navigation.
        if self.busy:  # Waits until the currently running model request has finished.
            return  # Keeps the in-progress response visible.
        if self.measurement_workspace is None:  # Builds the workspace only when first opened.
            try:  # Leaves the ordinary chat usable if an analysis dependency is missing.
                from measurement_workspace import MeasurementWorkspace  # Loads instrument analysis tools on demand.

                self.measurement_workspace = MeasurementWorkspace(self)  # Creates the library and scientific panels.
            except ImportError as error:  # Reports which measurement dependency could not be loaded.
                self._add_message("assistant", f"Install the measurement dependencies listed in README.txt.\n{error}")  # Points to the existing install instructions.
                return  # Keeps the chat visible on import failure.
        self.in_workspace = True  # Prevents chat-only controls from reappearing during a resize.
        for widget in (self.chat, self.chat_input_panel, self.capabilities):  # Gives the selected design room for all measurement panels.
            widget.grid_remove()  # Hides each chat widget without clearing its current state.
        self.measurement_workspace.grid(row=1, column=1, rowspan=2, columnspan=2, sticky="nsew", padx=(0, 8), pady=(0, 8))  # Fills the area beneath the header next to the sidebar.
        self._update_nav()  # Shows Measurements as the active navigation item.

    def open_chart_window(self, title, chart):  # Displays a chart at the actual size of a resizable plotting window.
        from measurement_charts import figure_image  # Redraws scientific figures only when the chart tool is used.

        window = tk.Toplevel(self.root)  # Gives the chart its own window and native maximize controls.
        window.title(f"{title} — Expanded View")  # Uses the chart's name in the window title.
        screen_w, screen_h = window.winfo_screenwidth(), window.winfo_screenheight()  # Reads the available display dimensions.
        width, height = min(1240, int(screen_w * .91)), min(830, int(screen_h * .86))  # Opens with most of the screen available for the plot.
        window.geometry(f"{width}x{height}")  # Sets a useful starting size.
        window.minsize(min(590, width), min(405, height))  # Keeps scientific labels legible on smaller displays.
        window.configure(bg=BACKGROUND)  # Matches the main window colors.
        heading = tk.Frame(window, bg=BACKGROUND)  # Keeps the title and close action together.
        heading.pack(fill="x", padx=12, pady=(9, 5))  # Leaves the rest of the window to the chart.
        ttk.Button(heading, text="Close", command=window.destroy).pack(side="right")  # Provides a visible close action.
        tk.Label(heading, text=title, bg=BACKGROUND, fg=INK, font=self.button_font, anchor="w").pack(side="left", fill="x", expand=True)  # Identifies the expanded figure.
        plot = tk.Canvas(window, bg="white", width=1, height=1, bd=0, highlightthickness=0)  # Keeps image dimensions independent of window geometry.
        plot.pack(fill="both", expand=True, padx=10, pady=(0, 10))  # Uses the plotting area across the expanded window.
        item = plot.create_image(0, 0, anchor="center")  # Centers both native figures and raster charts.
        resize_job = None  # Tracks the next redraw while the user resizes the window.

        def draw():  # Draws new axes and text for the canvas dimensions.
            nonlocal resize_job  # Clears the scheduled work when it runs.
            resize_job = None  # Allows the next resize to queue a render.
            size = (plot.winfo_width(), plot.winfo_height())  # Reads the true space inside the expanded window.
            if min(size) < 40:  # Waits for Tk to allocate the canvas.
                return
            if isinstance(chart, Image.Image):  # Legacy chart imports may already be rendered.
                image = ImageOps.contain(chart, size, Image.Resampling.LANCZOS)  # Fits raster charts at either larger or smaller sizes.
            else:  # Workspace charts are drawn fresh for the expanded viewport.
                image = figure_image(chart, size=size, dpi=window.winfo_fpixels("1i"))  # Reflows the layout with readable axis text.
            plot.photo = ImageTk.PhotoImage(image, master=window)  # Holds the Tk image while it is displayed.
            plot.coords(item, size[0] // 2, size[1] // 2)  # Centers the plot after resizing.
            plot.itemconfigure(item, image=plot.photo)  # Replaces the chart without affecting the canvas size.

        def cancel_draw(event=None):  # Cancels pending work before another resize or after closing.
            nonlocal resize_job  # Shares the scheduled callback handle.
            if resize_job is not None:  # Checks whether a redraw is outstanding.
                plot.after_cancel(resize_job)  # Removes the old callback from the Tk queue.
                resize_job = None  # Records that no redraw remains.

        def schedule_draw(event):  # Coalesces resize events while the user drags the window.
            nonlocal resize_job  # Stores the callback for the latest canvas size.
            cancel_draw()  # Cancels any render based on the previous size.
            resize_job = plot.after(75, draw)  # Redraws once the latest resize settles.

        plot.bind("<Configure>", schedule_draw)  # Draws after the first layout and after every later resize.
        plot.bind("<Destroy>", cancel_draw)  # Prevents callbacks from targeting a closed plot.
        window.bind("<Escape>", lambda event: window.destroy())  # Lets the user dismiss the chart with the keyboard.

    def open_measurement_mapping(self):  # Opens the manual sheet, sample, and column selection dialog.
        if self.measurement_dialog is None:  # Creates a dialog only the first time advanced import is needed.
            self.measurement_dialog = MeasurementDialog(self)  # Builds the existing file and mapping controls.
        self.measurement_dialog.set_library_mode(self.in_workspace)  # Shows the selection controls appropriate to this workflow.
        self.measurement_dialog.show()  # Lets the user choose the sheet, columns, and rows to import.

    def _remember_measurement_context(self, text, images):  # Stores the latest visible analysis for follow-up questions to Ollama.
        self.recent_measurement_context = (text or "").strip()  # Keeps the same values and plot names the user can see in Chat.
        for path in self.recent_measurement_images:  # Removes chart files from the previous published comparison.
            try:
                Path(path).unlink(missing_ok=True)  # Cleans only temporary copies created by this app session.
            except OSError:  # Continues if a temporary chart could not be removed.
                continue  # Lets the remaining chart files be processed.
        self.recent_measurement_images = []  # Starts a fresh visual context for the new comparison.
        folder = Path(self.measurement_context_dir.name)  # Uses the private temporary directory created for this application instance.
        for index, image in enumerate(images or [], start=1):  # Saves the visible scientific plots for the local vision model.
            if not isinstance(image, Image.Image):  # Ignores unexpected display objects instead of failing Show in chat.
                continue
            path = folder / f"measurement_chart_{index}.png"  # Gives each current chart a stable local image path.
            image.convert("RGB").save(path, format="PNG")  # Preserves the plotted content without changing the original image object.
            self.recent_measurement_images.append(str(path))  # Makes the chart available to Ollama's image input.

    def _uses_recent_measurement_context(self, question):  # Detects follow-ups that refer to results already shown in Chat.
        if not self.recent_measurement_context:
            return False
        text = (question or "").casefold()  # Supports natural English and Spanish follow-up wording.
        terms = (
            "chart", "charts", "plot", "plots", "graph", "graphs", "measurement", "measurements",
            "result", "results", "data", "information", "values", "target", "sample", "samples",
            "interpret", "explain", "analyze", "analyse", "compare", "comparison", "this", "these", "that", "those",
            "gráfica", "graficas", "gráficas", "gráfico", "graficos", "gráficos", "medición", "mediciones",
            "resultado", "resultados", "datos", "información", "informacion", "valores", "objetivo", "muestra", "muestras",
            "interpreta", "interpretar", "explica", "explicar", "analiza", "analizar", "compara", "comparación", "comparacion",
            "esto", "esta", "estas", "este", "estos", "esa", "esas", "ese", "esos",
        )
        return any(term in text for term in terms)  # Keeps unrelated conversation from being anchored to an old chart.

    def publish_comparison(self, text, images, model_images=None, chart_previews=None):  # Adds the selected measurement comparison to the current chat.
        self._remember_measurement_context(text, model_images if model_images is not None else images)  # Gives later Ollama questions the same analysis the user sees.
        self.show_chat()  # Brings the transcript into view while retaining the workspace selections.
        self._add_message("user", "Compare selected measurements")  # Records the user's explicit workspace action.
        self._add_message("assistant", text)  # Shows the chosen target, measured values, and comparable differences.
        for image in images:  # Keeps color swatches and other non-chart visuals in their existing presentation.
            self.chat.add_image(image)  # Embeds the supporting image in the conversation.
        for title, image, figure in chart_previews or []:  # Publishes clickable previews of the selected figures.
            self.chat.add_image(
                image, preview=True, title=title,
                on_open=lambda chart=figure, chart_title=title: self.open_chart_window(chart_title, chart),
            )  # Redraws the chart in the expanded window using the original figure.
        self.chat.scroll_to_bottom()  # Makes the published comparison immediately visible.

    def start_measurement(self, mode, option, samples, settings, source):  # Schedules a local chart, conversion, or color preview.
        if self.busy:  # Protects the current reply if an action is invoked twice.
            return  # Keeps the active operation running.
        label = option if mode != "Color swatches" else "Render colors"  # Gives the action a clear text equivalent.
        self._add_message("user", f"{label} · {len(samples)} selected · {source}")  # Records the user's action in the conversation.
        self.answer_bubble = self._add_message("assistant", "Preparing measurements…")  # Creates the bubble that will hold the measurement result.
        self.chat.scroll_to_bottom()  # Makes the submitted operation visible in the chat.
        self._set_busy(True)  # Disables competing operations until the result is ready.
        worker = threading.Thread(  # Runs table calculations and image rendering off the UI thread.
            target=self._calculate_measurement, args=(mode, option, samples, settings, source), daemon=True,  # Captures the current selection.
        )  # Completes the background worker configuration.
        worker.start()  # Keeps the window responsive while processing the data.

    def _calculate_measurement(self, mode, option, samples, settings, source):  # Computes the result and returns it to Tk through the event queue.
        try:  # Makes validation errors and dependency failures visible in chat.
            from color_rendering import render_colors  # Loads the color patch renderer for this tool.
            from color_spaces import convert_xyz, measurement_xyz  # Loads the shared color calculation functions.
            from measurement_charts import chart_measurements  # Loads the Matplotlib graph builder.

            condition = f"{settings.illuminant} · {settings.observer} observer"  # Identifies the measurement reference conditions.
            images = []  # Holds the optional chart or swatch panels.
            if mode == "Chart":  # Builds the selected scientific plot.
                image, detail = chart_measurements(samples, option, settings)  # Draws the selected rows without sending them to Ollama.
                images.append(image)  # Passes the plot to the in-chat image view.
                names = ", ".join(sample.label for sample in samples)  # Provides the full names even if a chart label was shortened.
                text = f"{option} · {source}\n{detail}\nSamples: {names}"  # Captions the chart and names its underlying data.
            elif mode == "Conversion":  # Writes selectable numerical color coordinates into the chat.
                lines = [f"{option} · {source}\n{condition} · white Y={settings.xyz_scale}"]  # Labels the requested space and conditions.
                for sample in samples:  # Converts each chosen measurement separately.
                    try:  # Adds the sample name when conversion rejects the data.
                        xyz, origin = measurement_xyz(sample, settings)  # Gets normalized XYZ and its data source.
                        value = convert_xyz(xyz, option, settings)  # Uses standard color-space transforms.
                    except ValueError as error:  # Reports an invalid sample in context.
                        raise ValueError(f"{sample.name}: {error}") from error  # Preserves the original reason for validation.
                    lines.append(f"{sample.label} · {value} · {origin}")  # Adds a copyable text row that includes the measurement mode.
                text = "\n".join(lines)  # Displays the full set of converted measurements.
            else:  # Renders actual solid color patches for the selected rows.
                images, swatches = render_colors(samples, settings)  # Calculates and draws the displayed sRGB colors.
                lines = [f"sRGB color swatches · {source}\n{condition} · white Y={settings.xyz_scale}"]  # Describes the chosen conversion conditions.
                for name, display, origin in swatches:  # Gives a text equivalent alongside the visible patches.
                    flag = " · gamut clipped" if display.clipped else ""  # Notes when a displayable approximation was needed.
                    lines.append(f"{name} · {display.hex}{flag} · {origin}")  # Includes the full sample name and copyable HEX.
                text = "\n".join(lines)  # Prepares the swatch captions and source data for the transcript.
            chart_title = option if mode == "Chart" else None  # Marks standalone charts as expandable in Chat.
            self.events.put(("measurement", (text, images, chart_title)))  # Sends the complete local result to the UI thread.
        except Exception as error:  # Keeps the chat usable after a bad file, data selection, or install.
            self.events.put(("error", f"Could not process the measurements.\n\n{error}"))  # Shows the explanation in the conversation.

    def new_session(self):  # Resets Ollama's conversation and clears the transcript and images.
        if self.busy:  # Checks for an active reply before resetting the history.
            return  # Defers a new session until the current reply finishes.
        self.show_chat()  # Returns to the conversation when starting a new chat.
        self.bot.new_session()  # Resets the model's history to its system instructions.
        self.recent_measurement_context = ""  # Prevents a new chat from inheriting an earlier measurement analysis.
        self.recent_measurement_images = []  # Clears references to charts from the previous session.
        self.chat.clear()  # Removes the old conversation and releases its images.
        self.answer_bubble = None  # Releases the last reply widget from the previous conversation.
        self.answer_parts.clear()  # Discards the previous reply fragments.
        self.input.delete("1.0", "end")  # Clears the draft from the previous session.
        self._add_message("assistant", WELCOME_TEXT)  # Inserts a fresh welcome message.
        self._focus_input()  # Focuses the editor for the first question.

    def send_text(self):  # Displays the question and starts answering it without blocking the window.
        if self.busy:  # Checks for active work even when Enter bypasses the disabled Send button.
            return  # Prevents a second concurrent request.
        question = self.input.get("1.0", "end-1c").strip()  # Reads and trims the question text.
        if not question:  # Checks whether the trimmed question is empty.
            self._focus_input()  # Returns focus so the user can type.
            return  # Skips empty requests.
        self.input.delete("1.0", "end")  # Clears the editor after accepting the question.
        self.placeholder.place_forget()  # Dismisses a placeholder that may have appeared when Send took focus.
        self._focus_input()  # Lets the user type the next question while the reply arrives.
        self._add_message("user", question)  # Displays the submitted question before the search starts.
        self.answer_bubble = self._add_message("assistant", "Thinking…")  # Creates the temporary bubble for the streamed reply.
        self.chat.scroll_to_bottom()  # Brings the newly submitted question into view.
        self.answer_parts.clear()  # Clears the buffer of earlier reply fragments.
        self._set_busy(True)  # Disables actions that would conflict with the active request.
        worker = threading.Thread(target=self._answer_question, args=(question,), daemon=True)  # Creates the background worker.
        worker.start()  # Starts the worker without blocking the UI.

    def _answer_question(self, question):  # Resolves a local visual or streams a text reply from a worker thread.
        try:  # Converts worker failures into events for the UI thread.
            if is_image_request(question):  # Handles visual requests with local documents.
                visual = find_pdf_visual(question)  # Finds and renders a matching PDF page or figure.
                if "error" in visual:  # Checks for a search error returned as data.
                    self.events.put(("error", visual["error"]))  # Queues the explanation for display in the chat.
                else:  # Handles a rendered image ready for the transcript.
                    self.events.put(("visual", visual))  # Sends the visual result to the UI thread.
                return  # Ends a visual request without calling Ollama.

            casual = self.bot.is_casual_message(question)  # Distinguishes casual conversation from a technical question.
            use_recent = self._uses_recent_measurement_context(question)  # Checks whether the question refers to the analysis already visible in Chat.
            recent = self.recent_measurement_context[:5000] if use_recent else ""  # Prioritizes the active workspace result without overflowing the model context.
            context = (f"RECENT MEASUREMENTS SHOWN IN CHAT:\n{recent}\n\n" if recent else "")  # Names the exact chart/data context so the model does not ask which result is meant.
            sources = []  # Tracks the names of files included in the request.
            if not casual:  # Looks up local evidence for technical questions.
                if self.reference_chunks is None:  # Builds the reference index once per app run.
                    self.reference_chunks = build_reference_index()  # Reads documents outside the UI thread.
                remaining = max(1000, 9000 - len(context))  # Reserves room first for the user's currently displayed measurement result.
                measurements, csv_sources = build_measurement_context(question, max_chars=min(3000, remaining))  # Adds relevant local measurement files when the question names them.
                remaining = max(0, 9000 - len(context) - len(measurements))  # Gives document retrieval only the context space still available.
                references, doc_sources = retrieve_reference_context(question, self.reference_chunks, max_chars=remaining) if remaining else ("", [])  # Adds supporting document excerpts when space remains.
                context += references + measurements  # Combines current Chat measurements with local reference evidence.
                sources = list(dict.fromkeys(doc_sources + csv_sources))  # Removes duplicate filenames while preserving their order.

            model_images = self.recent_measurement_images if use_recent else None  # Sends the exact visible charts to the vision model for chart interpretation.
            for part in self.bot.user_message(question, extra_context=context, images=model_images):  # Reads the model reply one fragment at a time.
                self.events.put(("text", part))  # Queues each fragment without touching Tk widgets.
            self.events.put(("done", (sources, casual)))  # Signals completion and passes the source names to the UI.
        except Exception as error:  # Handles connection, read, or model response failures.
            self.events.put(("error", ollama_error_message(error)))  # Explains refused connections and other failures in the chat.

    def _poll_events(self):  # Handles worker results in Tkinter and batches text to reduce flicker.
        parts = []  # Collects the fragments received since the last poll.
        for _ in range(256):  # Limits work per poll to keep the window responsive.
            try:  # Reads until the queue is empty or the batch limit is reached.
                kind, payload = self.events.get_nowait()  # Gets the next worker event without blocking.
            except Empty:  # Handles an empty event queue.
                break  # Returns control to the Tkinter event loop.
            if kind == "workspace_import":  # Handles file loading independently of replies and measurement outputs.
                self.measurement_workspace.finish_file_import(*payload)  # Displays the imported rows or the read error on the main thread.
                continue  # Leaves any active chat request untouched.
            if kind == "text":  # Collects text before updating the transcript.
                parts.append(payload)  # Adds this fragment to the current display batch.
                continue  # Checks the next event for more text to combine.
            if parts:  # Handles final events after any pending text fragments.
                self._append_answer(parts)  # Displays the waiting text first.
                parts.clear()  # Clears the batch so it is not inserted twice.
            if kind == "done":  # Handles a completed Ollama reply.
                self._finish_answer(*payload)  # Displays the finished reply with the local source attribution.
            elif kind == "visual":  # Handles a successful local figure search.
                self._show_image(payload)  # Embeds the image and cites its PDF page.
            elif kind == "measurement":  # Receives a finished local calculation.
                text, images, chart_title = payload  # Reads the caption, visual panels, and optional standalone chart title.
                self._display_answer(text)  # Replaces the progress message with the result.
                for image in images:  # Inserts each chart or group of color swatches.
                    if chart_title is None:  # Keeps swatches in their usual presentation.
                        self.chat.add_image(image)  # Shows the rendered colors in Chat.
                    else:  # Makes charts created from Chat's import dialog expandable as well.
                        self.chat.add_image(
                            image, preview=True, title=chart_title,  # Displays the chart as a named preview.
                            on_open=lambda chart=image, title=chart_title: self.open_chart_window(title, chart),  # Opens the source chart at a larger size.
                        )  # Keeps the chart in the conversation.
            else:  # Handles an error reported by the worker.
                self._display_answer(payload)  # Replaces the temporary reply with the error.
            self._set_busy(False)  # Re-enables sending and starting a new session.
        if parts:  # Handles batches that contain only partial reply text.
            self._append_answer(parts)  # Displays that text on the current UI cycle.
        self.poll_job = self.root.after(35, self._poll_events)  # Schedules another poll on the UI thread.

    def _finish_answer(self, sources, casual):  # Removes model-written citations and adds sources selected by local search.
        answer = "".join(self.answer_parts)  # Joins the reply fragments into one response.
        lines = [line for line in answer.splitlines() if not re.match(r"^\s*(?:sources?|fuentes?)\s*:", line, re.I)]  # Drops source lines added by the model.
        answer = "\n".join(lines).strip() or "No text was returned by the model."  # Gives the user a message when the model returned no text.
        if not casual:  # Adds source information for technical replies.
            if not sources or NO_REFERENCE.casefold() in answer.casefold():  # Checks whether the response has supporting local sources.
                answer += "\n\nSource: Not found in local documents"  # States that local supporting documents were not found.
            else:  # Uses the files included in the context sent to Ollama.
                label = "Source" if len(sources) == 1 else "Sources"  # Chooses a singular or plural source label.
                answer += f"\n\n{label}: {', '.join(sources)}"  # Lists the filenames selected by the app.
        self._display_answer(answer)  # Displays the final text with its source information.

    def close(self):  # Closes the app and cancels scheduled UI updates.
        self.root.after_cancel(self.poll_job)  # Cancels the recurring event poll.
        self.measurement_context_dir.cleanup()  # Removes temporary chart images created for Ollama visual follow-ups.
        self.root.destroy()  # Destroys the window without waiting for the background worker.


class MeasurementDialog(tk.Toplevel):  # Lets the user map columns, select samples, and choose what to show in chat.

    def __init__(self, app):  # Prepares the controls without opening a model or loading a file.
        from color_spaces import ILLUMINANTS, OBSERVERS, SPACES, SPECTRAL_UNITS, XYZ_SOURCES, ColorSettings  # Loads color options on demand.
        from measurement_charts import CHARTS, COLUMN_ROLES, export_xyz_conditions, guess_columns, load_table, measurements_from_table, workbook_sheets  # Loads instrument table tools on demand.

        super().__init__(app.root)  # Opens a child window after the measurement dependencies are loaded.
        self.app = app  # Stores the controller that publishes results or opens the measurement library.
        self.to_library = False  # Sends selections to the chat unless Advanced import is opened from the workspace.
        self.load_table = load_table  # Reads measurement tables when requested.
        self.workbook_sheets = workbook_sheets  # Finds the available sheets in the file picker.
        self.guess_columns = guess_columns  # Suggests instrument column mappings.
        self.build_samples = measurements_from_table  # Builds samples from the selected mappings.
        self.settings_factory = ColorSettings  # Takes a snapshot of the color measurement settings.
        self.read_xyz_conditions = export_xyz_conditions  # Reads the instrument conditions attached to the selected axes.
        self.file_xyz_conditions = None  # Tracks whether the active table declares its XYZ conditions.
        self.spectrum_only = XYZ_SOURCES[2]  # Identifies the option that can use a different illuminant or observer.
        self.unit_options = SPECTRAL_UNITS  # Keeps the raw and percentage display choices in one place.
        self.charts, self.spaces = CHARTS, SPACES  # Keeps the available charts and spaces for the operation picker.
        self.path = None  # Tracks the user's chosen document.
        self.table = None  # Holds the active sheet or delimited table.
        self.samples = []  # Holds the rows or spectra shown in the selection list.
        self.title("Measurements")  # Identifies the dialog in the window manager.
        self.geometry("760x585")  # Opens with room for column controls and several rows.
        self.minsize(640, 520)  # Prevents the controls from being cropped.
        self.transient(app.root)  # Keeps the tool window associated with the chat.
        self.protocol("WM_DELETE_WINDOW", self.dismiss)  # Retains the last table and selection when the dialog is closed.
        self.bind("<Escape>", lambda event: self.dismiss())  # Lets Escape close the dialog.

        self.configure(bg=BACKGROUND)  # Matches the lavender surface of the main window.
        self._style_dialog()  # Gives the measurement controls a consistent appearance.
        panel = ttk.Frame(self, style="Measurement.TFrame", padding=14)  # Adds padding around the picker.
        panel.pack(fill="both", expand=True)  # Lets the sample list use additional window height.
        source = ttk.Frame(panel, style="Measurement.TFrame")  # Places file and worksheet selection together.
        source.pack(fill="x", pady=(0, 8))  # Keeps file selection at the top of the dialog.
        ttk.Button(source, text="Open file", command=self._open_file, style="Measurement.TButton").pack(side="left")  # Opens the native file picker.
        self.file_label = ttk.Label(source, text="CSV, TSV, or Excel (.xlsx)", style="Measurement.TLabel")  # Shows the selected file or supported export formats.
        self.file_label.pack(side="left", padx=10)  # Keeps the filename close to the file control.
        self.sheet = ttk.Combobox(source, width=18, state="disabled")  # Enables sheet selection only for Excel files.
        self.sheet.bind("<<ComboboxSelected>>", self._load_sheet)  # Reads the newly selected worksheet.

        mapping = ttk.LabelFrame(panel, text="Match file columns", padding=7, style="Measurement.TLabelframe")  # Groups sample, XYZ, and spectral mappings.
        mapping.pack(fill="x", pady=(0, 8))  # Keeps mappings above the measurement list.
        self.column_inputs = {}  # Stores comboboxes by their measurement role.
        self.spectral_fields = []  # Keeps the optional wavelength fields together for the manual mapping view.
        self.include_spectra = tk.BooleanVar(self, value=True)  # Includes spectral data unless the user chooses an XYZ-only import.
        self.manual_spectra = tk.BooleanVar(self, value=False)  # Automatically reads wavelength headers in ordinary instrument files.
        for index, role in enumerate(COLUMN_ROLES):  # Creates two rows of three labeled controls.
            row, column = divmod(index, 3)  # Assigns a consistent position to each role.
            mapping.columnconfigure(column * 2 + 1, weight=1)  # Expands field widths as the dialog grows.
            picker = self._picker(mapping, role, ("",), "", row, column * 2, width=12)  # Starts without a mapped file column.
            picker.bind("<<ComboboxSelected>>", self._refresh_samples)  # Rebuilds the sample list when a mapping changes.
            self.column_inputs[role] = picker  # Makes the current mapping available to the parser.
            if role in ("Wavelength", "Spectral value"):  # Keeps per-column mapping hidden for standard wavelength exports.
                self.spectral_fields.extend(mapping.grid_slaves(row=row, column=column * 2))  # Retains the associated field label.
                self.spectral_fields.append(picker)  # Controls the label and dropdown together.
        ttk.Checkbutton(mapping, text="Include wavelengths", variable=self.include_spectra, command=self._spectral_mapping_changed).grid(row=2, column=0, columnspan=3, sticky="w", pady=4)  # Lets the user import XYZ without wavelength data.
        self.manual_spectra_button = ttk.Checkbutton(mapping, text="Map wavelength/value columns", variable=self.manual_spectra, command=self._spectral_mapping_changed)  # Offers manual mapping only when spectral data is wanted.
        self.manual_spectra_button.grid(row=2, column=3, columnspan=3, sticky="w", pady=4)  # Places manual mapping next to the wavelength switch.
        self._show_spectral_fields()  # Keeps the optional dropdowns out of the default view.

        list_panel = ttk.Frame(panel, style="Measurement.TFrame")  # Groups the selection list with its scrollbar.
        list_panel.pack(fill="both", expand=True, pady=(0, 8))  # Gives the list the flexible part of the dialog.
        columns = {"Sample": 202, "Mode": 58, "Created": 143, "X": 60, "Y": 60, "Z": 60, "Bands": 58}  # Reserves room for the instrument name, mode, date, and measurements.
        self.rows = ttk.Treeview(list_panel, columns=tuple(columns), show="headings", selectmode="extended", height=6, style="Measurement.Treeview")  # Lets users select one or more instrument readings.
        for name, width in columns.items():  # Defines the width and alignment of each visible field.
            self.rows.heading(name, text=name)  # Labels each measurement column.
            anchor = "w" if name in {"Sample", "Mode", "Created"} else "e"  # Left-aligns names and dates and right-aligns numbers.
            self.rows.column(name, width=width, minwidth=35, anchor=anchor, stretch=name == "Sample")  # Allows the sample name to use the available space.
        self.rows.pack(side="left", fill="both", expand=True)  # Fills the list height and width.
        scrollbar = ttk.Scrollbar(list_panel, orient="vertical", command=self.rows.yview)  # Allows browsing long files.
        scrollbar.pack(side="right", fill="y")  # Places the scrollbar outside the numeric columns.
        self.rows.configure(yscrollcommand=scrollbar.set)  # Keeps the scrollbar in sync with visible measurements.
        self.rows.bind("<<TreeviewSelect>>", self._update_selection)  # Updates the action as the selection changes.

        settings = ttk.LabelFrame(panel, text="Measurement settings", padding=7, style="Measurement.TLabelframe")  # Keeps scientific settings explicit.
        settings.pack(fill="x", pady=(0, 8))  # Keeps settings visible beside the selected measurement list.
        self.white = self._picker(settings, "Illuminant", ILLUMINANTS, "D65", 0, 0, width=7)  # Uses D65 initially and lets users match the instrument.
        self.observer = self._picker(settings, "Observer", tuple(OBSERVERS), "2°", 0, 2, width=6)  # Uses the 2° observer initially for standard sRGB.
        self.scale = self._picker(settings, "White Y", ("100", "1"), "100", 0, 4, width=6)  # Lets users match the instrument's XYZ scale.
        self.xyz_source = self._picker(settings, "XYZ source", XYZ_SOURCES, XYZ_SOURCES[0], 1, 0, span=3, width=21)  # Supports measured XYZ and spectral integration.
        self.xyz_source.bind("<<ComboboxSelected>>", self._apply_file_conditions)  # Releases the recorded conditions when recalculating XYZ from the spectrum.
        self.spectral_units = self._picker(settings, "Spectral units", SPECTRAL_UNITS, SPECTRAL_UNITS[0], 1, 4, width=18)  # Leaves the units unspecified until the user selects them.
        settings.columnconfigure(3, weight=1)  # Gives the longer XYZ source field extra space.

        actions = ttk.Frame(panel, style="Measurement.TFrame")  # Places the operation, its options, and submit action together.
        actions.pack(fill="x")  # Keeps the submit button available at the bottom.
        self.operation = self._picker(actions, "Show", ("Chart", "Conversion", "Color swatches"), "Chart", 0, 0, width=15)  # Opens with the graph workflow selected.
        self.operation.bind("<<ComboboxSelected>>", self._update_operation)  # Displays only options relevant to the selected output.
        self.option = self._picker(actions, "Type", CHARTS, CHARTS[0], 0, 2, width=19)  # Offers the available chart types initially.
        actions.columnconfigure(3, weight=1)  # Leaves room for the operation-specific choice.
        self.show_button = ttk.Button(actions, text="Show in chat", command=self._submit, style="MeasurementAccent.TButton")  # Starts a local calculation for the selected rows.
        self.show_button.grid(row=0, column=4, padx=(8, 0))  # Keeps the submit action aligned with its inputs.
        self.direct_output_controls = [widget for widget in actions.winfo_children() if widget is not self.show_button]  # Allows Advanced import to focus on the data instead of the result type.
        self.status = ttk.Label(panel, text="Open a measurement file to select samples.", wraplength=595, style="Measurement.TLabel")  # Gives concise status and field validation.
        self.status.pack(fill="x", pady=(8, 0))  # Keeps validation visible without a separate pop-up.
        self._update_selection()  # Disables submission until samples are selected.

    def _style_dialog(self):  # Styles the measurement controls without changing the main window's theme.
        style = ttk.Style(self)  # Registers styles scoped by their measurement-specific names.
        style.configure("Measurement.TFrame", background=BACKGROUND)  # Colors the dialog's layout groups.
        style.configure("Measurement.TLabel", background=BACKGROUND, foreground=INK)  # Keeps headings and hints readable.
        style.configure("Measurement.TLabelframe", background=BACKGROUND, bordercolor="#DDD6FE")  # Gives related fields a subtle outline.
        style.configure("Measurement.TLabelframe.Label", background=BACKGROUND, foreground=INK, font=self.app.button_font)  # Names each field group.
        style.configure("Measurement.TButton", padding=(10, 5))  # Gives the file action a comfortable click target.
        style.configure("MeasurementAccent.TButton", padding=(11, 5), foreground="white", background=PURPLE)  # Emphasizes the action that sends output to chat.
        style.map("MeasurementAccent.TButton", foreground=[("disabled", "#676075")], background=[("disabled", "#E8E1F3"), ("active", "#5421A7")])  # Provides feedback for disabled and pressed states.
        style.configure("Measurement.Treeview", rowheight=25, foreground=INK, background="white", fieldbackground="white")  # Makes the sample table easier to scan.
        style.map("Measurement.Treeview", background=[("selected", PURPLE)], foreground=[("selected", "white")])  # Identifies selected samples with a high-contrast row.

    @staticmethod  # Builds a labeled native field without depending on dialog state.
    def _picker(parent, label, values, initial, row, column, width, span=1):  # Creates a read-only combobox with its adjacent label.
        ttk.Label(parent, text=label, style="Measurement.TLabel").grid(row=row, column=column, sticky="w", padx=(0, 5), pady=3)  # Places the visible field label.
        field = ttk.Combobox(parent, values=values, state="readonly", width=width)  # Limits entry to the available choices.
        field.set(initial)  # Applies the current default value.
        field.grid(row=row, column=column + 1, columnspan=span, sticky="ew", padx=(0, 9), pady=3)  # Lines up the field with related settings.
        return field  # Lets the caller bind callbacks or read a selected value.

    def set_library_mode(self, using_workspace):  # Shows only import-relevant controls when adding to the workspace.
        self.to_library = using_workspace  # Directs the selected readings to the measurement workspace.
        self.title("Advanced import" if using_workspace else "Measurements")  # Names the active import workflow.
        self.show_button.configure(text="Add selected readings" if using_workspace else "Show in chat")  # Describes what will happen to the data.
        for widget in self.direct_output_controls:  # Hides chart and conversion options when the user is only importing data.
            if using_workspace:  # The result is selected later in the analysis workspace.
                widget.grid_remove()  # Leaves the data and measurement controls in view.
            else:  # The separate chat tool still needs a result selection.
                widget.grid()  # Restores direct chart, swatch, and conversion options.

    def show(self):  # Brings back the table and its previous selection.
        self.deiconify()  # Makes the dialog visible again.
        self.lift()  # Raises the dialog over the transcript.
        if not self.winfo_viewable():  # Waits for the window manager when showing a hidden dialog.
            self.wait_visibility()  # Ensures the window is visible before requesting a modal grab.
        self.grab_set()  # Gives the dialog focus while the user is choosing data.
        self.focus_set()  # Enables immediate keyboard navigation and Escape.

    def dismiss(self):  # Returns control to the chat while retaining the current table.
        self.grab_release()  # Allows input to the main window again.
        self.withdraw()  # Hides the selection dialog without clearing it.

    def _open_file(self):  # Opens a table from an explicitly chosen local file.
        filename = filedialog.askopenfilename(  # Uses the operating system's file picker.
            parent=self, title="Open spectrophotometer measurements",  # Describes the requested file.
            filetypes=[("Measurement tables", "*.csv *.tsv *.txt *.xlsx"), ("All files", "*.*")],  # Filters to supported formats by default.
        )  # Returns an empty value if the user cancels.
        if not filename:  # Preserves the current selection when the picker is canceled.
            return  # Leaves the current measurement table open.
        try:  # Checks the new source before replacing dialog state.
            path = Path(filename)  # Retains the full local path for loading.
            sheets = self.workbook_sheets(path)  # Reads sheet names for Excel files.
            table = self.load_table(path, sheets[0] if sheets else None)  # Opens the first sheet or the only delimited table.
        except Exception as error:  # pandas and the file system can raise different parse or read errors.
            self.status.configure(text=f"Could not open the file: {error}")  # Explains the problem without clearing the previous table.
            return  # Keeps the last successfully loaded file active.
        self.path = path  # Stores the newly loaded file after its table was read successfully.
        self.file_label.configure(text=path.name if len(path.name) < 40 else path.name[:37] + "…")  # Shows the file without pushing controls out of view.
        self.sheet.configure(values=sheets, state="readonly" if sheets else "disabled")  # Shows workbook choices when present.
        self.sheet.set(sheets[0] if sheets else "")  # Displays the selected sheet name.
        if sheets:  # Shows the sheet picker only if the uploaded file is an Excel workbook.
            self.sheet.pack(side="right")  # Places the workbook tabs at the right edge.
        else:  # Instrument CSVs contain a single table.
            self.sheet.pack_forget()  # Removes the unused sheet selector from the CSV workflow.
        self._set_table(table)  # Suggests columns and shows the samples.

    def _load_sheet(self, event=None):  # Loads the worksheet chosen in the workbook selector.
        try:  # Keeps a failed worksheet from leaving stale rows selectable under the new name.
            table = self.load_table(self.path, self.sheet.get())  # Reads just the selected sheet.
        except Exception as error:  # Handles malformed or otherwise unreadable sheets.
            self.table = None  # Clears the previous sample data for the failed sheet.
            self._refresh_samples()  # Disables actions until a valid sheet is selected.
            self.status.configure(text=f"Could not read the worksheet: {error}")  # Describes the selected sheet's problem.
            return  # Waits for another worksheet selection.
        self._set_table(table)  # Refreshes all role mappings and sample rows.

    def _show_spectral_fields(self):  # Shows the wavelength dropdowns only for explicit long-format mapping.
        include = self.include_spectra.get()  # Reads whether the user wants to keep spectral data.
        self.manual_spectra_button.configure(state="normal" if include else "disabled")  # Disables mapping controls for a color-values-only import.
        for field in self.spectral_fields:  # Treats both mapping labels and their dropdowns as one group.
            if include and self.manual_spectra.get():  # Reveals the fields only when needed.
                field.grid()  # Restores the optional wavelength or spectral value selector.
            else:  # Standard wide exports use their detected band headers.
                field.grid_remove()  # Keeps the common view free of manual wavelength dropdowns.

    def _spectral_mapping_changed(self):  # Rebuilds the sample preview when the user changes spectral inclusion or mapping.
        self._show_spectral_fields()  # Updates the optional mapping controls.
        self._refresh_samples()  # Immediately shows which samples can be imported with the chosen settings.

    def _set_table(self, table):  # Refreshes column choices and suggests recognized measurements.
        self.table = table  # Stores the DataFrame for mapping changes.
        suggested = self.guess_columns(table.columns)  # Detects common header names.
        if not all(suggested[axis] for axis in "XYZ"):  # Leaves an incomplete coordinate set for manual mapping.
            suggested.update(dict.fromkeys("XYZ", ""))  # Avoids silently treating an incomplete triplet as XYZ.
        if not all(suggested[role] for role in ("Wavelength", "Spectral value")):  # Uses wide-format bands until a complete long mapping is available.
            suggested.update(dict.fromkeys(("Wavelength", "Spectral value"), ""))  # Clears an accidental partial mapping.
        for role, picker in self.column_inputs.items():  # Updates the available columns for each role.
            picker.configure(values=("", *table.columns))  # Allows a role to be left unassigned.
            picker.set(suggested[role])  # Applies the suggested mapping when one was found.
        self.manual_spectra.set(bool(suggested["Wavelength"] and suggested["Spectral value"]))  # Reveals mapping for a recognized long-format export.
        self._show_spectral_fields()  # Hides unnecessary dropdowns for files with wavelength headers.
        self.spectral_units.set(self.unit_options[0])  # Prevents the units of a previous file from being applied to this table.
        self._refresh_samples()  # Rebuilds the selectable measurement list.
        reflectance_export = any(  # Suggests percentage reflectance for recognizable SCI or SCE instrument exports.
            sample.specular.upper() in {"SCI", "SCE"} and sample.spectrum and  # Requires an explicitly identified specular measurement.
            1 < max(value for _, value in sample.spectrum) <= 150 and all(value >= 0 for _, value in sample.spectrum)  # Looks for nonnegative percent-scale readings.
            for sample in self.samples  # Inspects the newly imported measurements rather than the previous file.
        )  # Ends the unit suggestion rule.
        if reflectance_export:  # Keeps the suggestion editable in case the instrument uses a different convention.
            self.spectral_units.set(self.unit_options[1])  # Suggests Reflectance (%) for this export.
        if self.file_xyz_conditions and any(sample.xyz is not None and max(sample.xyz) > 1 for sample in self.samples):  # Recognizes recorded XYZ above the unit scale.
            self.scale.set("100")  # Suggests the standard instrument scale used by the loaded triplets.

    def _apply_file_conditions(self, event=None):  # Protects the illuminant and observer when using the file's actual XYZ measurement.
        use_file = self.file_xyz_conditions is not None and self.xyz_source.get() != self.spectrum_only  # Only locks values for the recorded XYZ workflow.
        if use_file:  # Uses the same settings shown in the column headers.
            white, observer = self.file_xyz_conditions  # Reads the experiment's illuminant and observer.
            self.white.set(white)  # Displays the recorded illuminant in the settings row.
            self.observer.set(observer)  # Displays the recorded CIE observer.
        state = "disabled" if use_file else "readonly"  # Allows a different setup when integrating the spectrum.
        self.white.configure(state=state)  # Enables selection only when the input white point is not fixed by the file.
        self.observer.configure(state=state)  # Enables selection only when the input observer is not fixed by the file.

    def _refresh_samples(self, event=None):  # Rebuilds the sample list from the active mappings.
        self.rows.delete(*self.rows.get_children())  # Removes rows from the previous file or mapping.
        self.samples = []  # Prevents a stale selection from being sent to chat.
        self.file_xyz_conditions = None  # Recomputes conditions whenever the XYZ column mapping changes.
        if self.table is not None:  # Waits until the user opens a measurement file.
            roles = {role: picker.get() for role, picker in self.column_inputs.items()}  # Captures the current column assignments.
            if not self.manual_spectra.get():  # A wide instrument export does not use wavelength/value mapping.
                roles.update(dict.fromkeys(("Wavelength", "Spectral value"), ""))  # Reads wavelength bands from the column headers.
            try:  # Report malformed or conflicting rows in place.
                conditions = self.read_xyz_conditions(roles)  # Detects the illuminant and observer on instrument headers.
                if conditions and conditions[0] not in self.white["values"]:  # Rejects a qualified white point the conversion library does not expose here.
                    raise ValueError(f"Illuminant {conditions[0]} is unavailable. Clear the XYZ mapping to work with the spectrum.")  # Avoids a conversion under the wrong illuminant.
                self.samples = self.build_samples(self.table, roles, include_spectra=self.include_spectra.get())  # Includes spectra only when the user requests them.
                self.file_xyz_conditions = conditions  # Stores the verified header conditions for the settings controls.
            except ValueError as error:  # A mapping may be incomplete while the user is editing it.
                self._apply_file_conditions()  # Re-enables the settings when the column mapping is incomplete.
                self._update_selection()  # Disables the submit action for an unusable mapping.
                self.status.configure(text=str(error))  # Identifies the assignment that needs attention.
                return  # Waits for the next mapping choice.
        self._apply_file_conditions()  # Applies the recorded XYZ settings after the mapping is validated.
        visible = ["Sample"]  # Always shows the sample name.
        if any(sample.specular for sample in self.samples):  # Adds the mode only for exports that actually contain it.
            visible.append("Mode")  # Shows SCI or SCE in its own column.
        if any(sample.created for sample in self.samples):  # Adds the date only when the file contains one.
            visible.append("Created")  # Shows the instrument's date as recorded.
        self.rows.configure(displaycolumns=(*visible, "X", "Y", "Z", "Bands"))  # Keeps plain CSVs compact and displays metadata when available.
        for index, sample in enumerate(self.samples):  # Shows the measurements in file order.
            xyz = tuple(f"{value:.6g}" for value in sample.xyz) if sample.xyz is not None else ("–",) * 3  # Displays recorded XYZ only when all coordinates are available.
            self.rows.insert("", "end", iid=str(index), values=(sample.name, sample.specular, sample.created, *xyz, len(sample.spectrum)))  # Shows the recorded mode, timestamp, XYZ, and band count.
        if self.samples and not self.to_library:  # Leaves the advanced import selection entirely to the user.
            self.rows.selection_set("0")  # Preserves the direct chat workflow when used outside the workspace.
        self._update_selection()  # Refreshes the selection count and button state.

    def _update_operation(self, event=None):  # Shows options for the chosen output.
        mode = self.operation.get()  # Checks whether the result is a chart, conversion, or patch.
        choices = self.charts if mode == "Chart" else self.spaces if mode == "Conversion" else ()  # Resolves the available types.
        self.option.configure(values=choices, state="readonly" if choices else "disabled")  # Darkens the unused type field for swatches.
        self.option.set(choices[0] if choices else "sRGB")  # Shows the default type or the standard preview space.
        self._update_selection()  # Applies the current sample limit for this output.

    def _update_selection(self, event=None):  # Reports how many rows will be sent and checks chart readability.
        count = len(self.rows.selection())  # Counts the rows selected with the mouse or keyboard.
        oversized = not self.to_library and self.operation.get() == "Chart" and count > 8  # Limits a single chart to distinct series and legend entries.
        self.show_button.configure(state="normal" if count and not oversized else "disabled")  # Enables only a usable selection.
        if oversized:  # Provides a clear way to keep overlapping graphs readable.
            message = "Select up to 8 samples per chart. You can send another chart for the remaining samples."  # Explains the per-chart limit.
        elif count:  # Gives the selected band range and instrument conditions before running a tool.
            message = f"{count} of {len(self.samples)} selected"  # Identifies how many readings will be used.
            if count == 1:  # A specific band range is useful when one reading is selected.
                sample = self.samples[int(self.rows.selection()[0])]  # Finds the selected measurement by its row ID.
                if sample.spectrum:  # Some files contain coordinates but no wavelength readings.
                    first, last = sample.spectrum[0][0], sample.spectrum[-1][0]  # Reads the measured range without extrapolation.
                    message += f" · {len(sample.spectrum)} bands, {first:g} to {last:g} nm"  # Shows the exact imported wavelength coverage.
            if self.file_xyz_conditions:  # Distinguishes an explicit measurement condition from a dialog default.
                white, observer = self.file_xyz_conditions  # Reads the recorded conditions from the qualified headers.
                message += f" · File XYZ: {white} / {observer}"  # Summarizes the settings attached to the recorded triplet.
        elif self.table is not None and not self.samples:  # Gives feedback for a table with no recognized measurements.
            message = "Map complete X, Y and Z coordinates, or enable Include wavelengths." if not self.include_spectra.get() else "Map X, Y and Z or wavelength/value columns. Headers such as 400[nm] are detected automatically."  # Explains why the current settings found no measurements.
        else:  # Handles startup or a selection cleared by the user.
            message = "Select one or more samples." if self.samples else "Open a measurement file to select samples."  # Indicates the next available action.
        self.status.configure(text=message)  # Displays the current selection or validation state.

    def _submit(self):  # Captures the selection and sends it to the local calculation worker.
        selected = tuple(self.samples[int(row)] for row in sorted(self.rows.selection(), key=int))  # Keeps the order from the file.
        mode, option = self.operation.get(), self.option.get()  # Captures the selected calculation.
        if not selected or (not self.to_library and mode == "Chart" and len(selected) > 8):  # Rechecks state before submitting from the button.
            return  # Waits for a usable number of measurements.
        settings = self.settings_factory(self.white.get(), self.observer.get(), int(self.scale.get()), self.xyz_source.get(), self.spectral_units.get())  # Freezes the scientific settings for the worker.
        source = f"{self.path.name} / {self.sheet.get()}" if self.sheet.get() else self.path.name  # Names the actual file and worksheet in the transcript.
        self.dismiss()  # Returns focus to the chat while the result is generated.
        if self.to_library:  # Adds only the manually selected and mapped rows to the workspace.
            self.app.measurement_workspace.import_mapped(selected, settings, source)  # Preserves the user's choices of sheet and settings.
        else:  # Supports the direct-to-chat workflow when the original dialog is used from chat.
            self.app.start_measurement(mode, option, selected, settings, source)  # Runs the requested action without a model call.


def main():  # Opens the window and runs the Tkinter event loop.
    enable_windows_dpi()  # Configures DPI scaling before creating any Tk widgets.
    root = tk.Tk()  # Creates the application's single root window.
    ColorScienceApp(root)  # Builds the interface and connects it to Ollama.
    root.mainloop()  # Processes keyboard, mouse, and reply events.


if __name__ == "__main__":  # Starts the GUI only when this file is run directly.
    main()  # Starts Color Science Agent.
