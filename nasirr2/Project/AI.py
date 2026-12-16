from mlx_lm import generate, load


class AI:
    def __init__(self, model_id="mlx-community/gemma-2-2b-it-4bit"):
        self.model, self.tokenizer = load(model_id)
        self.history = []

    def ai_response(self, prompt: str, dataset: str = "", use_history: bool = True):
        """
        Generates a response using the user prompt, optional dataset, and chat history.

        Args:
            prompt: The current question or command from the user.
            dataset: Context data (e.g., CSV text, JSON, or notes) for the model to reference.
            use_history: Whether to include prior messages from self.history.
        """
        messages = list(self.history) if use_history else []

        if dataset:
            full_user_content = (
                f"Use the following dataset as context to answer the request:\n"
                f"--- DATASET ---\n{dataset}\n--- END DATASET ---\n\n"
                f"User Request: {prompt}"
            )
        else:
            full_user_content = prompt

        messages.append({"role": "user", "content": full_user_content})

        formatted_prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        response = generate(
            self.model,
            self.tokenizer,
            prompt=formatted_prompt,
            max_tokens=512,
            verbose=False
        ).strip()

        if use_history:
            self.history.append({"role": "user", "content": prompt})
            self.history.append({"role": "assistant", "content": response})

        return response