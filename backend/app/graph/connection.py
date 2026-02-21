"""Neo4j driver wrapper — connect, session helper, health check."""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Generator

from neo4j import GraphDatabase, Driver, Session

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class Neo4jConnection:
    """Thin wrapper around the Neo4j Python driver."""

    def __init__(
        self,
        uri: str | None = None,
        user: str | None = None,
        password: str | None = None,
    ) -> None:
        settings = get_settings()
        self._uri = uri or settings.neo4j_uri
        self._user = user or settings.neo4j_username
        self._password = password or settings.neo4j_password
        self._driver: Driver = GraphDatabase.driver(
            self._uri, auth=(self._user, self._password)
        )
        logger.info("Neo4j driver created for %s", self._uri)

    # -- public API ----------------------------------------------------------

    @contextmanager
    def get_session(self, **kwargs) -> Generator[Session, None, None]:
        """Yield a Neo4j session that auto-closes on exit."""
        session = self._driver.session(**kwargs)
        try:
            yield session
        finally:
            session.close()

    def health_check(self) -> bool:
        """Return True if we can reach the database."""
        try:
            self._driver.verify_connectivity()
            return True
        except Exception:
            logger.exception("Neo4j health-check failed")
            return False

    def close(self) -> None:
        """Close the underlying driver."""
        self._driver.close()
        logger.info("Neo4j driver closed")

    # -- dunder helpers ------------------------------------------------------

    def __enter__(self) -> "Neo4jConnection":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
