# Authentication & User Management Setup

## ✅ Features Implemented

### Backend (FastAPI)
1. **User Registration** - `/auth/register`
   - Email and password registration
   - Optional full name
   - Password hashing with bcrypt
   - JWT token generation

2. **User Login** - `/auth/login`
   - Email/password authentication
   - JWT token generation
   - Last login tracking

3. **User Profile** - `/auth/me`
   - Get current user profile
   - Update profile information

4. **Password Management**
   - Change password - `/auth/change-password`
   - Request password reset - `/auth/request-password-reset`
   - Reset password - `/auth/reset-password`

5. **Logout** - `/auth/logout`
   - Token invalidation (client-side)

6. **Protected Endpoints**
   - All chat endpoints now require authentication
   - JWT token validation on all protected routes

### Frontend (Flutter)
1. **Login Screen** - Beautiful login interface
2. **Signup Screen** - User registration
3. **Profile Screen** - View and edit user profile
4. **Authentication State Management** - AuthProvider
5. **Token Storage** - Secure token storage with SharedPreferences
6. **Protected Routes** - App shows login if not authenticated

## 📋 Setup Instructions

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**New dependencies added:**
- `python-jose[cryptography]` - JWT token handling
- `passlib[bcrypt]` - Password hashing
- `python-multipart` - Form data handling
- `email-validator` - Email validation

### 2. Update Database Schema

The database will automatically create the new tables when you start the server:
- `users` - User accounts
- `password_reset_tokens` - Password reset tokens

**Or manually run:**
```bash
cd backend
python -c "from database import init_database; init_database()"
```

### 3. Configure JWT Secret Key (Optional)

Add to `backend/.env`:
```
JWT_SECRET_KEY=your-super-secret-key-minimum-32-characters-long
```

**Important:** Use a strong, random secret key in production!

### 4. Start Backend Server

```bash
cd backend
python main.py
```

### 5. Run Flutter App

```bash
cd mental_health_chat
flutter run
```

## 🔐 API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Login user | No |
| GET | `/auth/me` | Get current user profile | Yes |
| PUT | `/auth/me` | Update user profile | Yes |
| POST | `/auth/change-password` | Change password | Yes |
| POST | `/auth/request-password-reset` | Request password reset | No |
| POST | `/auth/reset-password` | Reset password with token | No |
| POST | `/auth/logout` | Logout user | Yes |

### Protected Chat Endpoints

All chat endpoints now require authentication via JWT token:

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chat` | Send message (requires auth) |
| GET | `/history` | Get conversation history (requires auth) |
| GET | `/stats` | Get user statistics (requires auth) |
| GET | `/mood-trend` | Get mood trend (requires auth) |

**Authentication:** Include JWT token in `Authorization` header:
```
Authorization: Bearer <your-jwt-token>
```

## 📱 Flutter App Features

### Login Screen
- Email and password input
- Password visibility toggle
- Form validation
- Error handling

### Signup Screen
- Full name (optional)
- Email and password
- Password confirmation
- Form validation

### Profile Screen
- View user information
- Edit profile
- Change password (coming soon)
- Logout functionality

### Navigation
- 4 tabs: Chat, Stats, History, Profile
- Automatic login check on app start
- Redirects to login if not authenticated

## 🔒 Security Features

1. **Password Hashing** - Bcrypt with salt
2. **JWT Tokens** - Secure token-based authentication
3. **Token Expiration** - 7 days default
4. **Password Validation** - Minimum 8 characters
5. **Email Validation** - Proper email format checking
6. **Protected Routes** - All chat endpoints require authentication

## 🧪 Testing

### Test Registration
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "test1234", "full_name": "Test User"}'
```

### Test Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "test1234"}'
```

### Test Protected Endpoint
```bash
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer <your-token>"
```

## 📝 Notes

- **Password Reset**: Currently returns token in response (for testing). In production, send via email.
- **Token Storage**: Tokens are stored in SharedPreferences. Consider using secure storage for production.
- **Session Management**: Logout is handled client-side by removing the token.

## 🚀 Next Steps (Optional Enhancements)

1. Email verification on registration
2. Email-based password reset
3. Remember me functionality
4. Biometric authentication
5. Social login (Google, Facebook)
6. Two-factor authentication
7. Session refresh tokens

## ⚠️ Important Security Notes

1. **Change JWT Secret**: Use a strong, random secret key in production
2. **HTTPS**: Always use HTTPS in production
3. **Token Storage**: Consider using secure storage (e.g., flutter_secure_storage)
4. **Password Policy**: Enforce stronger password requirements in production
5. **Rate Limiting**: Add rate limiting to prevent brute force attacks


