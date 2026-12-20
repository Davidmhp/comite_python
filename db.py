import psycopg2
from contextlib import contextmanager
import config


class Database:
    """Clase que encapsula la conexión y las operaciones contra PostgreSQL."""

    def __init__(self, user, password, host=None, port=None, dbname=None, schema=None):
        self._host = host or config.DB_HOST
        self._port = port or config.DB_PORT
        self._dbname = dbname or config.DB_NAME
        self._schema = schema or config.DB_SCHEMA
        self._user = user

        self._conn = psycopg2.connect(
            host=self._host,
            port=self._port,
            dbname=self._dbname,
            user=user,
            password=password,
        )
        self._conn.autocommit = True
        with self._conn.cursor() as cur:
            cur.execute(f"SET search_path TO {self._schema}, public;")

    @property
    def connection(self):
        return self._conn

    def execute(self, sql, params=None):
        with self._conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.rowcount

    def fetch_one(self, sql, params=None):
        with self._conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()

    def fetch_all(self, sql, params=None):
        with self._conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()

    def insert_returning(self, sql, params=None):
        with self._conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()[0]

    @contextmanager
    def transaction(self):
        old_autocommit = self._conn.autocommit
        self._conn.autocommit = False
        try:
            yield self
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise
        finally:
            self._conn.autocommit = old_autocommit

    def close(self):
        if self._conn:
            self._conn.close()