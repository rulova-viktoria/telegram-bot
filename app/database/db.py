import csv, json, sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class Database:
    def __init__(self, db_path: str):
        self.db_path=Path(db_path); self.db_path.parent.mkdir(parents=True, exist_ok=True)
    def _connect(self):
        con=sqlite3.connect(self.db_path); con.row_factory=sqlite3.Row; return con
    async def init(self)->None:
        with self._connect() as con:
            con.execute('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, telegram_id INTEGER UNIQUE NOT NULL, username TEXT, first_name TEXT, created_at TEXT NOT NULL)')
            con.execute('CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, telegram_id INTEGER NOT NULL, original_text TEXT NOT NULL, clean_text TEXT NOT NULL, topic TEXT NOT NULL, sentiment TEXT NOT NULL, sentiment_score INTEGER NOT NULL, word_count INTEGER NOT NULL, unique_words INTEGER NOT NULL, links_count INTEGER NOT NULL, exclamation_count INTEGER NOT NULL, question_count INTEGER NOT NULL, keywords_json TEXT NOT NULL, topic_scores_json TEXT NOT NULL, created_at TEXT NOT NULL)')
            con.execute('CREATE INDEX IF NOT EXISTS idx_messages_user ON messages(telegram_id)')
            con.execute('CREATE INDEX IF NOT EXISTS idx_messages_topic ON messages(topic)')
            con.commit()
    async def upsert_user(self, telegram_id:int, username:Optional[str], first_name:Optional[str])->None:
        now=datetime.utcnow().isoformat()
        with self._connect() as con:
            con.execute('INSERT INTO users(telegram_id,username,first_name,created_at) VALUES(?,?,?,?) ON CONFLICT(telegram_id) DO UPDATE SET username=excluded.username, first_name=excluded.first_name',(telegram_id,username,first_name,now)); con.commit()
    async def save_message(self, telegram_id:int, analysis:dict)->int:
        now=datetime.utcnow().isoformat()
        with self._connect() as con:
            cur=con.execute('INSERT INTO messages(telegram_id,original_text,clean_text,topic,sentiment,sentiment_score,word_count,unique_words,links_count,exclamation_count,question_count,keywords_json,topic_scores_json,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(telegram_id,analysis['original_text'],analysis['clean_text'],analysis['topic'],analysis['sentiment'],analysis['sentiment_score'],analysis['word_count'],analysis['unique_words'],analysis['links_count'],analysis['exclamation_count'],analysis['question_count'],json.dumps(analysis['keywords'],ensure_ascii=False),json.dumps(analysis['topic_scores'],ensure_ascii=False),now)); con.commit(); return int(cur.lastrowid)
    async def get_user_stats(self, telegram_id:int)->Dict:
        with self._connect() as con:
            total=con.execute('SELECT COUNT(*) total FROM messages WHERE telegram_id=?',(telegram_id,)).fetchone()['total']
            words=con.execute('SELECT COALESCE(SUM(word_count),0) words, COALESCE(SUM(unique_words),0) unique_words, COALESCE(SUM(links_count),0) links FROM messages WHERE telegram_id=?',(telegram_id,)).fetchone()
            topics=con.execute('SELECT topic, COUNT(*) count FROM messages WHERE telegram_id=? GROUP BY topic ORDER BY count DESC',(telegram_id,)).fetchall()
            sentiments=con.execute('SELECT sentiment, COUNT(*) count FROM messages WHERE telegram_id=? GROUP BY sentiment ORDER BY count DESC',(telegram_id,)).fetchall()
        return {'total':total,'words':words['words'],'unique_words':words['unique_words'],'links':words['links'],'topics':[dict(r) for r in topics],'sentiments':[dict(r) for r in sentiments]}
    async def get_keywords(self, telegram_id:int, limit:int=10)->List[Dict]:
        counter={}
        with self._connect() as con:
            rows=con.execute('SELECT keywords_json FROM messages WHERE telegram_id=?',(telegram_id,)).fetchall()
        for row in rows:
            for item in json.loads(row['keywords_json']):
                counter[item['word']]=counter.get(item['word'],0)+int(item['count'])
        return [{'word':w,'count':c} for w,c in sorted(counter.items(), key=lambda x:x[1], reverse=True)[:limit]]
    async def get_topic_distribution(self, telegram_id:int)->List[Dict]:
        with self._connect() as con:
            rows=con.execute('SELECT topic, COUNT(*) count FROM messages WHERE telegram_id=? GROUP BY topic ORDER BY count DESC',(telegram_id,)).fetchall()
        return [dict(r) for r in rows]
    async def get_history(self, telegram_id:int, limit:int=5)->List[Dict]:
        with self._connect() as con:
            rows=con.execute('SELECT id, original_text, topic, sentiment, created_at FROM messages WHERE telegram_id=? ORDER BY id DESC LIMIT ?',(telegram_id,limit)).fetchall()
        return [dict(r) for r in rows]
    async def clear_user_data(self, telegram_id:int)->int:
        with self._connect() as con:
            cur=con.execute('DELETE FROM messages WHERE telegram_id=?',(telegram_id,)); con.commit(); return cur.rowcount
    async def export_user_csv(self, telegram_id:int)->Optional[str]:
        export_dir=Path('data/exports'); export_dir.mkdir(parents=True, exist_ok=True)
        file_path=export_dir/f"export_{telegram_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        with self._connect() as con:
            rows=con.execute('SELECT id, original_text, clean_text, topic, sentiment, word_count, unique_words, links_count, created_at FROM messages WHERE telegram_id=? ORDER BY id ASC',(telegram_id,)).fetchall()
        if not rows: return None
        with file_path.open('w', encoding='utf-8-sig', newline='') as f:
            writer=csv.writer(f, delimiter=';'); writer.writerow(['id','original_text','clean_text','topic','sentiment','word_count','unique_words','links_count','created_at'])
            for row in rows: writer.writerow([row[col] for col in row.keys()])
        return str(file_path)
