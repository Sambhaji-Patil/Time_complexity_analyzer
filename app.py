from flask import Flask, render_template, request, flash, redirect, url_for, jsonify
import logging
from complexity_analyzer import ComplexityAnalyzer, ComplexityVisualizer
from llm_manager import LLMManager
from models import AnalysisResult
import json
import traceback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
# Store last generated plot JSON for debugging
LAST_FIGURE_JSON = None

def get_time_complexity_info(complexity: str):
    """Get time complexity description info"""
    descriptions = {
        "O(1)": {
            "description": "Constant time - execution time doesn't change with input size",
            "examples": ["Array access", "Hash table lookup", "Push/pop stack operations"],
            "scalability": "Excellent - always fast regardless of input size",
            "efficiency_score": 10
        },
        "O(log n)": {
            "description": "Logarithmic time - execution time grows logarithmically",
            "examples": ["Binary search", "Balanced tree operations", "Heap operations"],
            "scalability": "Excellent - grows very slowly even for large inputs",
            "efficiency_score": 9
        },
        "O(n)": {
            "description": "Linear time - execution time grows linearly with input",
            "examples": ["Array traversal", "Linear search", "Simple loops"],
            "scalability": "Good - reasonable for most practical input sizes",
            "efficiency_score": 7
        },
        "O(n log n)": {
            "description": "Linearithmic time - common in efficient sorting algorithms",
            "examples": ["Merge sort", "Quick sort (average)", "Heap sort"],
            "scalability": "Good - efficient for most sorting and divide-conquer algorithms",
            "efficiency_score": 6
        },
        "O(n²)": {
            "description": "Quadratic time - execution time grows quadratically",
            "examples": ["Bubble sort", "Selection sort", "Nested loops"],
            "scalability": "Poor - becomes slow for large inputs",
            "efficiency_score": 4
        },
        "O(n³)": {
            "description": "Cubic time - execution time grows with cube of input size",
            "examples": ["Triple nested loops", "Some matrix operations"],
            "scalability": "Very poor - impractical for large inputs",
            "efficiency_score": 2
        },
        "O(2ⁿ)": {
            "description": "Exponential time - execution time doubles with each input increase",
            "examples": ["Recursive Fibonacci", "Brute force combinatorial problems"],
            "scalability": "Terrible - only feasible for very small inputs",
            "efficiency_score": 1
        }
    }
    
    return descriptions.get(complexity, {
        "description": "Unknown complexity class",
        "examples": ["Unknown"],
        "scalability": "Unknown",
        "efficiency_score": 5
    })

def get_space_complexity_info(complexity: str):
    """Get space complexity description info"""
    descriptions = {
        "O(1)": {
            "description": "Constant space - memory usage doesn't change with input size",
            "examples": ["Single variables", "Fixed-size arrays", "In-place algorithms"],
            "scalability": "Excellent - memory usage stays constant",
            "efficiency_score": 10
        },
        "O(log n)": {
            "description": "Logarithmic space - memory usage grows logarithmically",
            "examples": ["Recursion stack in binary search", "Balanced tree height", "Divide-and-conquer recursion"],
            "scalability": "Excellent - very efficient memory usage",
            "efficiency_score": 9
        },
        "O(n)": {
            "description": "Linear space - memory usage grows linearly with input",
            "examples": ["Copying arrays", "Hash tables", "Additional data structures"],
            "scalability": "Good - reasonable memory usage for most cases",
            "efficiency_score": 7
        },
        "O(n log n)": {
            "description": "Linearithmic space - memory for divide-and-conquer algorithms",
            "examples": ["Merge sort additional arrays", "Recursive call stacks"],
            "scalability": "Good - acceptable for most sorting algorithms",
            "efficiency_score": 6
        },
        "O(n²)": {
            "description": "Quadratic space - memory usage grows quadratically",
            "examples": ["2D matrices", "Nested data structures", "Dynamic programming tables"],
            "scalability": "Poor - high memory consumption for large inputs",
            "efficiency_score": 4
        },
        "O(n³)": {
            "description": "Cubic space - memory usage grows with cube of input size",
            "examples": ["3D matrices", "Complex nested structures"],
            "scalability": "Very poor - impractical memory usage for large inputs",
            "efficiency_score": 2
        },
        "O(2ⁿ)": {
            "description": "Exponential space - memory usage doubles with each input increase",
            "examples": ["Storing all subsets", "Complete decision trees"],
            "scalability": "Terrible - only feasible for very small inputs",
            "efficiency_score": 1
        }
    }
    
    return descriptions.get(complexity, {
        "description": "Unknown space complexity class",
        "examples": ["Unknown"],
        "scalability": "Unknown",
        "efficiency_score": 5
    })

# Initialize components
try:
    complexity_analyzer = ComplexityAnalyzer()
    logger.info("ComplexityAnalyzer initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize ComplexityAnalyzer: {e}")
    complexity_analyzer = None

try:
    complexity_visualizer = ComplexityVisualizer()
    logger.info("ComplexityVisualizer initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize ComplexityVisualizer: {e}")
    complexity_visualizer = None

@app.route('/')
def index():
    """Home page with algorithm input form"""
    try:
        # Get available LLM services for display
        available_services = []
        if complexity_analyzer and complexity_analyzer.llm_manager:
            available_services = complexity_analyzer.llm_manager.get_available_services()
        
        return render_template('index.html', available_services=available_services)
    except Exception as e:
        logger.error(f"Error rendering home page: {e}")
        flash('An error occurred loading the page. Please try again.', 'error')
        return render_template('index.html', available_services=[])

@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze algorithm complexity"""
    try:
        # Get form data directly without validation
        algorithm_code = request.form.get('algorithm_code', '') or request.form.get('code', '')
        algorithm_type = request.form.get('algorithm_type', 'general')
        include_optimization = bool(request.form.get('include_optimization'))
        show_graph = bool(request.form.get('show_graph', True))  # Default to True
        
        # Basic validation
        if not algorithm_code or not algorithm_code.strip():
            flash('Please provide algorithm code to analyze.', 'error')
            return redirect(url_for('index'))
        
        # Check if components are available
        if not complexity_analyzer:
            flash('Analysis service is currently unavailable. Please check your API configuration.', 'error')
            return redirect(url_for('index'))
        
        logger.info(f"Analyzing algorithm of type: {algorithm_type}")
        
        # Perform complexity analysis
        raw_analysis = complexity_analyzer.analyze_algorithm(algorithm_code)

        # Validate via Pydantic (best-effort) and normalize field names
        try:
            analysis_model = AnalysisResult(
                success=raw_analysis.get('success', False),
                service_used=raw_analysis.get('service_used'),
                time_complexity=raw_analysis.get('time_complexity', 'O(n)'),
                space_complexity=raw_analysis.get('space_complexity', 'O(1)'),
                explanation=raw_analysis.get('explanation', ''),
                optimal_approach=raw_analysis.get('optimal_approach', ''),
                complexity_breakdown=raw_analysis.get('complexity_breakdown')
            )
            analysis = analysis_model.model_dump()
        except Exception as ve:
            logging.warning(f"Analysis result validation failed: {ve}. Proceeding with raw analysis dict.")
            analysis = raw_analysis
        
        if not analysis['success']:
            flash(f'Analysis failed: {analysis["explanation"]}', 'error')
            return redirect(url_for('index'))
        
        # Normalize complexity strings for plotting
        time_complexity = analysis['time_complexity']
        space_complexity = analysis['space_complexity']
        
        if complexity_visualizer:
            time_complexity = complexity_visualizer.normalize_complexity(time_complexity)
            space_complexity = complexity_visualizer.normalize_complexity(space_complexity)
        
        # Generate complexity plot if requested
        global LAST_FIGURE_JSON

        plot_image = None
        figure_json = None  # Initialize figure_json to avoid undefined variable error
        if show_graph:
            try:
                from complexity_plotter import plot_time_complexity
                plot_image = plot_time_complexity(time_complexity)
                logger.info("Matplotlib plot generated successfully")
            except Exception as e:
                logger.warning(f"Failed to generate plot: {e}")
                flash('Graph generation failed, but analysis is complete.', 'warning')
        
        # Get detailed complexity information
        complexity_info = {
            'time': get_time_complexity_info(time_complexity),
            'space': get_space_complexity_info(space_complexity)
        }
        
        # Log successful analysis
        logger.info(f"Analysis completed successfully using {analysis['service_used']}")
        logger.info(f"Time complexity: {time_complexity}, Space complexity: {space_complexity}")
        
        return render_template('results.html', 
                             analysis=analysis,
                             algorithm_code=algorithm_code,
                             code=algorithm_code,
                             plot_image=plot_image,
                             complexity_info=complexity_info,
                             algorithm_type=algorithm_type)
    
    except Exception as e:
        logger.error(f"Error during analysis: {e}")
        logger.error(traceback.format_exc())
        flash('An unexpected error occurred during analysis. Please try again.', 'error')
        return redirect(url_for('index'))

@app.route('/api/status')
def api_status():
    """API endpoint to check service status"""
    try:
        status = {
            'status': 'healthy',
            'components': {
                'analyzer': complexity_analyzer is not None,
            },
            'available_services': []
        }
        
        if complexity_analyzer and complexity_analyzer.llm_manager:
            status['available_services'] = complexity_analyzer.llm_manager.get_available_services()
        
        return status
    except Exception as e:
        logger.error(f"Error checking status: {e}")
        return {'status': 'error', 'message': str(e)}, 500


@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return render_template('500.html'), 500

@app.context_processor
def inject_global_vars():
    """Inject global variables into templates"""
    return {
        'app_name': 'Algorithm Complexity Analyzer',
        'version': '1.0.0'
    }

if __name__ == '__main__':
    # Check if .env file exists and warn user
    import os
    if not os.path.exists('.env'):
        print("\n" + "="*60)
        print("⚠️  IMPORTANT: API Configuration Required")
        print("="*60)
        print("Please create a .env file with your API keys:")
        print("")
        print("1. Copy .env.example to .env")
        print("2. Add your API keys:")
        print("   - GEMINI_API_KEY=your_gemini_key")
        print("   - GROQ_API_KEY=your_groq_key")
        print("   - OPENAI_API_KEY=your_openai_key")
        print("")
        print("At least one API key is required for the app to work.")
        print("="*60)
        print("")
    
    # Run the Flask application
    app.run(debug=True, host='0.0.0.0', port=5000)