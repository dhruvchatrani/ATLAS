import re

class HybridRouter:
    """
    Analyzes prompt complexity to route between local and cloud LLMs.
    """
    
    COMPLEX_KEYWORDS = [
        r"analyze", r"summarize", r"relationship", r"graph", 
        r"comparison", r"deep dive", r"strategy", r"blueprint",
        r"multiple files", r"huge", r"large"
    ]

    @staticmethod
    def route(prompt: str) -> str:
        """
        Routes the prompt to 'local' or 'cloud'.
        
        Args:
            prompt: The user input string.
            
        Returns:
            'local' if the task is simple, 'cloud' if it requires deep reasoning.
        """
        prompt = prompt.lower()
        
        if len(prompt) > 300:
            return "cloud"
            
        for kw in HybridRouter.COMPLEX_KEYWORDS:
            if re.search(kw, prompt):
                return "cloud"
                
        return "local"
