import json
import re
from typing import Dict, Any
from llm_manager import LLMManager

class ComplexityAnalyzer:
    """Analyzes algorithm complexity using LLM services"""
    
    def __init__(self):
        self.llm_manager = LLMManager()
    
    def analyze_algorithm(self, algorithm_code: str) -> Dict[str, Any]:
        """
        Analyze the time and space complexity of an algorithm
        Returns structured analysis with TC, SC, and optimal approach
        """
        prompt = self._create_analysis_prompt(algorithm_code)
        
        response = self.llm_manager.generate_response(prompt)
        
        if not response["success"]:
            return {
                "time_complexity": "Unable to analyze",
                "space_complexity": "Unable to analyze",
                "optimal_approach": "Analysis failed",
                "explanation": response["response"],
                "service_used": response["service_used"],
                "success": False
            }
        
        # Parse the LLM response
        analysis = self._parse_llm_response(response["response"])
        analysis["service_used"] = response["service_used"]
        analysis["success"] = True
        
        return analysis
    
    def _create_analysis_prompt(self, algorithm_code: str) -> str:
        """Create a detailed prompt for complexity analysis"""
        return f"""
Analyze the following algorithm code and provide a detailed complexity analysis.

Algorithm Code:
```
{algorithm_code}
```

Please provide your analysis in the following JSON format (return ONLY the JSON, no other text):
{{
    "time_complexity": "O(1)/ O(log n)/ O(n)/ O(n log n)/ O(n²)/ O(n³)/ O(2ⁿ) - just the big O notation, it should be from these 7 only",
    "space_complexity": "O(1)/O(n)... etc - just the big O notation", 
    "explanation": "Detailed explanation of why this complexity, explaining loops, recursion, data structures used",
    "optimal_approach": "Description of the most optimal approach for this problem if the current solution is not optimal that could decrease the time complexity or space complexity, or 'This is already optimal' if it is",
    "complexity_breakdown": {{
        "best_case": "Best case time complexity",
        "average_case": "Average case time complexity", 
        "worst_case": "Worst case time complexity"
    }}
}}

Focus on:
1. Identifying loops, recursive calls, and nested operations
2. Memory usage including auxiliary space
3. Whether the current approach is optimal
4. Suggesting better approaches if they exist
"""
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response and extract complexity information"""
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed = json.loads(json_str)
                
                # Ensure all required fields are present
                result = {
                    "time_complexity": parsed.get("time_complexity", "Unknown"),
                    "space_complexity": parsed.get("space_complexity", "Unknown"),
                    "explanation": parsed.get("explanation", "No explanation provided"),
                    "optimal_approach": parsed.get("optimal_approach", "Unable to determine"),
                    "complexity_breakdown": parsed.get("complexity_breakdown", {
                        "best_case": "Unknown",
                        "average_case": "Unknown",
                        "worst_case": "Unknown"
                    })
                }
                return result
            else:
                # Fallback: try to extract complexity from text
                return self._extract_from_text(response)
                
        except json.JSONDecodeError:
            # Fallback parsing if JSON is malformed
            return self._extract_from_text(response)
    
    def _extract_from_text(self, response: str) -> Dict[str, Any]:
        """Fallback method to extract complexity from plain text response"""
        # Look for common complexity patterns
        time_complexity = self._extract_complexity(response, "time")
        space_complexity = self._extract_complexity(response, "space")
        
        return {
            "time_complexity": time_complexity or "Unable to determine",
            "space_complexity": space_complexity or "Unable to determine", 
            "explanation": response,
            "optimal_approach": "Please analyze manually",
            "complexity_breakdown": {
                "best_case": "Unknown",
                "average_case": "Unknown",
                "worst_case": "Unknown"
            }
        }
    
    def _extract_complexity(self, text: str, complexity_type: str) -> str:
        """Extract complexity notation from text"""
        # Common complexity patterns
        patterns = [
            r'O\([^)]+\)',  # O(n), O(log n), etc.
            r'Θ\([^)]+\)',  # Theta notation
            r'Ω\([^)]+\)'   # Omega notation
        ]
        
        # Look for patterns near the complexity type
        text_lower = text.lower()
        type_pos = text_lower.find(complexity_type)
        
        if type_pos != -1:
            # Search in a window around the complexity type mention
            start = max(0, type_pos - 50)
            end = min(len(text), type_pos + 100)
            window = text[start:end]
            
            for pattern in patterns:
                matches = re.findall(pattern, window)
                if matches:
                    return matches[0]
        
        # Global search as fallback
        for pattern in patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        
        return None

class ComplexityVisualizer:
    """Creates complexity visualizations"""
    
    @staticmethod
    def get_complexity_functions():
        """Return common complexity functions for visualization"""
        return {
            "O(1)": {"name": "Constant", "color": "green"},
            "O(log n)": {"name": "Logarithmic", "color": "blue"},  
            "O(n)": {"name": "Linear", "color": "orange"},
            "O(n log n)": {"name": "Linearithmic", "color": "purple"},
            "O(n²)": {"name": "Quadratic", "color": "red"},
            "O(n³)": {"name": "Cubic", "color": "darkred"},
            "O(2ⁿ)": {"name": "Exponential", "color": "black"}
        }
    
    @staticmethod
    def normalize_complexity(complexity_str: str) -> str:
        """Normalize complexity string to match visualization keys"""
        if not complexity_str:
            return "O(n)"
            
        complexity_str = complexity_str.strip()
        
        # Common mappings
        mappings = {
            "O(1)": "O(1)",
            "O(logn)": "O(log n)",
            "O(log(n))": "O(log n)", 
            "O(n)": "O(n)",
            "O(nlogn)": "O(n log n)",
            "O(n*logn)": "O(n log n)",
            "O(n^2)": "O(n²)",
            "O(n*n)": "O(n²)",
            "O(n**2)": "O(n²)",
            "O(n^3)": "O(n³)",
            "O(2^n)": "O(2ⁿ)",
            "O(2**n)": "O(2ⁿ)"
        }
        
        # Remove spaces for comparison
        no_space = complexity_str.replace(" ", "")
        for key, value in mappings.items():
            if no_space.lower() == key.lower().replace(" ", ""):
                return value
        
        # Default fallback
        return complexity_str if complexity_str.startswith("O(") else "O(n)"

# Standalone function for easy import
def normalize_complexity(complexity_str: str) -> str:
    """Standalone wrapper for complexity normalization"""
    return ComplexityVisualizer.normalize_complexity(complexity_str)