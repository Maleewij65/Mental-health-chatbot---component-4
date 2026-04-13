# Database Setup Guide

## Step 1: Create PostgreSQL Database

You have PostgreSQL installed (version 16.11). Now let's create the database.

### Option A: Using psql Command Line

1. Open PowerShell or Command Prompt
2. Connect to PostgreSQL:
   ```bash
   psql -U postgres
   ```
   (You'll be prompted for your PostgreSQL password)

3. Create the database:
   ```sql
   CREATE DATABASE mental_health_chatbot;
   ```

4. Verify the database was created:
   ```sql
   \l
   ```
   (You should see `mental_health_chatbot` in the list)

5. Exit psql:
   ```sql
   \q
   ```

### Option B: Using pgAdmin (GUI)

1. Open pgAdmin
2. Connect to your PostgreSQL server
3. Right-click on "Databases" → "Create" → "Database"
4. Name: `mental_health_chatbot`
5. Click "Save"

## Step 2: Create .env File

1. Navigate to the `backend` directory
2. Create a file named `.env` (no extension)
3. Add the following content (replace with your actual values):

```
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=mental_health_chatbot
DATABASE_USER=postgres
DATABASE_PASSWORD=your_postgres_password_here
```

**Important:** Replace `your_postgres_password_here` with your actual PostgreSQL password.

## Step 3: Test the Connection

After creating the .env file, you can test the connection by running:

```bash
cd backend
python -c "from database import get_db_connection; conn = get_db_connection(); print('✅ Database connection successful!'); conn.close()"
```

## Troubleshooting

### Common Issues:

1. **"password authentication failed"**
   - Check your PostgreSQL password in the .env file
   - Make sure there are no extra spaces or quotes

2. **"database does not exist"**
   - Make sure you created the database with the exact name: `mental_health_chatbot`

3. **"could not connect to server"**
   - Make sure PostgreSQL service is running
   - Check if the port is correct (default is 5432)

4. **"permission denied"**
   - Make sure the user (usually `postgres`) has permission to create databases

### Check PostgreSQL Service Status (Windows):

```powershell
Get-Service -Name postgresql*
```

If it's not running, start it:
```powershell
Start-Service postgresql-x64-16
```
(Replace with your actual service name)







