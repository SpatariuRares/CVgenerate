import json
import logging
from typing import Dict, Any, Optional
try:
    from datapizza.clients.openai_like import OpenAILikeClient
except ImportError:
    OpenAILikeClient = None

from .config import LLM_BASE_URL, LLM_MODEL, LLM_API_KEY, LLM_KEY_IS_PLACEHOLDER
from .prompts import LLM_SYSTEM_PROMPT, LLM_REFINE_TRANSLATION_PROMPT

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LLMRefiner:
    def __init__(self):
        self.client = None
        if not OpenAILikeClient:
            return
        if LLM_KEY_IS_PLACEHOLDER and "localhost" not in LLM_BASE_URL:
            logger.warning(
                f"No API key for {LLM_BASE_URL} - set OPENROUTER_API_KEY. "
                f"Refinement would be rejected and silently fall back to the "
                f"machine translation.")
            return
        try:
            self.client = OpenAILikeClient(
                api_key=LLM_API_KEY,
                base_url=LLM_BASE_URL,
                model=LLM_MODEL,
                system_prompt=LLM_SYSTEM_PROMPT,
            )
            logger.info(f"LLM refiner ready: {LLM_MODEL} via {LLM_BASE_URL}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM Client: {e}")

    def refine_json_translation(self, translation_dict: Dict[str, Any], original_data: Dict[str, Any], lang: str) -> Dict[str, Any]:
        """
        Refines the translation dictionary using the LLM.
        Returns the refined dictionary or the original if failure/unavailable.
        """
        if not self.client:
            logger.info("Datapizza AI client not available. Skipping refinement.")
            return translation_dict

        logger.info(f"Refining translations with LLM ({LLM_MODEL}) for language: {lang}...")
        
        prompt = LLM_REFINE_TRANSLATION_PROMPT.format(
            lang=lang,
            original_data=json.dumps(original_data, ensure_ascii=False, indent=2),
            translation_dict=json.dumps(translation_dict, ensure_ascii=False, indent=2),
        )
        try:
            logger.info(f"Sending prompt to LLM:\n{prompt}")
            
            # User changed this to .invoke previously
            response = self.client.invoke(prompt)
            
            logger.info(f"Received response type: {type(response)}")
            logger.info(f"Received response object: {response}")

            # Safe access to content based on likely response structure
            content = ""
            if hasattr(response, 'choices') and response.choices:
                 content = response.choices[0].message.content.strip()
            # If invoke returns a raw string
            elif isinstance(response, str):
                content = response.strip()
            # If ClientReponse has 'content' attribute which is a list (e.g. List[TextBlock])
            elif hasattr(response, 'content'):
                 if isinstance(response.content, list) and len(response.content) > 0:
                      # Assuming TextBlock structure or similar
                      block = response.content[0]
                      if hasattr(block, 'content'): # TextBlock(content="...")
                           content = block.content.strip()
                      else:
                           content = str(block).strip()
                 else:
                      content = str(response.content).strip()
            elif hasattr(response, 'text'):
                 content = response.text.strip()
            else:
                 # Last resort fallback
                 content = str(response).strip()

            logger.info(f"Raw LLM Content: {content}")
            
            # Simple cleanup if LLM wraps in markdown
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "")
            elif content.startswith("```"):
                content = content.replace("```", "")
                
            return json.loads(content)
            
        except Exception as e:
            logger.warning(f"LLM Refinement failed: {e}")
            logger.info("Falling back to original google translations.")
            return translation_dict


