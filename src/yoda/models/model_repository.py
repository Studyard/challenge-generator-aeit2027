import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import urllib3

from abc import ABC, abstractmethod
from typing import List, Any

from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo, ModelFamily


class BaseModelRepository(ABC):
    """Abstract base class for a repository of LLM models."""

    @abstractmethod
    def list_models(self) -> List[dict]:
        """List all available models in the repository.

        Returns:
            List[dict]: A list of dictionaries containing model information.
        """
        pass

    @abstractmethod
    def get_agent(self, model_id: str, name: str = "", description: str = "", system_prompt: str = "", **kwargs) -> OpenAIChatCompletionClient:
        """Retrieve an agent by its id.

        Args:
            model_name (str): The name of the model to retrieve.

        Returns:
            OpenAIChatCompletionClient: The model object.
        """

class MaritacaModelRepository(BaseModelRepository):
    BASE_URL = "https://chat.maritaca.ai/api"
    def __init__(self, api_key: str):
        self.api_key = api_key

    def list_models(self) -> List[dict]:
        return [
            {
                "id": "sabiazinho-3",
                "name": "Sabiazinho 3",
                "description": "Sabiazinho 3 is a small language model that can answer questions and help with tasks.",
                "provider": "maritaca",
                "model_info": ModelInfo(
                    family=ModelFamily.UNKNOWN,
                    function_calling=False,
                    json_output=True,
                    vision=False,
                )
            },
            {
                "id": "sabia-3",
                "name": "Sabia 3",
                "description": "Sabia 3 is a language model that can answer questions and help with tasks.",
                "provider": "maritaca",
                "model_info": ModelInfo(
                    family=ModelFamily.UNKNOWN,
                    function_calling=False,
                    json_output=True,
                    vision=False,
                )
            }
        ]

    def get_agent(self, model_id: str, name: str = "", description: str = "", system_prompt: str = "", **kwargs) -> OpenAIChatCompletionClient:
        """Retrieve a model by its id.
        """
        if model_id not in [model["id"] for model in self.list_models()]:
            raise ValueError(f"Model {model_id} not found")
        
        model_info = next(model for model in self.list_models() if model["id"] == model_id)

        client = OpenAIChatCompletionClient(
            name=name or model_info["name"],
            description=description or model_info["description"],
            api_key=self.api_key, 
            base_url=self.BASE_URL,
            model=model_id,
            instructions=system_prompt,
            model_info=model_info["model_info"],
            **kwargs
        )
        return client
    

class LMStudioModelRepository(BaseModelRepository):
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key

    def list_models(self) -> List[dict]:
        session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        models_url = f"{self.base_url}/models"
        try:
            response = session.get(models_url, verify=False)
            response.raise_for_status()
            models = response.json()["data"]
            #Available models: [{'id': 'lmstudio-ai/gemma-2b-it-GGUF/gemma-2b-it-q8_0.gguf', 'object': 'model', 'owned_by': 'organization-owner', 'permission': [{}]}]
            for model in models:
                model["name"] = model["id"].split("/")[-2]
                model["model_info"] = ModelInfo(
                    family=ModelFamily.UNKNOWN, #TODO: improve model family detection
                    function_calling=False,
                    json_output=True,
                    vision=False,
                )
            return models
        
        except requests.exceptions.RequestException as e:
            raise e

    def get_agent(self, model_id: str, name: str = "", description: str = "", system_prompt: str = "", **kwargs) -> OpenAIChatCompletionClient:
        if model_id not in [model["id"] for model in self.list_models()]:
            raise ValueError(f"Model {model_id} not found")
        
        model_info = next(model for model in self.list_models() if model["id"] == model_id)

        client = OpenAIChatCompletionClient(
            name=name or model_info["name"],
            description=description,
            api_key=self.api_key,
            base_url=self.base_url,
            model=model_id,
            instructions=system_prompt,
            model_info=model_info["model_info"],
            **kwargs
        )   
        return client
    



class OllamaModelRepository(BaseModelRepository):
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key

    def list_models(self) -> List[dict]:
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[500, 502, 503, 504]
        )

        # Create session with retry strategy
        self.session = requests.Session()
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # List available models
        response = self.session.get(
            f"{self.base_url}/api/tags",
            verify=False
        )

        response.raise_for_status()
        models = response.json().get('models', [])
        for model in models:
            model["id"] = model["model"]
            model["model_info"] = ModelInfo(
                family=model["details"]["family"],
                function_calling=False,
                json_output=True,
                vision=False,
            )
        return models

    def get_agent(self, model_id: str, name: str = "", description: str = "", system_prompt: str = "", **kwargs) -> OpenAIChatCompletionClient:
        if not any(model_id in model["id"] for model in self.list_models()):
            raise ValueError(f"Model {model_id} not found")
        
        model_info = next(model for model in self.list_models() if model_id in model["id"])

        base_url = f"{self.base_url}/v1" 

        client = OpenAIChatCompletionClient(
            name=name or model_info["name"],
            description=description,
            api_key=self.api_key,
            base_url=base_url,
            model=model_id,
            instructions=system_prompt,
            model_info=model_info["model_info"],
            **kwargs
        )   
        return client
