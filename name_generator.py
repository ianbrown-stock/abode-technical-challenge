"""
Target Name Generator
Generates names from user prompts. Can use LLM or deterministic approaches.
"""

import os
import random
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class NameGenerator:
    """Generates target names from prompts"""
    
    def __init__(self):
        """Initialize the generator"""
        self.client = None
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            try:
                self.client = OpenAI(api_key=api_key)
            except Exception:
                pass  # Fall back to deterministic generator
    
    def generate(self, prompt: str) -> str:
        """
        Generate a target name from a prompt.
        
        Args:
            prompt: User-provided prompt describing the desired name
            
        Returns:
            A single target name string
        """
        # Try LLM first if available
        if self.client:
            try:
                return self._generate_with_llm(prompt)
            except Exception:
                pass  # Fall back to deterministic
        
        # Fallback to deterministic generator
        return self._generate_deterministic(prompt)
    
    def _generate_with_llm(self, prompt: str) -> str:
        """Generate name using OpenAI API"""
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a name generator. Generate exactly one name based on the user's prompt. Return only the name, nothing else."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=50
        )
        
        name = response.choices[0].message.content.strip()
        # Clean up the response (remove quotes, extra text)
        name = re.sub(r'^["\']|["\']$', '', name)
        name = name.split('\n')[0].strip()
        return name
    
    def _generate_deterministic(self, prompt: str) -> str:
        """Deterministic fallback generator"""
        prompt_lower = prompt.lower()
        
        # Check for Arabic names with Al and ibn
        if 'arabic' in prompt_lower and 'al' in prompt_lower and 'ibn' in prompt_lower:
            arabic_first = ['Omar', 'Ahmed', 'Mohammed', 'Abdul', 'Yusuf', 'Ali', 'Hassan']
            arabic_last = ['Al Fayed', 'Al Rashid', 'Al Qasim', 'Al Saud', 'Al Khattab']
            ibn_names = ['ibn Saleh', 'ibn Omar', 'ibn Abdullah']
            
            first = random.choice(arabic_first)
            last = random.choice(arabic_last)
            ibn = random.choice(ibn_names)
            
            # Limit to 5 words as per example
            return f"{first} {last} {ibn}"
        
        # Check for other patterns
        if 'slavic' in prompt_lower or 'russian' in prompt_lower:
            slavic_first = ['Ivan', 'Mikhail', 'Alexander', 'Aleksandr', 'Petr']
            slavic_last = ['Petrov', 'Ivanov', 'Sidorov', 'Petrof']
            return f"{random.choice(slavic_first)} {random.choice(slavic_last)}"
        
        if 'irish' in prompt_lower or "o'" in prompt_lower:
            irish_first = ['Sean', 'Connor', 'Patrick', 'Michael']
            irish_last = ["O'Brien", "O'Connor", "O'Malley"]
            return f"{random.choice(irish_first)} {random.choice(irish_last)}"
        
        # Default: generate a common name
        first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Jessica']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller']
        return f"{random.choice(first_names)} {random.choice(last_names)}"

