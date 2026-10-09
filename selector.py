from .service.datastore import YamlDatastore
from .text_wrangler import interpolate

prompt_store = YamlDatastore.get_instance()


class PromptSelector:
    CATEGORY = "Prompting"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "optional": {
                "initial_prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "forceInput": True,
                        "tooltip": "An initial prompt to pre-fill the prompt field.",
                    },
                ),
            },
            "required": {
                "category": (
                    ["Select Category"] + prompt_store.get_categories(),
                    {"tooltip": "The category of prompts to select from."},
                ),
                "prompt_title": (
                    ["Select Prompt"] + prompt_store.get_all_prompt_titles(),
                    {"tooltip": "The prompt to use."},
                ),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("Prompt", "Current Prompt")
    FUNCTION = "choose_prompt"

    def choose_prompt(self, category, prompt_title, prompt, initial_prompt=""):
        interpolated_prompt = interpolate(initial_prompt, prompt)
        current_prompt = interpolate("", prompt)
        return [interpolated_prompt, current_prompt]
