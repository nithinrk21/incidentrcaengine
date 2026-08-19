from __future__ import annotations

from contextlib import AbstractContextManager
from typing import Any

from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError, ServiceUnavailable

from app.config import Settings


class DatabaseConnectionError(RuntimeError):
    """Raised when the graph database is unavailable."""


class Neo4jDatabase(AbstractContextManager["Neo4jDatabase"]):
    def __init__(self, settings: Settings) -> None:
        self._driver = GraphDatabase.driver(
            settings.cognodb_uri,
            auth=(settings.cognodb_username, settings.cognodb_password),
        )

    def verify(self) -> None:
        try:
            self._driver.verify_connectivity()
        except (Neo4jError, ServiceUnavailable) as exc:
            raise DatabaseConnectionError(self._format_connection_error(exc)) from exc

    def execute_read(self, query: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        try:
            with self._driver.session() as session:
                result = session.execute_read(self._run_query, query, parameters or {})
                return list(result)
        except (Neo4jError, ServiceUnavailable) as exc:
            raise DatabaseConnectionError(self._format_connection_error(exc)) from exc

    def execute_write(self, query: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        try:
            with self._driver.session() as session:
                result = session.execute_write(self._run_query, query, parameters or {})
                return list(result)
        except (Neo4jError, ServiceUnavailable) as exc:
            raise DatabaseConnectionError(self._format_connection_error(exc)) from exc

    @staticmethod
    def _run_query(tx: Any, query: str, parameters: dict[str, Any]) -> list[dict[str, Any]]:
        records = tx.run(query, parameters)
        return [record.data() for record in records]

    def close(self) -> None:
        self._driver.close()

    def __exit__(self, exc_type: object, exc: object, exc_tb: object) -> None:
        self.close()

    @staticmethod
    def _format_connection_error(exc: Exception) -> str:
        messages: list[str] = []
        current: Exception | None = exc
        while current is not None:
            messages.append(str(current))
            current = current.__cause__ if isinstance(current.__cause__, Exception) else None

        combined = " | ".join(messages).lower()
        if "certificate verify failed" in combined or "certificate has expired" in combined:
            return (
                "Unable to connect to CognoDB because TLS certificate verification failed. "
                "If your CognoDB instance requires relaxed certificate checks, switch the URI "
                "from 'bolt+s://' to 'bolt+ssc://' in .env and try again."
            )

        return "Unable to connect to CognoDB."
