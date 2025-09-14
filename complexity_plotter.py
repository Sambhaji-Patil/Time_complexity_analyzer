# Simple matplotlib plotter for fixed time complexities
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for web apps
import matplotlib.pyplot as plt
import numpy as np
import io
import base64

# Simple matplotlib plotter for fixed time complexities
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for web apps
import matplotlib.pyplot as plt
import numpy as np
import math
import io
import base64

def plot_time_complexity(tc: str) -> str:
    """
    Generate a PNG image showing all complexity curves with the user's TC highlighted
    Returns base64-encoded PNG image data.
    """
    # Define input size range
    N = np.linspace(1, 10, 400)
    plt.style.use("dark_background")
    
    # Define common time complexities
    O_1 = np.ones_like(N)
    O_logN = np.log2(N)
    O_N = N
    O_NlogN = N * np.log2(N)
    O_N2 = N**2
    O_N3 = N**3
    O_2N = 2**N
    O_N_fact = [math.factorial(int(n)) if n < 10 else np.nan for n in N]
    
    # Plot
    plt.figure(figsize=(10, 6))
    
    # Default colors and styles
    default_alpha = 0.6
    highlight_color = 'violet'  # Color for the user's complexity
    highlight_alpha = 1.0
    
    # Plot all curves with conditional highlighting
    curves = [
        (O_1, "O(1)"),
        (O_logN, "O(log N)"),
        (O_N, "O(N)"),
        (O_NlogN, "O(N log N)"),
        (O_N2, "O(N²)"),
        (O_N3, "O(N³)"),
        (O_2N, "O(2^N)"),
        (O_N_fact, "O(N!)")
    ]
    
    for y_values, label in curves:
        # Check if this curve matches the user's time complexity
        is_highlighted = (
            (tc == "O(1)" and label == "O(1)") or
            (tc == "O(log n)" and label == "O(log N)") or
            (tc == "O(n)" and label == "O(N)") or
            (tc == "O(n log n)" and label == "O(N log N)") or
            (tc == "O(n²)" and label == "O(N²)") or
            (tc == "O(n³)" and label == "O(N³)") or
            (tc == "O(2ⁿ)" and label == "O(2^N)") or
            (tc == "O(n!)" and label == "O(N!)")
        )
        
        if is_highlighted:
            plt.plot(N, y_values, label=f"{label} ← Your Algorithm", 
                    linewidth=5, color=highlight_color, alpha=highlight_alpha)
        else:
            plt.plot(N, y_values, label=label, 
                    linewidth=2, alpha=default_alpha)
    
    plt.ylim(0, 50)  # limit y for readability
    plt.title("Algorithm Time Complexity Comparison", fontsize=14, fontweight='bold')
    plt.xlabel("Input Size (N)")
    plt.ylabel("Operations (relative growth)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Save to base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', dpi=100)
    plt.close()
    buf.seek(0)
    img_bytes = buf.read()
    img_b64 = base64.b64encode(img_bytes).decode('utf-8')
    return img_b64
