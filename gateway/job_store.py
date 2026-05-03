from gateway.database import DB_PATH


class JobStore:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
