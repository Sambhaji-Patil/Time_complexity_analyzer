# Algorithm Complexity Analyzer

A beautiful Flask web application that analyzes algorithm time and space complexity using AI-powered insights with intelligent LLM fallback support.

## Features

🤖 **AI-Powered Analysis**: Uses multiple LLM services (Gemini → Groq → OpenAI) with smart fallback
📊 **Interactive Visualizations**: Beautiful complexity graphs using Plotly
🎯 **Optimization Suggestions**: Get recommendations for improving your algorithms
🔒 **Security First**: Input validation and sanitization
📱 **Responsive Design**: Works on all devices
🌈 **Beautiful UI**: Modern, intuitive interface with smooth animations

## LLM Fallback System

The app uses an intelligent fallback system:

1. **Primary**: Google Gemini (Fast and accurate)
2. **Backup**: Groq (High-performance processing) 
3. **Final**: OpenAI GPT (Comprehensive coverage)

If one service hits rate limits or fails, it automatically switches to the next available service.

## Setup Instructions

### 1. Clone and Install Dependencies

```bash
# Navigate to project directory
cd TC_SC

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy the example environment file and add your API keys:

```bash
copy .env.example .env
```

Edit `.env` and add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

**Note**: You need at least one API key for the app to work. The fallback system will use whichever keys you provide.

### 3. Get API Keys

#### Google Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key to your `.env` file

#### Groq API Key
1. Visit [Groq Console](https://console.groq.com/keys)
2. Sign up and create an API key
3. Copy the key to your `.env` file

#### OpenAI API Key
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key to your `.env` file

### 4. Run the Application

```bash
python app.py
```

The app will be available at `http://localhost:5000`

## Usage

1. **Enter Your Algorithm**: Paste your algorithm code in the editor
2. **Select Options**: Choose algorithm type and analysis preferences
3. **Analyze**: Click "Analyze Complexity" to get results
4. **View Results**: See time/space complexity, graphs, and optimization suggestions

## Supported Languages

- Python (full support with syntax highlighting)
- JavaScript
- Java
- C++

## Project Structure

```
TC_SC/
├── app.py                 # Main Flask application
├── llm_manager.py         # LLM fallback system
├── complexity_analyzer.py # Core analysis logic
├── complexity_plotter.py  # Graph generation
├── input_validator.py     # Security and validation
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── results.html
│   ├── 404.html
│   └── 500.html
└── static/              # Static assets
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

## API Endpoints

- `GET /` - Home page with algorithm input
- `POST /analyze` - Analyze algorithm complexity
- `GET /api/status` - Check service health
- `GET /api/examples` - Get example algorithms

## Security Features

- Input validation and sanitization
- Code pattern analysis
- Dangerous code detection
- Rate limiting protection
- XSS prevention

## Troubleshooting

### Common Issues

1. **"No LLM services are available"**
   - Check your API keys in `.env` file
   - Ensure at least one API key is valid

2. **Analysis fails**
   - Check internet connection
   - Verify API key permissions
   - Try a different algorithm

3. **Graphs not showing**
   - Ensure JavaScript is enabled
   - Check browser console for errors

### Logs

The app provides detailed logging. Check the console output for debugging information.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Check the troubleshooting section
- Review logs for error details
- Create an issue on GitHub

## Technical Details

### LLM Integration
- Smart fallback between multiple providers
- Error handling and retry logic
- Token usage optimization

### Visualization
- Interactive Plotly graphs
- Complexity curve comparisons
- Responsive design

### Security
- Input sanitization
- Code validation
- XSS protection
- Safe execution environment

Enjoy analyzing your algorithms! 🚀