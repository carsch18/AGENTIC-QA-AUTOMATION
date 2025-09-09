# 🤖 Production Chatbot Testing Framework

**Built for Business Intelligence Chatbot Testing with Ollama + Browser-Use**

A production-ready, automated testing framework that uses local LLM (Ollama) and AI browser automation to test business intelligence chatbots. Perfect for AI product testing companies.

## 🌟 **What Makes This Special**

### **Powered by Browser-Use AI Agent**
- **Visual Understanding**: The AI agent can "see" the webpage and understand the interface
- **No Brittle Selectors**: No need to maintain CSS selectors or XPaths
- **Adaptive**: Works with different chatbot interfaces without reconfiguration
- **Intelligent Interaction**: Can handle dynamic content, loading states, and complex UIs

### **Comprehensive Testing**
- **Multi-criteria Validation**: Keyword presence, data types, response quality, relevance
- **Business Intelligence Focus**: Specialized for sales, marketing, cost, and performance queries
- **Structured Output**: AI agent provides structured analysis of responses
- **Detailed Reporting**: JSON/CSV outputs with comprehensive metrics

## 🚀 **Quick Start**

### **1. Installation**

```bash
# Clone this repository
git clone <your-repo-url>
cd chatbot-testing-framework

# Run the setup script
python setup_browser_use.py
```

### **2. Configuration**

Edit the `.env` file with your settings:

```env
# Your chatbot URL
CHATBOT_URL=https://your-client-chatbot.com

# AI Agent API Keys (you need at least one)
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# Browser settings
HEADLESS=false  # Set to true for CI/CD
```

### **3. Run Tests**

```bash
# Check configuration
python main.py --config-check

# Quick smoke test
python main.py --smoke-test

# Full test suite
python main.py --full-suite

# Specific category
python main.py --category sales marketing
```

## 🧠 **How It Works**

### **Browser-Use AI Agent**
The framework uses browser-use, which employs large language models to:

1. **Understand the webpage visually**
2. **Find chat input fields automatically**
3. **Type questions and send them**
4. **Wait for responses intelligently**
5. **Extract complete responses**
6. **Provide structured analysis**

### **Test Flow**
```
1. AI Agent navigates to chatbot
2. Agent sends business intelligence question
3. Agent waits for complete response
4. Agent extracts and analyzes response
5. Framework validates response quality
6. Results saved with detailed metrics
```

## 📊 **Test Categories**

The framework comes with predefined test categories:

### **Sales**
- Revenue analysis
- Sales performance metrics
- Conversion rates
- Pipeline analysis

### **Marketing**
- Campaign performance
- Spend analysis
- ROI calculations
- Channel effectiveness

### **Costs**
- Expense breakdowns
- Budget tracking
- Cost optimization
- Category analysis

### **Performance**
- KPI monitoring
- Benchmark comparisons
- Trend analysis
- Goal tracking

## 🎯 **Sample Test Questions**

```json
{
  "id": "sales_001",
  "category": "sales",
  "question": "What were the total sales for Q3 2023?",
  "expected_keywords": ["sales", "Q3", "2023", "total", "revenue"],
  "validation_criteria": {
    "should_contain_numbers": true,
    "should_mention_timeframe": true,
    "min_response_length": 50
  }
}
```

## 📈 **Validation Criteria**

The framework validates responses across multiple dimensions:

### **Content Validation**
- ✅ **Keyword Presence**: Checks for expected business terms
- ✅ **Data Types**: Validates numbers, percentages, dates
- ✅ **Response Length**: Ensures adequate detail
- ✅ **Professional Language**: Checks for appropriate tone

### **Quality Metrics**
- ✅ **Relevance**: Measures response relevance to question
- ✅ **Completeness**: Ensures comprehensive answers
- ✅ **Accuracy Indicators**: Detects uncertainty or errors
- ✅ **Structure**: Validates proper formatting

## 🔧 **Advanced Features**

### **Structured Response Analysis**
The AI agent provides structured analysis:

```python
{
  "response_text": "Q3 2023 sales were $2.5M...",
  "confidence_level": "high",
  "contains_data": true,
  "response_type": "numerical",
  "response_time_seconds": 3.2
}
```

### **Conversation Management**
- Automatic conversation reset between tests
- Full conversation history tracking
- Context pollution prevention

### **Error Handling**
- Automatic screenshot capture on errors
- Detailed error logging
- Graceful failure recovery

## 📊 **Results & Reporting**

### **Test Results**
```json
{
  "question_id": "sales_001",
  "validation_passed": true,
  "score": 0.85,
  "response_time_seconds": 2.3,
  "confidence_level": "high",
  "issues": []
}
```

### **Summary Reports**
- Overall pass rates
- Category-wise performance
- Average response times
- Common issues identification

## 🛠 **Customization**

### **Adding New Test Categories**
```python
# Add to test_data/test_questions.json
{
  "id": "finance_001",
  "category": "finance",
  "question": "What's our current cash flow?",
  "expected_keywords": ["cash", "flow", "current"],
  "validation_criteria": {
    "should_contain_numbers": true,
    "min_response_length": 40
  }
}
```

### **Custom Validation Rules**
Extend the `ResponseValidator` class:

```python
def _check_financial_format(self, response: str, criteria: Dict, result: Dict):
    # Custom validation for financial data
    pass
```

## 🔄 **CI/CD Integration**

### **Automated Testing**
```bash
# Headless mode for CI/CD
export HEADLESS=true
python main.py --smoke-test
```

### **Exit Codes**
- `0`: All tests passed
- `1`: Some tests failed or errors occurred

## 🐛 **Troubleshooting**

### **Common Issues**

1. **API Key Issues**
   ```bash
   python main.py --config-check
   ```

2. **Browser Issues**
   ```bash
   playwright install
   ```

3. **Chatbot Not Responding**
   - Check CHATBOT_URL
   - Verify chatbot is accessible
   - Try increasing CHATBOT_TIMEOUT

### **Debug Mode**
```bash
# Enable detailed logging
export BROWSER_USE_SETUP_LOGGING=true
python main.py --smoke-test
```

## 📝 **Requirements**

- **Python 3.11+**
- **API Key**: Anthropic Claude or OpenAI GPT-4
- **Browser**: Chromium/Chrome (installed automatically)
- **Internet**: Access to chatbot URL

## 🤝 **Contributing**

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 📄 **License**

MIT License - see LICENSE file for details.

## 🆘 **Support**

For issues and questions:
1. Check the troubleshooting section
2. Review logs in `test_results/`
3. Open an issue on GitHub

---

**Built with ❤️ using browser-use for intelligent chatbot testing**# AGENTIC-QA-AUTOMATION
