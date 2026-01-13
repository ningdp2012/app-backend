# Multi-Tenant Backend API

A FastAPI backend for managing multiple mobile applications with PostgreSQL database. Each app is isolated with its own users and data.

## Architecture

**Multi-Tenant Design:**
- Each Google Play app you publish is a "tenant"
- Users are scoped per tenant (App A users ≠ App B users)
- Apps authenticate using API keys (`X-API-Key` header)
- User authentication via JWT tokens (username/password)

## Features

- 🏢 **Multi-Tenancy** - Isolated data per app
- 🔐 **JWT Authentication** - User login/register per tenant
- 🔑 **API Key Authentication** - Apps identify themselves
- 👤 **User Management** - Profile management
- 🏗️ **Flexible Schema** - Add your own data models per app
- 📊 **PostgreSQL Database**

## Quick Start

### Using Docker (Recommended)

```bash
# Start PostgreSQL + API
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

**API available at:** http://localhost:9001
**Docs at:** http://localhost:9001/docs


### Local Setup (Without Docker)

1. **Install dependencies:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Configure database:**
```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

3. **Run migrations:**
```bash
alembic upgrade head
```

4. **Start server:**
```bash
uvicorn app.main:app --reload --port 9001
```

## Usage

### 1. Create a Tenant (Get API Key)

```bash
curl -X POST "http://localhost:9001/api/admin/tenants" \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "My Shopping App",
    "package_name": "com.example.shopping"
  }'
```

**Save the `api_key` from the response!**

### 2. Register a User

```bash
curl -X POST "http://localhost:9001/api/auth/register" \
  -H "X-API-Key: YOUR_API_KEY_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "email": "john@example.com",
    "password": "password123"
  }'
```

### 3. Login

```bash
curl -X POST "http://localhost:9001/api/auth/login" \
  -H "X-API-Key: YOUR_API_KEY_HERE" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john&password=password123"
```

**Save the `access_token` from the response!**

### 4. Access Protected Endpoint

```bash
curl -X GET "http://localhost:9001/api/users/me" \
  -H "X-API-Key: YOUR_API_KEY_HERE" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### Or Use Interactive Docs

Visit http://localhost:9001/docs and use the "Authorize" button to enter your API key and JWT token.

## API Endpoints

### Public (No Auth)
- `GET /` - API info
- `GET /health` - Health check
- `GET /docs` - Swagger UI

### Admin (No Auth - TODO: Add protection)
- `POST /api/admin/tenants` - Create tenant
- `GET /api/admin/tenants` - List tenants

### Authentication (Requires X-API-Key)
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user

### Users (Requires X-API-Key + JWT)
- `GET /api/users/me` - Get current user
- `PUT /api/users/me` - Update profile
- `GET /api/users/{id}` - Get user by ID

## Adding Custom Data Models

Create new models with `tenant_id` for data isolation:

```python
# app/models/models.py
class YourModel(Base):
    __tablename__ = "your_table"

    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    # ... your fields
```

Create migration:
```bash
alembic revision -m "add your model"
# Edit the generated file
alembic upgrade head
```

## Project Structure

```
app-backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── database.py          # DB connection
│   ├── models/
│   │   └── models.py        # Tenant, User models
│   ├── schemas/
│   │   └── schemas.py       # Pydantic schemas
│   ├── routes/
│   │   ├── auth.py          # Auth endpoints
│   │   ├── users.py         # User endpoints
│   │   └── tenants.py       # Tenant admin
│   └── utils/
│       ├── security.py      # JWT & passwords
│       ├── dependencies.py  # Auth dependencies
│       └── middleware.py    # API key validation
├── alembic/                 # Database migrations
├── docker-compose.yml       # Docker setup
├── Dockerfile
├── requirements.txt
└── .env                     # Configuration (gitignored)
```

## Testing

Run the test script:
```bash
./test_api.sh
```

This will:
1. Create a tenant
2. Register a user
3. Login
4. Access protected endpoint

## Production Checklist

Before deploying:
- [ ] Change `SECRET_KEY` in `.env` to a strong random value
- [ ] Set `DEBUG=False`
- [ ] Add admin authentication to `/api/admin/*` endpoints
- [ ] Restrict CORS origins in `main.py`
- [ ] Use HTTPS
- [ ] Set up database backups
- [ ] Monitor API usage

## Documentation

- **[DOCKER.md](DOCKER.md)** - Docker setup and commands

## License

MIT
