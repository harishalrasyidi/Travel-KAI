# Travel-KAI Agent

Agent AI untuk mencari jadwal kereta api di Pulau Jawa menggunakan Google AI Development Kit (ADK) dan Tavily Web Search.

## 🚀 Fitur

- **AI Agent**: Menggunakan Gemini 2.0 Flash untuk memproses natural language
- **Web Search**: Tavily Web Search untuk pencarian informasi jadwal kereta
- **Multi-source**: Mendapatkan informasi dari berbagai sumber web
- **Real-time**: Pencarian informasi terkini
- **Debug Mode**: Logging lengkap untuk troubleshooting

## 📋 Prerequisites

1. **Python 3.12+**
2. **Tavily API Key** - Daftar di [tavily.com](https://tavily.com/)
3. **Google ADK** - Untuk agent framework

## 🛠️ Installation

1. **Clone repository**
```bash
git clone <repository-url>
cd travel-KAI-Google
```

2. **Create virtual environment**
```bash
python -m venv venvkai
# Windows
venvkai\Scripts\activate
# Linux/Mac
source venvkai/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup environment variables**
```bash
# Copy example file
cp .env.example .env

# Edit .env file and add your Tavily API key
TAVILY_API_KEY=your_actual_api_key_here
```

## 🎯 Usage

### Basic Usage
```python
from multi_tool_agent import agent

# Get train schedule
result = agent.get_train_schedule("Jakarta", "Bandung")
print(result)
```

### With Agent
```python
from multi_tool_agent.agent import root_agent

# Use the agent directly
response = root_agent.run("Cari jadwal kereta dari Surabaya ke Yogyakarta")
```

## 📊 Response Format

```json
{
    "status": "success",
    "schedules": [
        {
            "title": "Jadwal KA Jakarta-Bandung",
            "link": "https://example.com/schedule",
            "snippet": "Informasi jadwal kereta..."
        }
    ],
    "message": "Found train schedules from Jakarta to Bandung",
    "debug_info": {
        "total_results": 3,
        "query_used": "jadwal kereta api dari Jakarta ke Bandung KAI",
        "search_engine": "Tavily"
    }
}
```

## ⚙️ Configuration

Environment variables yang dapat dikonfigurasi:

- `TAVILY_API_KEY`: API key untuk Tavily (Required)
- `SEARCH_MAX_RESULTS`: Jumlah maksimal hasil pencarian (Default: 3)
- `SEARCH_DEPTH`: Kedalaman pencarian - "basic" atau "advanced" (Default: advanced)

## 🔧 Development

### Running Tests
```bash
python -m pytest tests/
```

### Debug Mode
Debug information akan ditampilkan di console saat menjalankan fungsi pencarian.

## 📝 Changelog

### v2.0.0 - Migration to Tavily
- ✅ Mengganti SERP API dengan Tavily Web Search
- ✅ Menambahkan support untuk environment variables
- ✅ Meningkatkan error handling
- ✅ Menambahkan konfigurasi yang lebih fleksibel

### v1.0.0 - Initial Release
- ✅ Basic agent dengan SERP API
- ✅ Pencarian jadwal kereta api
- ✅ Google ADK integration

## 🤝 Contributing

1. Fork repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📄 License

[Specify your license here]

## 🆘 Support

Untuk bantuan atau pertanyaan:
- Create issue di GitHub
- Contact: [your-email@example.com]
