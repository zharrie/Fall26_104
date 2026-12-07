"""Sends questions to Ollama and retains the conversation context."""

import errno  # Recognizes connection-refused error codes.
import os  # Checks whether Ollama uses an explicitly configured host.
import re  # Matches whole terms in the question.
import unicodedata  # Allows comparison with or without accents.

from httpx import ConnectError  # Recognizes streaming connection failures from the Ollama transport.
import ollama  # Provides the Python client for Ollama.


SYSTEM_PROMPT = (  # Defines the conversation rules sent with every request.
    "You are Color Science Agent, a friendly local assistant. "  # Defines the assistant's role.
    "The app already displayed your introduction. "  # Tells the model the welcome message is already on screen.
    "Continue the conversation and answer in the user's language. "  # Keeps the reply in the user's language.
    "Use only the supplied local references for technical Color Science answers. "  # Limits technical claims to local references.
    "When RECENT MEASUREMENTS SHOWN IN CHAT is supplied, treat it and any attached images as the charts and values currently visible to the user; answer follow-up requests about them directly instead of asking which chart unless the request is genuinely ambiguous."  # Connects workspace results to later chat questions.
)  # Ends the system message.

NO_REFERENCE = "I could not find that information in the local reference documents."  # Defines the reply for a question the references cannot answer.
CASUAL_PROMPT = (  # Defines the instructions for greetings and general conversation.
    "Respond naturally. Continue the conversation without introducing yourself again.\n"  # Prompts the model to continue the conversation.
    "Do not require a local reference or add a source line.\n\nUSER MESSAGE:\n"  # Marks the start of the user's original message.
)  # Ends the instructions for casual messages.
TECHNICAL_PROMPT = (  # Defines the instructions for color science questions.
    "Use only the local references below for technical claims.\n"  # Restricts which facts the model may use.
    f"If the references do not support the answer, say exactly: {NO_REFERENCE}\n"  # Gives the app a recognizable fallback for unsupported questions.
    "Do not add a source line or invent filenames.\n\nLOCAL REFERENCES:\n"  # Leaves source attribution to the app.
)  # Ends the technical instructions.

TECHNICAL_TERMS = (  # Lists English and Spanish terms for accent-insensitive matching.
    r"color|colores|colours?|sci|sce|specular|especular|delta\s+[elab]|cie|lab|l\*a\*b|"  # Covers optics and color systems.
    r"cielab|xyz|rgb|cmyk|spectr(?:al|um|a)|espectr(?:al|o|os)|spectrophotometers?|"  # Covers spectra and English instrument names.
    r"espectrofotometros?|spectrofotometros?|colorimeters?|colorimetros?|colorimetr\w*|"  # Covers Spanish instrument names and colorimetry.
    "reflectance|reflectancia|transmittance|transmitancia|measurements?|medicion(?:es)?|"  # Covers quantities and types of measurement.
    r"targets?|samples?|muestras?|chromatic\w*|cromatic\w*|illuminants?|iluminantes?|"  # Covers samples, chromaticity, and illuminants.
    r"observers?|observadores?|wavelengths?|longitud(?:es)? de onda|metamer\w*|"  # Covers observers, wavelengths, and metamerism.
    "hue|tono|chroma|croma|lightness|luminosidad|luminance|luminancia|gloss|brillo|"  # Covers visual attributes.
    "whiteness|blancura|yellowness|amarillez|opacity|opacidad|density|densidad|"  # Covers physical and appearance properties.
    "white point|black point|punto blanco|punto negro|d50|d55|d65|d75|de2000|de94|de76|csv|data|datos"  # Covers reference points, formulas, and data formats.
)  # Ends the technical vocabulary pattern.
TECHNICAL_PATTERN = re.compile(rf"(?<!\w)(?:{TECHNICAL_TERMS})(?!\w)")  # Matches acronyms only at word boundaries.


def normalize_text(text):  # Lowercases text, removes accents, and normalizes spacing.
    decomposed = unicodedata.normalize("NFKD", text or "")  # Separates characters from their diacritics.
    letters = "".join(char for char in decomposed if not unicodedata.combining(char))  # Keeps the base characters.
    return " ".join(letters.lower().split())  # Collapses whitespace and converts the text to lowercase.


def ollama_error_message(error):  # Turns refused Ollama connections into steps the user can follow.
    reported = str(error)  # Keeps the original message for other failures.
    refused = isinstance(error, (ConnectionError, ConnectError)) or getattr(error, "errno", None) in {errno.ECONNREFUSED, 10061}  # Covers Python and the HTTP transport.
    refused = refused or getattr(error, "winerror", None) == 10061 or "winerror 10061" in reported.casefold()  # Also recognizes Windows socket errors.
    if refused:  # Explains how to make the configured Ollama service reachable.
        if os.environ.get("OLLAMA_HOST"):  # Uses different instructions for an explicitly configured server.
            return "Could not connect to Ollama. Check that the server configured by OLLAMA_HOST is running and reachable, then try again."  # Avoids revealing the endpoint or its credentials.
        return (  # Gives recovery steps for the default local port.
            "Could not connect to Ollama at 127.0.0.1:11434.\n\n"  # Identifies the service used for text replies.
            "On Windows, open Ollama from Start. You can also run ollama serve in a terminal and leave it open.\n"  # Shows how to start the local service.
            "Run ollama list in another terminal to check the connection, then send the question again."  # Verifies availability before retrying from the chat.
        )  # Ends the connection troubleshooting message.
    return f"I could not complete the response.\n\n{reported}"  # Keeps details useful for unrelated errors.


class OllamaChat:  # Streams Ollama replies and keeps a short history.

    def __init__(self, model_name="qwen3-vl:2b-instruct", system_prompt=SYSTEM_PROMPT,  # Configures the model and its instructions.
                 max_history_messages=6, num_ctx=8192):  # Accepts the model and history settings.
        self.model_name = model_name  # Stores the name that identifies the model in Ollama.
        self.system_prompt = system_prompt  # Keeps the initial instructions for new sessions.
        self.max_history_messages = max(2, int(max_history_messages))  # Reserves room for at least one complete turn.
        self.num_ctx = int(num_ctx)  # Sets the context size requested from the model.
        self.new_session()  # Starts with the system instructions and an empty conversation.

    @staticmethod  # Classifies a message without accessing session state.
    def is_casual_message(text):  # Checks whether the message can be answered without technical references.
        return TECHNICAL_PATTERN.search(normalize_text(text)) is None  # Treats a message without technical terms as casual conversation.

    _is_casual_message = is_casual_message  # Preserves the previous method name for existing callers.

    def user_message(self, user_input, extra_context="", images=None):  # Yields reply fragments and saves each completed turn.
        context = (extra_context or "").strip()[:9000]  # Caps the length of the reference text.
        if self.is_casual_message(user_input):  # Chooses instructions for the type of message.
            if context:  # Follow-up wording such as "interpret this" may be casual even though it refers to a visible measurement chart.
                content = (
                    "Respond naturally. Continue the conversation without introducing yourself again.\n"
                    "Use the recent app context below when the user refers to results already shown in Chat. Do not ask which chart when the supplied context identifies it.\n"
                    "Do not add a source line.\n\n"
                    f"RECENT APP CONTEXT:\n{context}\n\nUSER MESSAGE:\n{user_input}"
                )  # Makes the visible workspace result available even when the follow-up contains no technical keyword.
            else:
                content = CASUAL_PROMPT + user_input  # Appends the user's message to the ordinary casual prompt.
        else:  # Supplies local references for a technical question.
            references = context or "[No relevant local reference text was retrieved.]"  # Tells the model when no source text is available.
            content = f"{TECHNICAL_PROMPT}{references}\n\nUSER QUESTION:\n{user_input}"  # Separates the source text from the question.

        user_message = {"role": "user", "content": content}  # Builds the user message in Ollama's format.
        if images:  # Attaches images when the caller provides them.
            user_message["images"] = [str(path) for path in images]  # Converts Path objects to strings.

        stream = ollama.chat(  # Opens a streaming request to Ollama.
            model=self.model_name,  # Selects the configured model.
            messages=[*self.messages, user_message],  # Sends the history and the current message.
            stream=True,  # Requests a response in fragments.
            options={"num_ctx": self.num_ctx},  # Applies the configured context size.
        )  # Keeps the iterator so each fragment can be read as it arrives.
        parts = []  # Collects fragments to reconstruct the complete reply.
        for chunk in stream:  # Reads incoming fragments from the server.
            part = chunk["message"]["content"]  # Extracts the message text from the fragment.
            if part:  # Skips events that contain no text.
                parts.append(part)  # Keeps this fragment for the saved reply.
                yield part  # Sends the fragment to the caller immediately.

        recent = self.messages[1:] + [  # Combines the previous turns with the completed turn.
            {"role": "user", "content": user_input},  # Stores the original question without duplicating the references.
            {"role": "assistant", "content": "".join(parts)},  # Stores the complete reply.
        ]  # Ends the new turn.
        self.messages = [self.messages[0], *recent[-self.max_history_messages:]]  # Keeps the system instructions and the most recent messages.

    def new_session(self):  # Clears the conversation while preserving the model's instructions.
        self.messages = [{"role": "system", "content": self.system_prompt}]  # Resets the history to a single system message.


ollamachat = OllamaChat  # Preserves the alias used by earlier versions.
