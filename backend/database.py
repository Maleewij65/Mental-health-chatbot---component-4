import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

def get_db_connection():
    """Create database connection"""
    return psycopg2.connect(
        host=os.getenv('DATABASE_HOST'),
        port=os.getenv('DATABASE_PORT'),
        database=os.getenv('DATABASE_NAME'),
        user=os.getenv('DATABASE_USER'),
        password=os.getenv('DATABASE_PASSWORD')
    )

def init_database():
    """Initialize database tables"""
    conn = get_db_connection()
    cur = conn.cursor()

    # Drop tables to ensure clean schema on startup (UNCOMMENT FOR FRESH START)
    # cur.execute("DROP TABLE IF EXISTS password_reset_tokens CASCADE")
    # cur.execute("DROP TABLE IF EXISTS conversations CASCADE")
    # cur.execute("DROP TABLE IF EXISTS session_state CASCADE")
    # cur.execute("DROP TABLE IF EXISTS mood_tracking CASCADE")
    # cur.execute("DROP TABLE IF EXISTS users CASCADE")
    
    # Create users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id VARCHAR(255) PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            full_name VARCHAR(255),
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    """)
    
    # Create password_reset_tokens table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id SERIAL PRIMARY KEY,
            user_id VARCHAR(255) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token VARCHAR(255) UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            used BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create conversations table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id SERIAL PRIMARY KEY,
            user_id VARCHAR(255) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            user_message TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            intent VARCHAR(100),
            confidence FLOAT,
            cbt_technique VARCHAR(255),
            mood_score INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create session_state table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS session_state (
            user_id VARCHAR(255) PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            previous_intent VARCHAR(100),
            previous_mood_score INTEGER,
            conversation_count INTEGER DEFAULT 0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create mood_tracking table for analytics
    cur.execute("""
        CREATE TABLE IF NOT EXISTS mood_tracking (
            id SERIAL PRIMARY KEY,
            user_id VARCHAR(255) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            mood_score INTEGER,
            intent VARCHAR(100),
            tracked_date DATE DEFAULT CURRENT_DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create indexes
    cur.execute("CREATE INDEX IF NOT EXISTS idx_user_email ON users(email)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON conversations(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON conversations(created_at)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_intent ON conversations(intent)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_mood_user ON mood_tracking(user_id, tracked_date)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reset_token ON password_reset_tokens(token)")
    
    conn.commit()
    cur.close()
    conn.close()
    print("[OK] Database initialized successfully!")

def save_conversation(user_id, user_message, bot_response, intent, confidence, cbt_technique, mood_score):
    """Save conversation to database"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO conversations 
        (user_id, user_message, bot_response, intent, confidence, cbt_technique, mood_score)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (user_id, user_message, bot_response, intent, confidence, cbt_technique, mood_score))
    
    # Also save to mood tracking
    cur.execute("""
        INSERT INTO mood_tracking (user_id, mood_score, intent)
        VALUES (%s, %s, %s)
    """, (user_id, mood_score, intent))
    
    conn.commit()
    cur.close()
    conn.close()

def get_session_state(user_id):
    """Get user's session state"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM session_state WHERE user_id = %s", (user_id,))
    state = cur.fetchone()
    
    if not state:
        cur.execute("""
            INSERT INTO session_state (user_id, previous_intent, previous_mood_score, conversation_count)
            VALUES (%s, %s, %s, %s)
            RETURNING *
        """, (user_id, 'general', 5, 0))
        state = cur.fetchone()
        conn.commit()
    
    cur.close()
    conn.close()
    return dict(state)

def update_session_state(user_id, intent, mood_score):
    """Update user's session state"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        UPDATE session_state 
        SET previous_intent = %s, 
            previous_mood_score = %s,
            conversation_count = conversation_count + 1,
            last_updated = CURRENT_TIMESTAMP
        WHERE user_id = %s
    """, (intent, mood_score, user_id))
    
    conn.commit()
    cur.close()
    conn.close()

def get_conversation_history(user_id, limit=20):
    """Get user's conversation history"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT id, user_message, bot_response, intent, mood_score, created_at
        FROM conversations 
        WHERE user_id = %s 
        ORDER BY created_at DESC 
        LIMIT %s
    """, (user_id, limit))
    
    history = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(row) for row in history]

def get_mood_trend(user_id, days=7):
    """Get mood trend for last N days"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            tracked_date::text as date,
            AVG(mood_score)::int as mood_score,
            (SELECT intent FROM mood_tracking mt2 
             WHERE mt2.user_id = %s AND mt2.tracked_date = mood_tracking.tracked_date 
             GROUP BY intent ORDER BY COUNT(*) DESC LIMIT 1) as intent
        FROM mood_tracking
        WHERE user_id = %s 
        AND tracked_date >= CURRENT_DATE - INTERVAL '%s days'
        GROUP BY tracked_date
        ORDER BY tracked_date
    """, (user_id, user_id, days))
    
    trends = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(row) for row in trends]

def get_user_stats(user_id):
    """Get user statistics"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # Get total conversations
    cur.execute("""
        SELECT COUNT(*) as total, AVG(mood_score)::float as avg_mood
        FROM conversations 
        WHERE user_id = %s
    """, (user_id,))
    stats = cur.fetchone()
    
    # Get most common emotion
    cur.execute("""
        SELECT intent, COUNT(*) as count
        FROM conversations 
        WHERE user_id = %s AND intent NOT IN ('greet', 'general')
        GROUP BY intent
        ORDER BY count DESC
        LIMIT 1
    """, (user_id,))
    emotion = cur.fetchone()
    
    cur.close()
    conn.close()
    
    return {
        'total_conversations': stats['total'] if stats else 0,
        'average_mood': round(stats['avg_mood'], 1) if stats and stats['avg_mood'] else 5.0,
        'most_common_emotion': emotion['intent'] if emotion else 'none'
    }

# User Management Functions
def create_user(user_id: str, email: str, hashed_password: str, full_name: str = None):
    """Create a new user"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO users (id, email, hashed_password, full_name)
            VALUES (%s, %s, %s, %s)
        """, (user_id, email, hashed_password, full_name))
        
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        return False
    finally:
        cur.close()
        conn.close()

def get_user_by_email(email: str):
    """Get user by email"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    
    cur.close()
    conn.close()
    return dict(user) if user else None

def get_user_by_id(user_id: str):
    """Get user by ID"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cur.fetchone()
    
    cur.close()
    conn.close()
    return dict(user) if user else None

def update_user_login_time(user_id: str):
    """Update user's last login time"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        UPDATE users 
        SET last_login = CURRENT_TIMESTAMP 
        WHERE id = %s
    """, (user_id,))
    
    conn.commit()
    cur.close()
    conn.close()

def update_user_profile(user_id: str, full_name: str = None):
    """Update user profile"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    if full_name is not None:
        cur.execute("""
            UPDATE users 
            SET full_name = %s 
            WHERE id = %s
        """, (full_name, user_id))
    else:
        return False
    
    conn.commit()
    cur.close()
    conn.close()
    return True

def update_user_password(user_id: str, new_hashed_password: str):
    """Update user password"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        UPDATE users 
        SET hashed_password = %s 
        WHERE id = %s
    """, (new_hashed_password, user_id))
    
    conn.commit()
    cur.close()
    conn.close()
    return True

def create_password_reset_token(user_id: str, token: str, expires_at):
    """Create a password reset token"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO password_reset_tokens (user_id, token, expires_at)
        VALUES (%s, %s, %s)
    """, (user_id, token, expires_at))
    
    conn.commit()
    cur.close()
    conn.close()

def get_password_reset_token(token: str):
    """Get password reset token"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT * FROM password_reset_tokens 
        WHERE token = %s AND used = FALSE AND expires_at > CURRENT_TIMESTAMP
    """, (token,))
    
    token_data = cur.fetchone()
    cur.close()
    conn.close()
    return dict(token_data) if token_data else None

def mark_password_reset_token_used(token: str):
    """Mark password reset token as used"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        UPDATE password_reset_tokens 
        SET used = TRUE 
        WHERE token = %s
    """, (token,))
    
    conn.commit()
    cur.close()
    conn.close()

# Analytics Functions
def get_mood_timeline(user_id: str, start_date: str = None, end_date: str = None):
    """Get mood timeline data for charts"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    query = """
        SELECT 
            tracked_date::text as date,
            AVG(mood_score)::int as mood_score,
            (SELECT intent FROM mood_tracking mt2 
             WHERE mt2.user_id = %s AND mt2.tracked_date = mood_tracking.tracked_date 
             GROUP BY intent ORDER BY COUNT(*) DESC LIMIT 1) as intent
        FROM mood_tracking
        WHERE user_id = %s
    """
    params = [user_id, user_id]
    
    if start_date:
        query += " AND tracked_date >= %s"
        params.append(start_date)
    if end_date:
        query += " AND tracked_date <= %s"
        params.append(end_date)
    
    query += " GROUP BY tracked_date ORDER BY tracked_date"
    
    cur.execute(query, tuple(params))
    results = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(row) for row in results]

def get_emotion_distribution(user_id: str, start_date: str = None, end_date: str = None):
    """Get emotion distribution for pie/bar charts"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    query = """
        SELECT 
            intent as emotion,
            COUNT(*) as count
        FROM conversations
        WHERE user_id = %s AND intent NOT IN ('greet', 'general')
    """
    params = [user_id]
    
    if start_date:
        query += " AND DATE(created_at) >= %s"
        params.append(start_date)
    if end_date:
        query += " AND DATE(created_at) <= %s"
        params.append(end_date)
    
    query += " GROUP BY intent ORDER BY count DESC"
    
    cur.execute(query, tuple(params))
    results = cur.fetchall()
    
    # Calculate total and percentages
    total = sum(row['count'] for row in results)
    distribution = []
    for row in results:
        count = row['count']
        percentage = (count / total * 100) if total > 0 else 0
        distribution.append({
            'emotion': row['emotion'],
            'count': count,
            'percentage': round(percentage, 1)
        })
    
    cur.close()
    conn.close()
    return distribution

def get_daily_summary(user_id: str, days: int = 30):
    """Get daily mood summaries"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            DATE(created_at)::text as date,
            AVG(mood_score)::float as average_mood,
            COUNT(*) as conversation_count,
            (SELECT intent FROM conversations c2 
             WHERE c2.user_id = %s AND DATE(c2.created_at) = DATE(conversations.created_at)
             GROUP BY intent ORDER BY COUNT(*) DESC LIMIT 1) as dominant_emotion
        FROM conversations
        WHERE user_id = %s
        AND created_at >= CURRENT_DATE - INTERVAL '%s days'
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at) DESC
        LIMIT 30
    """, (user_id, user_id, days))
    
    results = cur.fetchall()
    cur.close()
    conn.close()
    
    return [{
        'period': 'daily',
        'date': row['date'],
        'average_mood': round(row['average_mood'], 1),
        'conversation_count': row['conversation_count'],
        'dominant_emotion': row['dominant_emotion'] or 'general'
    } for row in results]

def get_weekly_summary(user_id: str, weeks: int = 12):
    """Get weekly mood summaries"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            DATE_TRUNC('week', created_at)::text as week_start,
            AVG(mood_score)::float as average_mood,
            COUNT(*) as conversation_count,
            (SELECT intent FROM conversations c2 
             WHERE c2.user_id = %s AND DATE_TRUNC('week', c2.created_at) = DATE_TRUNC('week', conversations.created_at)
             GROUP BY intent ORDER BY COUNT(*) DESC LIMIT 1) as dominant_emotion
        FROM conversations
        WHERE user_id = %s
        AND created_at >= CURRENT_DATE - INTERVAL '%s weeks'
        GROUP BY DATE_TRUNC('week', created_at)
        ORDER BY DATE_TRUNC('week', created_at) DESC
        LIMIT 12
    """, (user_id, user_id, weeks))
    
    results = cur.fetchall()
    cur.close()
    conn.close()
    
    return [{
        'period': 'weekly',
        'date': row['week_start'],
        'average_mood': round(row['average_mood'], 1),
        'conversation_count': row['conversation_count'],
        'dominant_emotion': row['dominant_emotion'] or 'general'
    } for row in results]

def get_monthly_summary(user_id: str, months: int = 12):
    """Get monthly mood summaries"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            DATE_TRUNC('month', created_at)::text as month_start,
            AVG(mood_score)::float as average_mood,
            COUNT(*) as conversation_count,
            (SELECT intent FROM conversations c2 
             WHERE c2.user_id = %s AND DATE_TRUNC('month', c2.created_at) = DATE_TRUNC('month', conversations.created_at)
             GROUP BY intent ORDER BY COUNT(*) DESC LIMIT 1) as dominant_emotion
        FROM conversations
        WHERE user_id = %s
        AND created_at >= CURRENT_DATE - INTERVAL '%s months'
        GROUP BY DATE_TRUNC('month', created_at)
        ORDER BY DATE_TRUNC('month', created_at) DESC
        LIMIT 12
    """, (user_id, months))
    
    results = cur.fetchall()
    cur.close()
    conn.close()
    
    return [{
        'period': 'monthly',
        'date': row['month_start'],
        'average_mood': round(row['average_mood'], 1),
        'conversation_count': row['conversation_count'],
        'dominant_emotion': row['dominant_emotion'] or 'general'
    } for row in results]

def get_conversation_statistics(user_id: str, start_date: str = None, end_date: str = None):
    """Get conversation frequency and duration statistics"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    query = """
        SELECT 
            COUNT(*) as total_conversations,
            COUNT(*) * 2 as total_messages,
            EXTRACT(EPOCH FROM (MAX(created_at) - MIN(created_at))) / 60.0 as total_duration_minutes
        FROM conversations
        WHERE user_id = %s
    """
    params = [user_id]
    
    if start_date:
        query += " AND DATE(created_at) >= %s"
        params.append(start_date)
    if end_date:
        query += " AND DATE(created_at) <= %s"
        params.append(end_date)
    
    cur.execute(query, tuple(params))
    stats = cur.fetchone()
    
    # Get most active day
    cur.execute("""
        SELECT 
            TO_CHAR(created_at, 'Day') as day_name,
            COUNT(*) as count
        FROM conversations
        WHERE user_id = %s
        GROUP BY TO_CHAR(created_at, 'Day')
        ORDER BY count DESC
        LIMIT 1
    """, (user_id,))
    active_day = cur.fetchone()
    
    # Get most active hour
    cur.execute("""
        SELECT 
            EXTRACT(HOUR FROM created_at)::int as hour,
            COUNT(*) as count
        FROM conversations
        WHERE user_id = %s
        GROUP BY EXTRACT(HOUR FROM created_at)
        ORDER BY count DESC
        LIMIT 1
    """, (user_id,))
    active_hour = cur.fetchone()
    
    # Calculate conversations per day
    days_diff = 1
    if start_date and end_date:
        cur.execute("SELECT %s::date - %s::date as days", (end_date, start_date))
        days_result = cur.fetchone()
        if days_result:
            days_diff = max(1, days_result['days'] or 1)
    
    total_conv = stats['total_conversations'] or 0
    total_duration = stats['total_duration_minutes'] or 0
    avg_duration = total_duration / total_conv if total_conv > 0 else 0
    
    cur.close()
    conn.close()
    
    return {
        'total_conversations': total_conv,
        'total_messages': stats['total_messages'] or 0,
        'average_duration_minutes': round(avg_duration, 1),
        'conversations_per_day': round(total_conv / days_diff, 2) if days_diff > 0 else 0,
        'most_active_day': active_day['day_name'].strip() if active_day else 'N/A',
        'most_active_hour': int(active_hour['hour']) if active_hour else 12
    }

def get_risk_indicators(user_id: str, days: int = 30):
    """Calculate mental health risk indicators"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # Get recent mood data
    cur.execute("""
        SELECT 
            AVG(mood_score)::float as avg_mood,
            MIN(mood_score)::int as min_mood,
            COUNT(*) as conversation_count
        FROM conversations
        WHERE user_id = %s
        AND created_at >= CURRENT_DATE - INTERVAL '%s days'
    """, (user_id, days))
    
    recent_stats = cur.fetchone()
    
    # Get crisis mentions
    cur.execute("""
        SELECT COUNT(*) as crisis_count
        FROM conversations
        WHERE user_id = %s
        AND (intent = 'crisis' OR user_message ILIKE ANY(ARRAY['%suicide%', '%kill myself%', '%want to die%', '%end my life%']))
        AND created_at >= CURRENT_DATE - INTERVAL '%s days'
    """, (user_id, days))
    
    crisis_data = cur.fetchone()
    
    # Get declining trend
    cur.execute("""
        WITH daily_moods AS (
            SELECT 
                DATE(created_at) as date,
                AVG(mood_score)::float as avg_mood
            FROM conversations
            WHERE user_id = %s
            AND created_at >= CURRENT_DATE - INTERVAL '%s days'
            GROUP BY DATE(created_at)
            ORDER BY DATE(created_at)
        )
        SELECT 
            (SELECT avg_mood FROM daily_moods ORDER BY date LIMIT 1) as first_avg,
            (SELECT avg_mood FROM daily_moods ORDER BY date DESC LIMIT 1) as last_avg
    """, (user_id, days))
    
    trend_data = cur.fetchone()
    
    cur.close()
    conn.close()
    
    indicators = []
    
    # Low mood indicator
    avg_mood = recent_stats['avg_mood'] or 5.0
    if avg_mood < 3:
        level = "high"
    elif avg_mood < 5:
        level = "medium"
    else:
        level = "low"
    indicators.append({
        'indicator': 'Average Mood',
        'level': level,
        'value': avg_mood,
        'description': f'Average mood score: {avg_mood:.1f}/10'
    })
    
    # Crisis mentions
    crisis_count = crisis_data['crisis_count'] or 0
    if crisis_count > 0:
        level = "high"
    else:
        level = "low"
    indicators.append({
        'indicator': 'Crisis Mentions',
        'level': level,
        'value': float(crisis_count),
        'description': f'{crisis_count} crisis-related conversations'
    })
    
    # Declining trend
    first_avg = trend_data['first_avg'] or 5.0
    last_avg = trend_data['last_avg'] or 5.0
    decline = first_avg - last_avg
    if decline > 2:
        level = "high"
    elif decline > 1:
        level = "medium"
    else:
        level = "low"
    indicators.append({
        'indicator': 'Mood Decline',
        'level': level,
        'value': decline,
        'description': f'Mood decreased by {decline:.1f} points'
    })
    
    # Conversation frequency (isolation risk)
    conv_count = recent_stats['conversation_count'] or 0
    days_active = max(1, days)
    conv_per_day = conv_count / days_active
    if conv_per_day < 0.1:
        level = "medium"
    elif conv_per_day < 0.5:
        level = "low"
    else:
        level = "low"
    indicators.append({
        'indicator': 'Engagement Level',
        'level': level,
        'value': conv_per_day,
        'description': f'{conv_per_day:.2f} conversations per day'
    })
    
    return indicators

def get_trend_analysis(user_id: str, period: str = "weekly"):
    """Analyze mood trends (improving/declining)"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    if period == "weekly":
        interval = "week"
        limit = 8
    elif period == "monthly":
        interval = "month"
        limit = 6
    else:
        interval = "day"
        limit = 14
    
    cur.execute(f"""
        SELECT 
            DATE_TRUNC('{interval}', created_at)::text as period,
            AVG(mood_score)::float as avg_mood
        FROM conversations
        WHERE user_id = %s
        GROUP BY DATE_TRUNC('{interval}', created_at)
        ORDER BY DATE_TRUNC('{interval}', created_at) DESC
        LIMIT {limit}
    """, (user_id,))
    
    results = cur.fetchall()
    cur.close()
    conn.close()
    
    if len(results) < 2:
        return {
            'period': period,
            'trend_direction': 'stable',
            'change_percentage': 0.0,
            'average_mood_change': 0.0
        }
    
    # Compare first half vs second half
    mid_point = len(results) // 2
    first_half = [r['avg_mood'] for r in results[:mid_point]]
    second_half = [r['avg_mood'] for r in results[mid_point:]]
    
    first_avg = sum(first_half) / len(first_half) if first_half else 5.0
    second_avg = sum(second_half) / len(second_half) if second_half else 5.0
    
    change = second_avg - first_avg
    change_percentage = (change / first_avg * 100) if first_avg > 0 else 0
    
    if change > 0.5:
        direction = "improving"
    elif change < -0.5:
        direction = "declining"
    else:
        direction = "stable"
    
    return {
        'period': period,
        'trend_direction': direction,
        'change_percentage': round(change_percentage, 1),
        'average_mood_change': round(change, 2)
    }

def fetch_conversations_for_period(user_id, days):
    """Fetch conversations for a user in the last N days"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT user_message, bot_response, intent, confidence, cbt_technique, mood_score, created_at
        FROM conversations
        WHERE user_id = %s
        AND created_at >= CURRENT_DATE - INTERVAL '%s days'
        ORDER BY created_at DESC
    """, (user_id, days))

    convs = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(row) for row in convs]

def count_crisis_messages(user_id, days):
    """Count crisis messages for a user in the last N days"""
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT COUNT(*) as count
        FROM conversations
        WHERE user_id = %s
        AND intent = 'crisis'
        AND created_at >= CURRENT_DATE - INTERVAL '%s days'
    """, (user_id, days))

    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0] if result else 0

def last_conversation_timestamp(user_id):
    """Get the timestamp of the last conversation for a user"""
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT MAX(created_at) as last_ts
        FROM conversations
        WHERE user_id = %s
    """, (user_id,))

    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0] if result and result[0] else None
