# Neon Chat Bot 🤖✨

A modern, neon-styled chatbot application with OpenAI API integration. Users can chat using a shared default API or their own OpenAI API keys and settings.

## Features

- 🎨 **Neon-Styled UI** - Beautiful, modern interface with neon effects
- 🔐 **User Authentication** - Secure registration and login with JWT
- 💬 **Real-time Chat** - Stream responses from OpenAI API
- 🔑 **Custom API Keys** - Users can use their own OpenAI API keys
- 💾 **Chat History** - Store and retrieve conversation history
- ⚙️ **User Settings** - Configure API keys, base URLs, and models
- 🌐 **Responsive Design** - Works on desktop and mobile devices

## Architecture

```
├── backend/          # Flask REST API
│   ├── app/
│   │   ├── models/   # Database models
│   │   ├── routes/   # API endpoints
│   │   ├── services/ # Business logic
│   │   └── utils/    # Helper functions
│   ├── requirements.txt
│   └── run.py
└── frontend/         # React application
    ├── src/
    │   ├── api/      # API client
    │   ├── pages/    # Page components
    │   ├── components/ # Reusable components
    │   └── store/    # State management
    └── package.json
```

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 14+
- OpenAI API key (optional - for custom configuration)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Mac/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Create .env file:**
   ```bash
   cp .env.example .env
   ```

6. **Configure .env:**
   ```
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///chatbot.db
   OPENAI_API_KEY=your-openai-api-key
   OPENAI_BASE_URL=https://api.openai.com/v1
   JWT_SECRET_KEY=your-jwt-secret-key
   CORS_ORIGINS=http://localhost:3000,http://localhost:5000
   ```

7. **Run the backend:**
   ```bash
   python run.py
   ```

   Backend runs at: `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm start
   ```

   Frontend runs at: `http://localhost:3000`

4. **Build for production:**
   ```bash
   npm run build
   ```

## API Documentation

### Authentication Endpoints

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user
- `POST /api/auth/logout` - Logout user

### Chat Endpoints

- `POST /api/chat/send` - Send message and get response
- `GET /api/chat/history/<session_id>` - Get chat history
- `GET /api/chat/sessions` - Get all sessions
- `DELETE /api/chat/clear` - Clear chat history

### Settings Endpoints

- `GET /api/settings/api-config` - Get API configuration
- `PUT /api/settings/api-config` - Update API configuration
- `GET /api/settings/profile` - Get user profile
- `PUT /api/settings/profile` - Update user profile

## Database

The application uses SQLite by default (configurable in `.env`). Database schema includes:

- **users** - User accounts and credentials
- **api_settings** - Per-user OpenAI API settings
- **chat_history** - Chat messages and history

## Environment Variables

### Backend

- `FLASK_ENV` - Flask environment (development/production)
- `SECRET_KEY` - Secret key for session management
- `DATABASE_URL` - Database connection string
- `OPENAI_API_KEY` - Default OpenAI API key
- `OPENAI_BASE_URL` - OpenAI API base URL
- `JWT_SECRET_KEY` - JWT signing key
- `CORS_ORIGINS` - Allowed CORS origins

### Frontend

Create a `.env` file in frontend directory:
```
REACT_APP_API_URL=http://localhost:5000
```

## Deployment

### Docker

A Docker setup is included. To build and run:

```bash
# Build backend image
docker build -t chatbot-backend ./backend

# Build frontend image
docker build -t chatbot-frontend ./frontend

# Run with docker-compose (if available)
docker-compose up
```

### Server Deployment (Production)

1. **Backend:**
   - Use Gunicorn/uWSGI for WSGI server
   - Configure PostgreSQL database
   - Set up Nginx reverse proxy
   - Enable HTTPS

2. **Frontend:**
   - Build React app: `npm run build`
   - Serve static files with Nginx
   - Enable gzip compression

## Security Considerations

- ✅ API keys are encrypted before storage
- ✅ JWT tokens for authentication
- ✅ Password hashing with Werkzeug
- ✅ CORS protection
- ⚠️ Use HTTPS in production
- ⚠️ Keep SECRET_KEY and JWT_SECRET_KEY secure
- ⚠️ Validate all user inputs

## Troubleshooting

### Connection Issues

If frontend can't connect to backend:
- Check backend is running on http://localhost:5000
- Verify CORS settings in `.env`
- Check browser console for errors

### API Key Issues

- Ensure API key format is correct (starts with `sk-`)
- Check API key has sufficient credits
- Verify base URL is correct

### Database Issues

- Delete `chatbot.db` to reset database
- Check database path in `.env`
- Verify write permissions

## Performance Tips

- Enable response streaming for faster feedback
- Use GPT-3.5-turbo for faster responses
- Implement message pagination for large histories
- Cache user settings

## Future Enhancements

- [ ] Message reactions and feedback
- [ ] Conversation folders/organization
- [ ] Model fine-tuning
- [ ] Voice input/output
- [ ] File upload support
- [ ] API rate limiting per user
- [ ] Admin dashboard
- [ ] Analytics and usage tracking

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License

## Support

For issues or questions, please open an issue in the repository.

---

Made with ❤️ and neon lights ✨
