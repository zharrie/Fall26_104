"""Display a scrollable conversation with selectable text bubbles and inline pictures."""

import sys  # Chooses the standard Copy shortcut for the operating system.
import tkinter as tk  # Provides the native canvas, frames, and context menus.
from tkinter import ttk  # Provides a themed scrollbar.

from PIL import Image, ImageTk  # Fits chart and PDF images to the visible conversation.


PALETTES = {  # Keeps the question and answer styles distinct.
    "assistant": ("#EEE7FF", "#21194F", "#DED2F8"),  # Uses a lavender surface and dark readable text for replies.
    "user": ("#6F35D3", "#FFFFFF", "#6F35D3"),  # Uses a purple surface and white text for questions.
}  # Ends the role colors.


class MessageBubble(tk.Canvas):  # Draws one rounded conversation bubble with selectable text.
    def __init__(self, parent, role, text, font, width):  # Sets the shape, text style, and wrapping width.
        super().__init__(parent, bg=parent.cget("bg"), bd=0, highlightthickness=0, cursor="xterm", takefocus=True)  # Fits into the chat without a widget border.
        fill, ink, border = PALETTES[role]  # Retrieves the colors for the message role.
        self.role = role  # Keeps the tail pointing toward the correct side.
        self.wrap_width = 0  # Forces an initial measurement of the text.
        self.tail = self.create_polygon(0, 0, 0, 0, fill=fill, outline=border)  # Creates the tail behind the bubble body.
        self.surface = self.create_polygon(0, 0, 0, 0, fill=fill, outline=border, smooth=True, splinesteps=18)  # Creates a smooth rounded surface.
        self.text_item = self.create_text(0, 0, text=text, font=font, fill=ink, anchor="nw", justify="left")  # Wraps text with Tk's native font metrics.
        self.copy_menu = tk.Menu(self, tearoff=False)  # Provides a mouse-accessible way to copy the entire message.
        self.copy_menu.add_command(label="Copy message", command=lambda: self._copy(whole=True))  # Adds the copy action to the menu.
        self.bind("<Button-3>", self._show_menu)  # Opens the menu from the right mouse button.
        self.bind("<Button-1>", self._start_selection)  # Starts selection at the clicked character.
        self.bind("<B1-Motion>", self._extend_selection)  # Extends selection while dragging across the message.
        self.bind("<Command-c>" if sys.platform == "darwin" else "<Control-c>", self._copy)  # Copies selected text with the platform shortcut.
        self.set_wrap_width(width)  # Measures and draws the initial bubble.

    @property  # Exposes the text without requiring access to canvas item IDs.
    def text(self):  # Returns the complete message text.
        return self.itemcget(self.text_item, "text")  # Reads the text currently visible in the bubble.

    def set_text(self, text):  # Replaces the visible reply text and remeasures the bubble.
        self.itemconfigure(self.text_item, text=text)  # Applies the latest response from the app.
        self._layout()  # Expands the bubble if the reply grew to more lines.

    def set_wrap_width(self, width):  # Reflows the message when its conversation column changes size.
        if width != self.wrap_width:  # Avoids layout work when only the window height changed.
            self.wrap_width = width  # Stores the available text width.
            self.itemconfigure(self.text_item, width=width)  # Wraps the text before measuring its new height.
            self._layout()  # Fits the bubble to the rewrapped message.

    def _layout(self):  # Sizes and positions the padded body, tail, and text.
        points_left = self.role == "assistant"  # Matches the reply's tail to the avatar and the question's tail to the right.
        left = 9 if points_left else 2  # Leaves space to the left when that is the tail side.
        top, pad_x, pad_y = 2, 16, 11  # Sets the bubble's edge and content padding.
        self.coords(self.text_item, left + pad_x, top + pad_y)  # Aligns the text inside the rounded body.
        x1, y1, x2, y2 = self.bbox(self.text_item)  # Uses the real Tk font extents for one or several lines.
        right = left + max(43, x2 - x1 + 2 * pad_x)  # Makes a short reply compact while leaving room for its text.
        bottom = top + max(41, y2 - y1 + 2 * pad_y)  # Gives a one-line bubble room for its rounded corners.
        radius = 17  # Sets the corner radius of the body.
        self.coords(  # Traces the rounded rectangle around the text.
            self.surface, left + radius, top, right - radius, top, right, top,  # Traces the top edge and turn.
            right, top + radius, right, bottom - radius, right, bottom,  # Traces the right edge and turn.
            right - radius, bottom, left + radius, bottom, left, bottom,  # Traces the bottom edge and turn.
            left, bottom - radius, left, top + radius, left, top,  # Returns along the left edge.
        )  # Keeps the surface behind the text item.
        edge = left if points_left else right  # Attaches the tail to the correct edge of the body.
        direction = -1 if points_left else 1  # Points the tail out toward the message's author.
        self.coords(self.tail, edge - 6 * direction, top + 13, edge + 7 * direction, top + 19, edge - 5 * direction, top + 27)  # Joins the tail and body without covering the text.
        self.configure(width=right + (2 if points_left else 9), height=bottom + 2)  # Requests only the size occupied by this bubble.

    def _start_selection(self, event):  # Focuses the bubble and sets the selection anchor for dragging.
        self.focus_set()  # Routes the Copy shortcut to this message.
        self.select_clear()  # Removes an older selection in this canvas.
        self.select_from(self.text_item, f"@{event.x},{event.y}")  # Anchors selection at the nearest character.

    def _extend_selection(self, event):  # Selects the text between the anchor and the current pointer.
        self.select_to(self.text_item, f"@{event.x},{event.y}")  # Highlights the selected character range.

    def _copy(self, event=None, whole=False):  # Copies selected text or the whole message to the clipboard.
        text = self.text  # Uses the full message when there is no selection.
        if not whole and self.select_item() == self.text_item:  # Checks whether the user selected part of this message.
            first = self.index(self.text_item, "sel.first")  # Reads the first selected character.
            last = self.index(self.text_item, "sel.last")  # Reads the last selected character.
            text = text[first:last + 1]  # Copies just the highlighted text.
        self.clipboard_clear()  # Replaces the previous clipboard contents.
        self.clipboard_append(text)  # Places the readable text on the system clipboard.
        return "break"  # Stops other clipboard bindings for this keypress.

    def _show_menu(self, event):  # Shows the copy action next to the selected message.
        self.copy_menu.tk_popup(event.x_root, event.y_root)  # Positions the menu at the click location.
        self.copy_menu.grab_release()  # Releases the temporary menu grab after closing it.


class ChatView(tk.Frame):  # Arranges chat bubbles and images in a single scrolling conversation.
    def __init__(self, parent, font, avatar, background):  # Builds the viewport and its native scrollbar.
        super().__init__(parent, bg=background)  # Shares the conversation's background color.
        self.font, self.avatar = font, avatar  # Reuses the app font and assistant's robot image.
        self.bubbles = []  # Tracks messages for reflow when the chat width changes.
        self.images = []  # Keeps source pictures and their display widgets together.
        self._bottom_job = None  # Coalesces requests to follow the latest reply.
        self.viewport = tk.Canvas(self, bg=background, highlightthickness=0, bd=0, width=1, height=1, yscrollincrement=26, takefocus=True)  # Assigns the available space to the scrollable view.
        bar = ttk.Scrollbar(self, orient="vertical", command=self._scrollbar, style="ColorAgent.Vertical.TScrollbar")  # Keeps the scrollbar synchronized with manual scroll actions.
        self.viewport.configure(yscrollcommand=bar.set)  # Displays the current portion of the transcript.
        bar.pack(side="right", fill="y")  # Reserves space beside the transcript.
        self.viewport.pack(side="left", fill="both", expand=True)  # Gives the rest of the space to the conversation.
        self.content = tk.Frame(self.viewport, bg=background)  # Contains the rows displayed inside the viewport.
        self.content_item = self.viewport.create_window(0, 0, window=self.content, anchor="nw")  # Anchors the conversation at its top-left corner.
        self.content.bind("<Configure>", self._content_changed)  # Updates the range of the scrollbar when rows grow or shrink.
        self.viewport.bind("<Configure>", self._resize)  # Reflows bubbles and images when the viewport resizes.
        self._bind_scroll(self.viewport, self.content)  # Allows scrolling over the chat background.

    def _following(self):  # Checks whether the user is currently at the bottom of the conversation.
        return self._bottom_job is not None or self.viewport.yview()[1] >= 0.999  # Includes a scheduled follow in the check.

    def _content_changed(self, event=None):  # Keeps the scroll range in sync with the real height of the transcript.
        bounds = self.viewport.bbox(self.content_item)  # Measures the frame containing the current rows.
        if bounds:  # Skips the update until the embedded frame exists.
            self.viewport.configure(scrollregion=bounds)  # Exposes the updated viewport bounds to the scrollbar.

    def scroll_to_bottom(self):  # Follows the newest message once Tk completes its next layout pass.
        if self._bottom_job is None:  # Collapses repeated updates into a single callback.
            self._bottom_job = self.after_idle(self._show_bottom)  # Defers scrolling until the size of the new row is known.

    def _show_bottom(self):  # Displays the end of the transcript after pending geometry changes.
        self.update_idletasks()  # Lets the embedded frame settle before using its height.
        self._bottom_job = None  # Allows a future reply to schedule another scroll.
        self._content_changed()  # Reads the current bounds before scrolling.
        self.viewport.yview_moveto(1)  # Shows the end of the most recent response or image.

    def _cancel_follow(self):  # Preserves the reader's position when they scroll manually.
        if self._bottom_job is not None:  # Checks whether a follow callback is queued.
            self.after_cancel(self._bottom_job)  # Stops the pending scroll to the bottom.
            self._bottom_job = None  # Clears the callback handle.

    def _scrollbar(self, *args):  # Responds to scrollbar clicks and dragging.
        self._cancel_follow()  # Gives priority to the manually chosen scroll position.
        self.viewport.yview(*args)  # Applies the native scrollbar command to the canvas.

    def _bind_scroll(self, *widgets):  # Makes wheel scrolling work above the viewport, messages, and images.
        for widget in widgets:  # Binds the events on every visible chat surface.
            widget.bind("<MouseWheel>", self._wheel)  # Handles wheel and trackpad events on Windows and macOS.
            widget.bind("<Button-4>", self._wheel)  # Handles the X11 wheel-up event.
            widget.bind("<Button-5>", self._wheel)  # Handles the X11 wheel-down event.
            widget.bind("<Prior>", lambda event: self._scrollbar("scroll", -1, "pages"))  # Supports Page Up when a bubble or the viewport is focused.
            widget.bind("<Next>", lambda event: self._scrollbar("scroll", 1, "pages"))  # Supports Page Down without editing the transcript.

    def _wheel(self, event):  # Translates platform-specific wheel events into canvas scrolling.
        if event.num in (4, 5):  # Reads a wheel button on X11.
            steps = -1 if event.num == 4 else 1  # Sets the wheel direction.
        elif event.delta:  # Reads the signed wheel delta on Windows or macOS.
            steps = (-1 if event.delta > 0 else 1) * max(1, abs(event.delta) // 120)  # Keeps small trackpad movements responsive.
        else:  # Ignores a zero-length wheel event.
            return "break"  # Keeps the scroll position unchanged.
        self._scrollbar("scroll", steps, "units")  # Moves the transcript in native scroll units.
        return "break"  # Prevents the wheel event from scrolling another control.

    def _text_width(self):  # Chooses a readable line length based on the current viewport.
        width = self.viewport.winfo_width()  # Reads the horizontal space after the scrollbar is allocated.
        return min(635, max(100, min(int(width * 0.77), width - 110)))  # Reserves room for the avatar, row spacing, and bubble padding.

    def _resize(self, event):  # Resizes every chat element to fit the actual viewport.
        following = self._following()  # Remembers whether to keep the newest message visible.
        self.viewport.itemconfigure(self.content_item, width=event.width)  # Keeps rows exactly as wide as the visible conversation.
        width = self._text_width()  # Computes the line-length limit in the resized viewport.
        for bubble in self.bubbles:  # Reflows each message independently.
            bubble.set_wrap_width(width)  # Preserves its text while recalculating the shape.
        for original, label in self.images:  # Refits the charts, patches, and PDF pages.
            self._fit_image(original, label)  # Updates the existing image widget.
        if following:  # Keeps the conversation at the bottom during resize when appropriate.
            self.scroll_to_bottom()  # Uses the new layout before showing the newest row.

    def add_message(self, role, text):  # Inserts a question or reply and returns the bubble for future updates.
        following = self._following()  # Checks whether the reader is at the end of the transcript.
        row = tk.Frame(self.content, bg=self.cget("bg"))  # Creates a full-width message row.
        row.pack(fill="x", padx=14, pady=6)  # Leaves clear spacing between conversation turns.
        if role == "assistant":  # Shows the avatar only beside assistant replies.
            avatar = tk.Label(row, image=self.avatar, bg=self.cget("bg"), bd=0, highlightthickness=0)  # Uses the original robot artwork.
            avatar.pack(side="left", anchor="n", pady=5, padx=(0, 4))  # Aligns the avatar with the top of the bubble.
            self._bind_scroll(avatar)  # Keeps scrolling available above the avatar.
        bubble = MessageBubble(row, role, text, self.font, self._text_width())  # Draws the message with its role's fill and tail.
        bubble.pack(side="left" if role == "assistant" else "right", anchor="n")  # Places replies on the left and questions on the right.
        self.bubbles.append(bubble)  # Registers the bubble for later reflow.
        self._bind_scroll(row, bubble)  # Keeps wheel and page scrolling working over the text.
        if following:  # Follows a new message only if the user was already at the bottom.
            self.scroll_to_bottom()  # Waits for the row to settle before scrolling.
        return bubble  # Lets streamed replies update the same widget.

    def update_message(self, bubble, text):  # Updates one reply while preserving the reader's scroll behavior.
        following = self._following()  # Checks whether the transcript is following the reply.
        bubble.set_text(text)  # Reuses the existing bubble instead of inserting another message.
        if following:  # Leaves older messages in view when the user scrolls back.
            self.scroll_to_bottom()  # Shows new lines after the answer grows.

    def add_image(self, original, *, preview=False, title=None, on_open=None):  # Inserts a chart, color swatch, or PDF image inside the conversation.
        following = self._following()  # Checks whether to follow the new visual.
        row = tk.Frame(self.content, bg=self.cget("bg"))  # Gives the visual its own row below the reply.
        row.pack(fill="x", padx=(57, 14), pady=(1, 13))  # Aligns the visual under the assistant's bubble.
        parent = row  # Ordinary images keep the existing borderless presentation.
        if preview:  # Measurement charts use a compact card instead of filling most of the transcript.
            parent = tk.Frame(row, bg="#FFFFFF", highlightbackground="#DED2F8", highlightthickness=1, padx=8, pady=6)  # Gives the preview a light boundary without changing the chat shell.
            parent.pack(side="left", anchor="w")  # Keeps the preview aligned with assistant content.
            header = tk.Frame(parent, bg="#FFFFFF")  # Holds the chart name and optional expand action.
            header.pack(fill="x", pady=(0, 4))  # Keeps the title close to its preview.
            tk.Label(header, text=title or "Chart preview", bg="#FFFFFF", fg="#21194F", font=self.font, anchor="w").pack(side="left", fill="x", expand=True)  # Identifies which plot was sent from Measurements.
            if on_open is not None:  # Provides a clear alternative to clicking the image itself.
                ttk.Button(header, text="View larger", command=on_open).pack(side="right", padx=(8, 0))  # Opens the full-resolution chart in a separate window.
        label = tk.Label(parent, bg="#FFFFFF" if preview else self.cget("bg"), bd=0, highlightthickness=0, cursor="hand2" if on_open else "")  # Displays a scaled copy without changing the image pixels.
        label.pack(side="left" if not preview else "top", anchor="w")  # Keeps ordinary images and preview cards aligned.
        label.preview = bool(preview)  # Lets resize logic preserve the compact preview dimensions.
        if on_open is not None:  # Makes the image itself an expand target.
            label.bind("<Button-1>", lambda event: on_open())  # Opens the same large chart as the View larger button.
        self.images.append((original, label))  # Retains the original for later resizes.
        self._fit_image(original, label)  # Produces the on-screen copy for this layout.
        self._bind_scroll(row, parent, label)  # Lets the reader scroll while the pointer is above a chart or picture.
        if following:  # Preserves the user's position when reading a previous message.
            self.scroll_to_bottom()  # Brings the new visual into view when following the chat.

    def _fit_image(self, original, label):  # Fits the image to the conversation without distorting its proportions.
        preview = getattr(label, "preview", False)  # Uses smaller limits only for measurement chart previews.
        width = min(650 if preview else 620, max(32, self.viewport.winfo_width() - (93 if preview else 75)))  # Fits charts within the row and preview card padding.
        height = min(410 if preview else 480, max(180 if preview else 100, self.viewport.winfo_height() - 85))  # Gives chart previews room for readable axes and legends.
        fit = (width, height)  # Identifies the size used to create this image copy.
        if getattr(label, "fit", None) == fit:  # Avoids scaling the same image again for an unchanged viewport.
            return  # Keeps the photo already attached to the label.
        resized = original.copy()  # Preserves the original so it can grow again later.
        resized.thumbnail(fit, Image.Resampling.LANCZOS)  # Scales the copy down while preserving aspect ratio.
        label.photo = ImageTk.PhotoImage(resized, master=self)  # Retains the Tk image for as long as the label is displayed.
        label.fit = fit  # Remembers the size limits used for this copy.
        label.configure(image=label.photo)  # Updates the visible image in place.

    def clear(self):  # Removes the conversation's messages and visuals for a new session.
        self._cancel_follow()  # Cancels a scroll scheduled for the old conversation.
        for row in self.content.winfo_children():  # Visits messages and visual rows in the transcript.
            row.destroy()  # Removes the row and all of its widgets.
        self.bubbles.clear()  # Drops references to the removed bubble widgets.
        self.images.clear()  # Releases original images from the previous session.
        self.viewport.yview_moveto(0)  # Returns the new session to the top of the transcript.

    def destroy(self):  # Cancels scheduled work before the view is destroyed.
        self._cancel_follow()  # Removes any pending scroll callback.
        super().destroy()  # Closes the viewport and its child widgets.
