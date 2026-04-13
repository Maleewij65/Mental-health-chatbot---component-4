"""
Authentication routes
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timedelta
import uuid
from models import (
    UserRegister, UserLogin, Token, UserProfile, 
    UserProfileUpdate, PasswordResetRequest, PasswordReset, PasswordChange
)
from database import (
    create_user, get_user_by_email, get_user_by_id,
    update_user_login_time, update_user_profile, update_user_password,
    create_password_reset_token, get_password_reset_token, mark_password_reset_token_used
)
from auth import (
    verify_password, get_password_hash, create_access_token,
    get_current_user, verify_token
)

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    """Register a new user"""
    # Check if user already exists
    existing_user = get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password strength
    if len(user_data.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    # Create user
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user_data.password)
    
    success = create_user(
        user_id=user_id,
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create user"
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": user_id})
    
    # Update login time
    update_user_login_time(user_id)
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user_id,
        email=user_data.email
    )

@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """Login user"""
    # Get user by email
    user = get_user_by_email(credentials.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user['hashed_password']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Check if user is active
    if not user.get('is_active', True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": user['id']})
    
    print(f"DEBUG: User '{credentials.email}' (ID: {user['id']}) logged in. Token: {access_token[:10]}...")
    
    # Update login time
    update_user_login_time(user['id'])
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user['id'],
        email=user['email']
    )

@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    return UserProfile(
        id=current_user['id'],
        email=current_user['email'],
        full_name=current_user.get('full_name'),
        created_at=current_user['created_at'].isoformat() if current_user.get('created_at') else datetime.now().isoformat(),
        last_login=current_user['last_login'].isoformat() if current_user.get('last_login') else None
    )

@router.put("/me", response_model=UserProfile)
async def update_profile(
    profile_update: UserProfileUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    if profile_update.full_name is not None:
        update_user_profile(current_user['id'], profile_update.full_name)
    
    # Get updated user
    updated_user = get_user_by_id(current_user['id'])
    
    return UserProfile(
        id=updated_user['id'],
        email=updated_user['email'],
        full_name=updated_user.get('full_name'),
        created_at=updated_user['created_at'].isoformat() if updated_user.get('created_at') else datetime.now().isoformat(),
        last_login=updated_user['last_login'].isoformat() if updated_user.get('last_login') else None
    )

@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: dict = Depends(get_current_user)
):
    """Change user password"""
    # Verify current password
    if not verify_password(password_data.current_password, current_user['hashed_password']):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Validate new password
    if len(password_data.new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 8 characters long"
        )
    
    # Update password
    new_hashed_password = get_password_hash(password_data.new_password)
    update_user_password(current_user['id'], new_hashed_password)
    
    return {"message": "Password changed successfully"}

@router.post("/request-password-reset")
async def request_password_reset(reset_request: PasswordResetRequest):
    """Request password reset (sends token via email - simplified for now)"""
    user = get_user_by_email(reset_request.email)
    if not user:
        # Don't reveal if email exists for security
        return {"message": "If the email exists, a password reset link has been sent"}
    
    # Generate reset token
    import secrets
    reset_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=1)  # Token expires in 1 hour
    
    # Save token
    create_password_reset_token(user['id'], reset_token, expires_at)
    
    # In production, send email with reset link
    # For now, return token (in production, this would be sent via email)
    print(f"[INFO] Password reset token for {reset_request.email}: {reset_token}")
    
    return {
        "message": "If the email exists, a password reset link has been sent",
        "token": reset_token  # Remove this in production - only for testing
    }

@router.post("/reset-password")
async def reset_password(reset_data: PasswordReset):
    """Reset password using token"""
    # Get token
    token_data = get_password_reset_token(reset_data.token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    # Validate new password
    if len(reset_data.new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    # Update password
    new_hashed_password = get_password_hash(reset_data.new_password)
    update_user_password(token_data['user_id'], new_hashed_password)
    
    # Mark token as used
    mark_password_reset_token_used(reset_data.token)
    
    return {"message": "Password reset successfully"}

@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """Logout user (client should discard token)"""
    # In a more advanced implementation, you could blacklist tokens
    # For now, logout is handled client-side by discarding the token
    return {"message": "Logged out successfully"}


