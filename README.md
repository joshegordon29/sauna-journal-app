# 🧘‍♀️ Sauna Journal

An AI-powered mindfulness application that enhances your sauna experience through reflective journaling and personalized prompts.

## ✨ Features

- **🤖 AI-Powered Prompts**: Uses OpenAI GPT models to generate personalized journal prompts
- **🏠 Smart Fallback**: Local prompt generation when AI is unavailable
- **📊 Session Tracking**: Log duration, temperature, thoughts, and feelings
- **💾 Local Storage**: SQLite database for privacy and offline use
- **🎨 Clean Interface**: Modern Tkinter GUI with intuitive design
- **👋 Welcome Flow**: Personalized onboarding for new users

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key (optional - app works with local prompts)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/sauna-journal.git
cd sauna-journal
```

2. Install dependencies:
```bash
pip install openai
```

3. (Optional) Add your OpenAI API key in `main.py`:
```python
self.openai_api_key = "your-api-key-here"
```

4. Run the application:
```bash
python main.py
```

## 🏗️ Architecture

- **Frontend**: Python Tkinter with modern ttk widgets
- **Backend**: SQLite database for local storage
- **AI Integration**: OpenAI GPT-3.5-turbo/GPT-4 with graceful fallback
- **Pattern**: MVC architecture with clear separation of concerns

## 📱 Screenshots

*Add screenshots of your app here*

## 🤝 Contributing

1. Fork the project
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with GitHub Copilot assistance
- Inspired by mindfulness and wellness practices
- OpenAI for AI-powered prompt generation