from main import app
from fastapi.testclient import TestClient
from database import init_database, fetch_conversations_for_period, count_crisis_messages
from database import get_db_connection, clear_conversations, save_conversation

client = TestClient(app)
TEST_USER = 'stats_test_user'


def setup_module(module):
    init_database()
    clear_conversations(TEST_USER)


def test_extended_stats_empty():
    r = client.get(f"/stats/extended/{TEST_USER}")
    assert r.status_code == 200
    data = r.json()
    assert 'dominant_emotion' in data
    assert data['analyzed_messages'] == 0 or data['analyzed_messages'] == 0


def test_extended_stats_with_data():
    clear_conversations(TEST_USER)
    save_conversation(TEST_USER, 'I am anxious about work', 'You can try grounding', 'express_anxiety', 0.8, 'grounding', 3)
    save_conversation(TEST_USER, 'Feeling better today', 'Great to hear', 'feeling_better', 0.6, 'positive_reinforce', 7)
    r = client.get(f"/stats/extended/{TEST_USER}")
    assert r.status_code == 200
    data = r.json()
    assert data['analyzed_messages'] >= 2
    assert 'emotion_distribution' in data
    assert 'sentiment_ratio' in data
    assert 'risk_level' in data
