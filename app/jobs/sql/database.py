from langchain_community.utilities import SQLDatabase


class Database:
    """Wrapper for SQLite database using LangChain's SQLDatabase utility."""

    def __init__(self, db_path: str):
        """
        Initialize the Database class.

        Args:
            db_path (str): Path to the SQLite database file.
        """
        self.db_path = db_path
        self.dialect = "sqlite"

    def connect_db(self) -> SQLDatabase:
        """
        Connect to the SQLite database.

        Returns:
            SQLDatabase: LangChain SQLDatabase instance for executing queries.
        """
        uri = f"sqlite:///{self.db_path}"
        return SQLDatabase.from_uri(uri)
