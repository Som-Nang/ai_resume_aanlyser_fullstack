"""
Ollama Integration Module
Manages local LLM interactions via CLI
"""

import subprocess
import json
import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with local Ollama models"""

    def __init__(self, model: str = "llama3", host: str = "localhost:11434"):
        """
        Initialize Ollama client
        
        Args:
            model: Model name (llama3, mistral, etc.)
            host: Ollama host address
        """
        self.model = model
        self.host = host
        self.timeout = 300  # 5 minutes timeout

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate response from Ollama model
        
        Args:
            prompt: User prompt
            system_prompt: System context/instructions
            
        Returns:
            Generated response text
            
        Raises:
            RuntimeError: If Ollama fails or model unavailable
        """
        try:
            # Check if Ollama is running
            self._check_ollama_health()
            
            # Prepare the input
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            # Call Ollama via CLI
            response = self._call_ollama_cli(full_prompt)
            
            return response
            
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            raise RuntimeError(f"Failed to generate response: {str(e)}")

    def _check_ollama_health(self) -> bool:
        """Check if Ollama service is running"""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                timeout=10,
                text=True
            )
            return result.returncode == 0
        except Exception as e:
            raise RuntimeError(f"Ollama service not accessible: {e}")

    def _call_ollama_cli(self, prompt: str) -> str:
        """
        Call Ollama using CLI
        
        Args:
            prompt: Input prompt
            
        Returns:
            Generated response
        """
        try:
            # Use ollama run command with model
            process = subprocess.Popen(
                ["ollama", "run", self.model],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate(
                input=prompt,
                timeout=self.timeout
            )
            
            if process.returncode != 0:
                raise RuntimeError(f"Ollama error: {stderr}")
            
            return stdout.strip()
            
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Ollama request timed out after {self.timeout}s")
        except Exception as e:
            raise RuntimeError(f"CLI execution failed: {e}")

    def is_model_available(self) -> bool:
        """Check if specified model is available locally"""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                timeout=10,
                text=True
            )
            
            return self.model in result.stdout
            
        except Exception as e:
            logger.error(f"Failed to check model availability: {e}")
            return False

    def pull_model(self) -> bool:
        """Download/pull the model"""
        try:
            logger.info(f"Pulling model: {self.model}")
            
            result = subprocess.run(
                ["ollama", "pull", self.model],
                capture_output=True,
                timeout=1800,  # 30 minutes for download
                text=True
            )
            
            if result.returncode == 0:
                logger.info(f"Successfully pulled model: {self.model}")
                return True
            else:
                logger.error(f"Failed to pull model: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Model pull failed: {e}")
            return False
