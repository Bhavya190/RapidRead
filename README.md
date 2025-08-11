# Rapidread - AI-Powered News Summarizer

Rapidread is a full-stack web application that scrapes news from scroll.in, summarizes articles using AI, and provides a personalized news reading experience with text-to-speech functionality.

## Features

- **User Authentication**: JWT-based registration, login, and logout
- **News Scraping**: Automated scraping from scroll.in with improved error handling
- **AI Summarization**: HuggingFace transformers for 40-70 word summaries
- **Personalized Dashboard**: Users can set favorite categories
- **Text-to-Speech**: Read news summaries aloud
- **Dark/Light Theme**: Toggle between themes with user preference storage
- **Responsive Design**: Bootstrap-based responsive UI
- **Category Filtering**: Browse news by categories
- **Search Functionality**: Search through news articles

## Tech Stack

### Backend
- **Django 5.2.5**: Web framework
- **Django REST Framework**: API development
- **JWT Authentication**: djangorestframework-simplejwt
- **Web Scraping**: BeautifulSoup4, Requests
- **AI/ML**: HuggingFace Transformers
- **Database**: SQLite (development)

### Frontend
- **React 19**: Frontend framework
- **React Router**: Client-side routing
- **Bootstrap 5**: CSS framework
- **React Bootstrap**: Bootstrap components for React
- **Axios**: HTTP client
- **Context API**: State management

## Project Structure

```
rapidread/
├── backend/
│   ├── rapidread/          # Django project settings
│   ├── accounts/           # User authentication app
│   ├── news/              # News management app
│   ├── scraper/           # Web scraping utilities
│   └── manage.py
├── frontend/              # React application
│   ├── public/
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── contexts/      # React contexts
│   │   ├── pages/         # Page components
│   │   └── services/      # API services
│   └── package.json
├── requirements.txt       # Python dependencies
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8+ 
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd rapidread
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser** (optional)
   ```bash
   python manage.py createsuperuser
   ```

6. **Start Django development server**
   ```bash
   python manage.py runserver
   ```

   The backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies**
   ```bash
   npm install
   ```

3. **Start React development server**
   ```bash
   npm start
   ```

   The frontend will be available at `http://localhost:3000`

## Usage

### 1. User Registration & Authentication
- Visit `http://localhost:3000`
- Register a new account or login with existing credentials
- JWT tokens are automatically managed for authenticated requests

### 2. News Scraping
- Use the Dashboard to scrape fresh news from scroll.in
- Select categories to scrape specific types of news
- The system will automatically summarize scraped articles

### 3. Favorite Categories
- Add/remove favorite news categories in your Dashboard
- View personalized news from your favorite categories
- Categories are saved per user

### 4. Reading News
- Browse all news on the Home page
- Filter by category or search for specific topics
- Click "Read More" to view full articles
- Use the 🔊 button to listen to summaries via text-to-speech

### 5. Theme Toggle
- Use the theme toggle button (🌙/☀️) in the top-right corner
- Theme preference is saved to your profile

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - Get user profile
- `PATCH /api/auth/profile/update/` - Update profile

### News
- `GET /api/news/` - List all news (with pagination)
- `GET /api/news/{id}/` - Get specific news article
- `GET /api/news/categories/` - Get available categories
- `GET /api/news/favorites/` - Get user's favorite categories
- `POST /api/news/favorites/` - Add favorite category
- `DELETE /api/news/favorites/{category}/remove/` - Remove favorite category
- `GET /api/news/favorite-news/` - Get news from favorite categories
- `POST /api/news/scrape/` - Trigger news scraping

## Management Commands

### Scrape News
```bash
# Scrape all categories
python manage.py scrape_news

# Scrape specific category
python manage.py scrape_news --category "Politics"

# Limit articles per category
python manage.py scrape_news --category "Technology" --max-articles 5
```

## Configuration

### Django Settings
Key settings in `rapidread/settings.py`:

- **CORS Configuration**: Allows React frontend to access Django API
- **JWT Settings**: Token lifetime and refresh configuration
- **REST Framework**: Authentication and permission classes

### Environment Variables
For production, consider using environment variables for:
- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `DATABASE_URL`

## Development Notes

### News Scraping
- The scraper is designed specifically for scroll.in
- Implements respectful scraping with delays between requests
- Includes comprehensive error handling and logging

### AI Summarization
- Uses Facebook's BART model for summarization
- Fallback to extractive summarization if model fails
- Configurable summary length (40-70 words default)

### Text-to-Speech
- Uses browser's native Speech Synthesis API
- Works across modern browsers
- Supports both summary and full article reading

## Troubleshooting

### CORS Issues
If you encounter CORS errors:
1. Ensure Django server is running on port 8000
2. Verify CORS settings in `rapidread/settings.py`
3. Check that frontend is running on port 3000

### Migration Issues
```bash
python manage.py makemigrations
python manage.py migrate
```

### Package Installation Issues
```bash
# Backend
pip install --upgrade pip
pip install -r requirements.txt

# Frontend
npm install --legacy-peer-deps
```

### Summarization Model Issues
The first time you run summarization, HuggingFace will download the model:
- Ensure stable internet connection
- Model download may take several minutes
- Models are cached locally after first download

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the ISC License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review Django and React logs
3. Open an issue on the repository

---

**Note**: This project is designed for educational and development purposes. For production deployment, additional security measures and optimizations should be implemented.