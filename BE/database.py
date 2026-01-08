import sqlite3
import os

# Định vị đường dẫn file DB
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../DB/users.db')

class Database:
    def __init__(self):
        self.db_path = DB_PATH
        self._create_table()

    def get_connection(self):
        """Tạo kết nối đến SQLite"""
        # check_same_thread=False để cho phép nhiều thread cùng truy cập
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _create_table(self):
        """Khởi tạo bảng Users nếu chưa có"""
        # Logic: Connect -> Create Cursor -> Execute SQL -> Commit -> Close
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tạo bảng users với các cột cơ bản
        # password_hash: Lưu chuỗi băm, KHÔNG lưu plaintext
        sql = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cursor.execute(sql)
        conn.commit()
        conn.close()
        print(f"[DB] Database initialized at: {self.db_path}")

    def add_user(self, username, password_hash):
        """Thêm user mới (Dùng cho Register)"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False # Trùng username

    def get_user(self, username):
        """Lấy thông tin user (Dùng cho Login)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT username, password_hash FROM users WHERE username = ?", (username,))
        user = cursor.fetchone() # Trả về tuple (username, hash) hoặc None
        conn.close()
        return user

# Khởi tạo đối tượng DB để các file khác dùng
db_instance = Database()