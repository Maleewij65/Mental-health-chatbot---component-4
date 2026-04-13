# Fix for Signup Timeout Error

## Issue
The signup was timing out due to a compatibility issue between `passlib` 1.7.4 and `bcrypt` 5.0.0.

## Solution Applied
1. **Downgraded bcrypt** from 5.0.0 to 4.3.0 (compatible with passlib 1.7.4)
2. **Updated requirements.txt** to pin bcrypt version
3. **Restarted backend server** to pick up changes

## Fixed Files
- `backend/requirements.txt` - Added `bcrypt<5.0.0` constraint

## Next Steps

1. **Restart the backend server**:
   ```bash
   cd backend
   python main.py
   ```

2. **Test signup in Flutter app**:
   - The signup should now work without timeout errors
   - Password hashing will work correctly

## Verification

You can test the registration endpoint:
```bash
cd backend
python test_auth.py
```

This should return a successful registration with a JWT token.

## Note

The warning about `__about__` attribute is harmless - it's just passlib trying to read bcrypt version info. The password hashing still works correctly.


