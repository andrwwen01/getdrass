import sqlite3
from typing import Dict, Any, Optional, List
from pathlib import Path
from loguru import logger
import json
from datetime import datetime


class MetadataDatabase:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        storage_config = config.get("data_storage", {})
        
        sqlite_config = storage_config.get("sqlite", {})
        db_path = sqlite_config.get("db_path", "./data/metadata.db")
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.conn = None
        self._connect()
        self._create_tables()
        
        logger.info(f"MetadataDatabase initialized at {self.db_path}")
    
    def _connect(self):
        try:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def _create_tables(self):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS episodes (
                id INTEGER PRIMARY KEY,
                episode_id INTEGER UNIQUE NOT NULL,
                dataset_name TEXT,
                length INTEGER,
                duration REAL,
                created_at TEXT,
                metadata TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                episode_id INTEGER,
                command_text TEXT,
                intent TEXT,
                confidence REAL,
                timestamp TEXT,
                FOREIGN KEY (episode_id) REFERENCES episodes (episode_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trajectories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                episode_id INTEGER,
                trajectory_length INTEGER,
                smoothness REAL,
                jerk REAL,
                created_at TEXT,
                FOREIGN KEY (episode_id) REFERENCES episodes (episode_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT,
                message TEXT,
                timestamp TEXT
            )
        ''')
        
        self.conn.commit()
        logger.debug("Database tables created/verified")
    
    def insert_episode(
        self,
        episode_id: int,
        dataset_name: str,
        length: int,
        duration: float,
        metadata: Optional[Dict[str, Any]] = None
    ):
        cursor = self.conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO episodes (episode_id, dataset_name, length, duration, created_at, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                episode_id,
                dataset_name,
                length,
                duration,
                datetime.now().isoformat(),
                json.dumps(metadata) if metadata else None
            ))
            
            self.conn.commit()
            logger.debug(f"Episode {episode_id} inserted into database")
            
        except sqlite3.IntegrityError:
            logger.warning(f"Episode {episode_id} already exists, updating...")
            cursor.execute('''
                UPDATE episodes
                SET dataset_name = ?, length = ?, duration = ?, metadata = ?
                WHERE episode_id = ?
            ''', (
                dataset_name,
                length,
                duration,
                json.dumps(metadata) if metadata else None,
                episode_id
            ))
            self.conn.commit()
    
    def insert_command(
        self,
        episode_id: int,
        command_text: str,
        intent: str,
        confidence: float
    ):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO commands (episode_id, command_text, intent, confidence, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            episode_id,
            command_text,
            intent,
            confidence,
            datetime.now().isoformat()
        ))
        
        self.conn.commit()
    
    def insert_trajectory(
        self,
        episode_id: int,
        trajectory_length: int,
        smoothness: float,
        jerk: float
    ):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO trajectories (episode_id, trajectory_length, smoothness, jerk, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            episode_id,
            trajectory_length,
            smoothness,
            jerk,
            datetime.now().isoformat()
        ))
        
        self.conn.commit()
    
    def insert_log(self, level: str, message: str):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO logs (level, message, timestamp)
            VALUES (?, ?, ?)
        ''', (
            level,
            message,
            datetime.now().isoformat()
        ))
        
        self.conn.commit()
    
    def get_episode(self, episode_id: int) -> Optional[Dict[str, Any]]:
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT * FROM episodes WHERE episode_id = ?', (episode_id,))
        row = cursor.fetchone()
        
        if row is None:
            return None
        
        return {
            'episode_id': row['episode_id'],
            'dataset_name': row['dataset_name'],
            'length': row['length'],
            'duration': row['duration'],
            'created_at': row['created_at'],
            'metadata': json.loads(row['metadata']) if row['metadata'] else None
        }
    
    def get_all_episodes(self, dataset_name: Optional[str] = None) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        
        if dataset_name:
            cursor.execute('SELECT * FROM episodes WHERE dataset_name = ? ORDER BY episode_id', (dataset_name,))
        else:
            cursor.execute('SELECT * FROM episodes ORDER BY episode_id')
        
        rows = cursor.fetchall()
        
        episodes = []
        for row in rows:
            episodes.append({
                'episode_id': row['episode_id'],
                'dataset_name': row['dataset_name'],
                'length': row['length'],
                'duration': row['duration'],
                'created_at': row['created_at'],
                'metadata': json.loads(row['metadata']) if row['metadata'] else None
            })
        
        return episodes
    
    def get_commands(self, episode_id: int) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT * FROM commands WHERE episode_id = ? ORDER BY timestamp', (episode_id,))
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict[str, Any]:
        cursor = self.conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM episodes')
        episode_count = cursor.fetchone()['count']
        
        cursor.execute('SELECT AVG(length) as avg_length FROM episodes')
        avg_length = cursor.fetchone()['avg_length'] or 0
        
        cursor.execute('SELECT AVG(duration) as avg_duration FROM episodes')
        avg_duration = cursor.fetchone()['avg_duration'] or 0
        
        return {
            'total_episodes': episode_count,
            'average_episode_length': avg_length,
            'average_episode_duration': avg_duration
        }
    
    def close(self):
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def __del__(self):
        self.close()
