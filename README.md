# URL Shortener Django UI

A responsive web UI for the URL Shortener service built with Django 4.x and Bootstrap 5.

## Features

- OAuth 2.0 authentication with PKCE
- Dashboard with link management
- Create, edit, and delete short links
- Analytics with Chart.js
- Password-gated link preview
- Responsive Bootstrap 5 design
- Service worker for offline clipboard functionality

## Prerequisites

- Python 3.12
- Docker and Docker Compose
- Running URL Shortener Go API

## Local Development

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd myshortener
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set environment variables:
   ```bash
   export DEBUG=True
   export API_BASE_URL=http://localhost:8080/v1
   export CLIENT_ID=your-client-id
   export CLIENT_SECRET=your-client-secret
   export AUTHORIZATION_URL=https://your-idp/authorize
   export TOKEN_URL=https://your-idp/token
   export REDIRECT_URI=http://localhost:8000/oauth/callback
   export SECRET_KEY=your-django-secret-key
   ```

5. Run migrations:
   ```bash
   python manage.py migrate
   ```

6. Start the development server:
   ```bash
   python manage.py runserver
   ```

7. Open http://localhost:8000 in your browser.

## Docker Development

1. Ensure the Go API is running and accessible.

2. Create a `.env` file with the required environment variables.

3. Start the services:
   ```bash
   docker-compose up --build
   ```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DEBUG` | Enable Django debug mode | No |
| `API_BASE_URL` | Base URL of the Go API | Yes |
| `CLIENT_ID` | OAuth 2.0 client ID | Yes |
| `CLIENT_SECRET` | OAuth 2.0 client secret | Yes |
| `AUTHORIZATION_URL` | OAuth 2.0 authorization endpoint | Yes |
| `TOKEN_URL` | OAuth 2.0 token endpoint | Yes |
| `REDIRECT_URI` | OAuth 2.0 redirect URI | Yes |
| `SECRET_KEY` | Django secret key | Yes |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hosts | No |

## Testing

Run unit tests:
```bash
python manage.py test
```

Run with coverage:
```bash
coverage run manage.py test
coverage report
```

## Deployment

### Heroku

1. Create a Heroku app
2. Set environment variables in Heroku dashboard
3. Deploy using Heroku Git or Docker

### Fly.io

1. Install flyctl
2. Initialize the app: `fly launch`
3. Set secrets: `fly secrets set SECRET_KEY=...`
4. Deploy: `fly deploy`

## Project Structure

```
myshortener/
├── manage.py
├── myshortener/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── ui/
│   ├── __init__.py
│   ├── admin.py
│   ├── api.py
│   ├── apps.py
│   ├── forms.py
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── token_refresh.py
│   ├── models.py
│   ├── static/
│   │   └── ui/
│   │       ├── css/
│   │       └── js/
│   ├── templates/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── link_form.html
│   │   ├── login.html
│   │   ├── confirm_delete.html
│   │   ├── password_preview.html
│   │   └── preview.html
│   ├── urls.py
│   └── views.py
├── requirements.in
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## API Integration

The Django UI communicates with the Go API through the `APIClient` class in `ui/api.py`. All authentication is handled via OAuth 2.0 with token refresh middleware.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Add your license here]