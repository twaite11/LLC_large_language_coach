# CEO Alignment Engine

A production-ready AI-powered coaching platform that provides multi-agent strategic advice for executives. The system uses a "Board of Experts" approach, where specialized AI agents (Health & Wellness, Executive Strategy, and Relationships) provide expert opinions that are synthesized by a Chief of Staff AI agent into actionable insights.

## 🎯 Overview

The CEO Alignment Engine is designed to help executives get comprehensive, multi-dimensional advice on complex decisions. Instead of relying on a single AI model, the system:

1. **Consults Multiple Expert Agents**: Three specialized AI agents provide focused perspectives
2. **Synthesizes Advice**: A Chief of Staff agent combines the expert opinions into a unified strategy
3. **Remembers Context**: Uses vector database (ChromaDB) with Gemini embeddings to recall past conversations
4. **Generates Daily Alignment**: Provides structured daily alignment protocols (STOP/START/VISION CHECK)

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **Framework**: FastAPI with async/await for concurrent API calls
- **Authentication**: JWT-based authentication with bcrypt password hashing
- **Database**: SQLite with SQLAlchemy ORM
- **Vector Store**: ChromaDB with persistent storage
- **AI Models**: 
  - Generation: Gemini 2.5 Flash (cost-optimized)
  - Embeddings: Gemini Embedding 001
- **Security**: 
  - JWT tokens with expiration
  - Password hashing with bcrypt_sha256 (handles long passwords)
  - CORS middleware for frontend integration

### Frontend (Next.js + React)
- **Framework**: Next.js 16 with App Router
- **UI**: Modern, dark-themed dashboard with Tailwind CSS
- **Features**:
  - Secure login/registration
  - Real-time chat interface
  - Daily alignment generation
  - Responsive design

## 🚀 Features

### Core Functionality
- **Multi-Agent Consultation**: Parallel execution of 3 expert agents for faster responses
- **RAG (Retrieval-Augmented Generation)**: Recalls relevant past conversations using vector similarity
- **Daily Alignment Protocol**: Generates structured insights about:
  - 🛑 STOP: What to stop doing
  - 🚀 START: Highest leverage actions
  - 🔭 VISION CHECK: Alignment with core goals

### Security Features
- JWT authentication with configurable expiration
- Secure password hashing (bcrypt_sha256)
- User-specific data isolation
- Environment-based configuration

## 📋 Prerequisites

- Python 3.9+
- Node.js 18+ and npm
- Google AI API key (for Gemini models)

## 🛠️ Installation

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd LLC_large_language_coach
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the root directory:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   SECRET_KEY=your_secret_key_for_jwt_here
   DATABASE_URL=sqlite:///./users.db
   ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
   ```

5. **Start the backend server**
   ```bash
   python -m uvicorn main:app --reload
   ```
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd ceo-dashboard
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm run dev
   ```
   The frontend will be available at `http://localhost:3000`

## 📚 API Endpoints

### Authentication
- `POST /register` - Register a new user
- `POST /token` - Login and get JWT token

### Core Features
- `POST /chat` - Send a message and get multi-agent response (requires authentication)
- `POST /daily-alignment` - Generate daily alignment protocol (requires authentication)

### Documentation
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google AI API key (required) | - |
| `SECRET_KEY` | Secret key for JWT signing | `CHANGE_THIS_TO_A_LONG_RANDOM_STRING_IN_PROD` |
| `DATABASE_URL` | Database connection string | `sqlite:///./users.db` |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed CORS origins | `*` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiration time | `30` |

### Model Configuration

The system uses **Gemini 2.5 Flash** for text generation (cost-optimized) and **Gemini Embedding 001** for vector embeddings. These can be changed in `main.py`:

```python
model="gemini-2.5-flash"  # For generation
model="gemini-embedding-001"  # For embeddings
```

## 🏃‍♂️ Usage

1. **Register/Login**: Create an account or login with existing credentials
2. **Start Chatting**: Ask questions and receive multi-agent strategic advice
3. **View Context**: The system automatically recalls relevant past conversations
4. **Daily Alignment**: Use the "Generate Daily Alignment" button for structured insights

## 🧠 How It Works

1. **User sends a message** → `/chat` endpoint
2. **RAG Retrieval**: System searches vector database for relevant past conversations
3. **Parallel Expert Consultation**: Three agents (Health, Executive, Relationships) provide opinions simultaneously
4. **Synthesis**: Chief of Staff agent combines expert advice into unified response
5. **Memory Storage**: Conversation is embedded and stored in vector database
6. **Response**: User receives synthesized strategic advice

## 🔒 Security Considerations

- **Production Ready**: Includes JWT authentication, password hashing, and CORS configuration
- **Password Security**: Uses bcrypt_sha256 with automatic handling of long passwords
- **Environment Variables**: Sensitive data should be in `.env` file (not committed)
- **Token Expiration**: JWT tokens expire after 30 minutes (configurable)

## 📦 Project Structure

```
LLC_large_language_coach/
├── main.py                 # FastAPI backend application
├── database.py             # Database models and password utilities
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not committed)
├── .gitignore             # Git ignore rules
├── README.md              # This file
├── ceo-dashboard/         # Next.js frontend
│   ├── app/
│   │   ├── page.tsx       # Main dashboard page
│   │   ├── layout.tsx     # Root layout
│   │   └── globals.css    # Global styles
│   ├── package.json       # Node.js dependencies
│   └── ...
├── users.db               # SQLite database (not committed)
└── ceo_memory_db/         # ChromaDB vector store (not committed)
```

## 🐛 Troubleshooting

### Backend Issues
- **bcrypt compatibility error**: Ensure bcrypt==4.0.1 is installed (see requirements.txt)
- **Import errors**: Make sure virtual environment is activated and dependencies are installed
- **Database errors**: Delete `users.db` and restart (will recreate automatically)

### Frontend Issues
- **Connection errors**: Ensure backend is running on `http://localhost:8000`
- **CORS errors**: Check `ALLOWED_ORIGINS` in `.env` includes your frontend URL

## 📝 License

[Add your license here]

## 🤝 Contributing

[Add contribution guidelines here]

## 📧 Contact

[Add contact information here]

