import yaml
import os
import folder_paths as comfy_paths
from typing import List, Dict, Optional, Union, Any


DEFAULT_DATASTORE_FILE = os.path.join(comfy_paths.get_user_directory(), 'default', 'comfyui-promptstore','promptstore.yaml')

class YamlDatastore:
    """
    A YAML-based datastore for managing prompt categories and prompts.

    Data structure:
    {
        'categories': ['category1', 'category2', ...],
        'category1': {
            'prompt_title1': 'prompt content 1',
            'prompt_title2': 'prompt content 2',
            ...
        },
        'category2': {
            'prompt_title3': 'prompt content 3',
            ...
        },
        ...
    }
    """
    
    _instance = None

    def __init__(self, yaml_file: str):
        """
        Initialize the datastore with a YAML file.
        Note: Use get_instance() method for singleton access.

        Args:
            yaml_file: Path to the YAML file to use for storage
        """
        self.yaml_file = yaml_file
        self.data: Dict[str, Any] = {}
        self._load_data()

    @staticmethod
    def get_instance(yaml_file: Optional[str] = None) -> 'YamlDatastore':
        """
        Get the singleton instance of YamlDatastore.
        Simple singleton pattern - all threads will get the same instance.

        Args:
            yaml_file: Path to the YAML file (only used for first initialization).
                      Defaults to 'promptstore.yaml' if not provided.

        Returns:
            The singleton instance of YamlDatastore
        """
        if YamlDatastore._instance is None:
            if yaml_file is None:
                yaml_file = DEFAULT_DATASTORE_FILE
            YamlDatastore._instance = YamlDatastore(yaml_file)
        return YamlDatastore._instance

    def _load_data(self) -> None:
        """Load data from the YAML file into memory."""
        if os.path.exists(self.yaml_file):
            try:
                with open(self.yaml_file, "r", encoding="utf-8") as file:
                    self.data = yaml.safe_load(file) or {}
            except yaml.YAMLError as e:
                print(f"Error loading YAML file: {e}")
                self.data = {}
        else:
            # Create default data structure with default categories
            default_categories = ["Style", "Subjects", "Environment", "Framing"]
            self.data = {
                "categories": default_categories
            }
            # Initialize empty dictionaries for each default category
            for category in default_categories:
                self.data[category] = {}
            # Save the default structure to file
            self._save_data()

        # Ensure categories key exists (for backward compatibility)
        if "categories" not in self.data:
            self.data["categories"] = []
        
        # Migrate old list-based structure to new dict-based structure
        self._migrate_old_structure()

    def _save_data(self) -> None:
        """Save the in-memory data to the YAML file."""
        try:
            # Create directory if it doesn't exist
            yaml_dir = os.path.dirname(self.yaml_file)
            if yaml_dir:  # Only create directory if there's a directory part
                os.makedirs(yaml_dir, exist_ok=True)

            with open(self.yaml_file, "w", encoding="utf-8") as file:
                yaml.dump(self.data, file, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            print(f"Error saving YAML file: {e}")

    def get_categories(self) -> List[str]:
        """
        Get the list of all categories.

        Returns:
            List of category names
        """
        return self.data.get("categories", []).copy()

    def get_prompt_titles(self, category: str) -> List[str]:
        """
        Get all prompt titles for a given category.

        Args:
            category: The category name

        Returns:
            List of prompt titles for the category, empty list if category doesn't exist
        """
        if category not in self.data.get("categories", []):
            return []
        category_data = self.data.get(category, {})
        if isinstance(category_data, dict):
            return list(category_data.keys())
        return []

    def get_prompt(self, category: str, title: str) -> Optional[str]:
        """
        Get a specific prompt by category and title.

        Args:
            category: The category name
            title: The prompt title

        Returns:
            The prompt content, or None if not found
        """
        if category not in self.data.get("categories", []):
            return None
        category_data = self.data.get(category, {})
        if isinstance(category_data, dict):
            return category_data.get(title)
        return None

    def get_prompts(self, category: str) -> List[str]:
        """
        Get all prompts for a given category (deprecated - use get_prompt_titles).

        Args:
            category: The category name

        Returns:
            List of prompts for the category, empty list if category doesn't exist
        """
        if category not in self.data.get("categories", []):
            return []
        category_data = self.data.get(category, {})
        if isinstance(category_data, dict):
            return list(category_data.values())
        elif isinstance(category_data, list):
            return category_data.copy()
        return []

    def create_category(self, category: str) -> bool:
        """
        Create a new category.

        Args:
            category: The category name to create

        Returns:
            True if category was created, False if it already exists
        """
        if category in self.data.get("categories", []):
            return False

        self.data["categories"].append(category)
        self.data[category] = {}
        self._save_data()
        return True

    def add_prompt(self, category: str, title: str, prompt: str) -> bool:
        """
        Add a prompt to a category with a title.

        Args:
            category: The category name
            title: The prompt title
            prompt: The prompt content

        Returns:
            True if prompt was added, False if category doesn't exist or title already exists
        """
        if category not in self.data.get("categories", []):
            return False

        if category not in self.data:
            self.data[category] = {}

        category_data = self.data[category]
        if isinstance(category_data, list):
            # Migrate old list to dict
            self.data[category] = {}
            category_data = self.data[category]

        if title in category_data:
            return False

        category_data[title] = prompt
        self._save_data()
        return True

    def update_prompt(self, category: str, title: str, new_prompt: str) -> bool:
        """
        Update an existing prompt.

        Args:
            category: The category name
            title: The prompt title
            new_prompt: The new prompt content

        Returns:
            True if prompt was updated, False if category or title doesn't exist
        """
        if category not in self.data.get("categories", []):
            return False

        category_data = self.data.get(category, {})
        if not isinstance(category_data, dict) or title not in category_data:
            return False

        category_data[title] = new_prompt
        self._save_data()
        return True

    def rename_prompt(self, category: str, old_title: str, new_title: str) -> bool:
        """
        Rename a prompt title.

        Args:
            category: The category name
            old_title: The current prompt title
            new_title: The new prompt title

        Returns:
            True if prompt was renamed, False if category/title doesn't exist or new title exists
        """
        if category not in self.data.get("categories", []):
            return False

        category_data = self.data.get(category, {})
        if not isinstance(category_data, dict):
            return False

        if old_title not in category_data or new_title in category_data:
            return False

        # Move the prompt to the new title
        category_data[new_title] = category_data[old_title]
        del category_data[old_title]
        self._save_data()
        return True

    def remove_prompt(self, category: str, title: str) -> bool:
        """
        Remove a prompt from a category by title.

        Args:
            category: The category name
            title: The prompt title to remove

        Returns:
            True if prompt was removed, False if category or title doesn't exist
        """
        if category not in self.data.get("categories", []):
            return False

        category_data = self.data.get(category, {})
        if not isinstance(category_data, dict) or title not in category_data:
            return False

        del category_data[title]
        self._save_data()
        return True

    def remove_category(self, category: str) -> bool:
        """
        Remove a category and all its prompts.

        Args:
            category: The category name to remove

        Returns:
            True if category was removed, False if category doesn't exist
        """
        if category not in self.data.get("categories", []):
            return False

        self.data["categories"].remove(category)
        if category in self.data:
            del self.data[category]
        self._save_data()
        return True

    def category_exists(self, category: str) -> bool:
        """
        Check if a category exists.

        Args:
            category: The category name to check

        Returns:
            True if category exists, False otherwise
        """
        return category in self.data.get("categories", [])

    def prompt_exists(self, category: str, title: str) -> bool:
        """
        Check if a prompt exists in a category by title.

        Args:
            category: The category name
            title: The prompt title to check

        Returns:
            True if prompt exists in the category, False otherwise
        """
        if not category in self.data.get("categories", []):
            return False
        category_data = self.data.get(category, {})
        if isinstance(category_data, dict):
            return title in category_data
        return False

    def get_all_prompt_titles(self) -> List[str]:
        """
        Get all prompt titles across all categories.

        Returns:
            List of all prompt titles
        """
        titles = []
        for category in self.data.get("categories", []):
            category_data = self.data.get(category, {})
            if isinstance(category_data, dict):
                titles.extend(category_data.keys())
        return titles

    def get_all_data(self) -> Dict[str, Any]:
        """
        Get all data from the datastore.

        Returns:
            Dictionary containing all categories and prompts
        """
        return self.data.copy()

    def _migrate_old_structure(self) -> None:
        """Migrate old list-based structure to new dict-based structure."""
        for category in self.data.get("categories", []):
            if category in self.data and isinstance(self.data[category], list):
                # Convert list of prompts to dict with auto-generated titles
                old_prompts = self.data[category]
                new_prompts = {}
                for i, prompt in enumerate(old_prompts, 1):
                    title = f"Prompt {i}"
                    # Ensure unique titles
                    while title in new_prompts:
                        i += 1
                        title = f"Prompt {i}"
                    new_prompts[title] = prompt
                self.data[category] = new_prompts
                self._save_data()
