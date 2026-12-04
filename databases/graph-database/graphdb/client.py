"""Statements for Neo4j, through its Query API: each one is a POST with the statement and its parameters in JSON."""

import base64
import json
import os
import urllib.error
import urllib.request
from typing import Any

from graphdb.errors import StudyError

# The address inside the services network, and the local, throwaway credentials of compose.yaml.
URL = "http://neo4j:7474"
USER = "neo4j"
PASSWORD = "study-local-only"
DATABASE = "neo4j"
# The slowest statement here is a path by trying them all, which the program only runs on small graphs.
TIMEOUT = 300


class Neo4j:
    def __init__(self, url: str | None = None) -> None:
        self.url = (url or os.environ.get("NEO4J_URL") or URL).rstrip("/")
        user = os.environ.get("NEO4J_USER") or USER
        password = os.environ.get("NEO4J_PASSWORD") or PASSWORD
        self.authorization = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()

    def run(self, statement: str, **parameters: Any) -> list[dict[str, Any]]:
        """The rows of a statement, which runs in a transaction of its own: if any part of it fails, nothing is changed."""
        data = self._post(statement, parameters)["data"]
        return [dict(zip(data["fields"], row, strict=True)) for row in data["values"]]

    def plan(self, statement: str, **parameters: Any) -> list[tuple[int, str]]:
        """The operators that the planner chose, from the last one to the first, with the depth of each in the tree.

        The statement does not run.
        """
        operators: list[tuple[int, str]] = []

        def walk(node: dict[str, Any], depth: int) -> None:
            operators.append((depth, node["operatorType"].removesuffix(f"@{DATABASE}")))
            for child in node["children"]:
                walk(child, depth + 1)

        walk(self._post("EXPLAIN " + statement, parameters)["queryPlan"], 0)
        return operators

    def _post(self, statement: str, parameters: dict[str, Any]) -> dict[str, Any]:
        request = urllib.request.Request(
            f"{self.url}/db/{DATABASE}/query/v2",
            json.dumps({"statement": "CYPHER 25 " + statement, "parameters": parameters}).encode(),
            {"Content-Type": "application/json", "Accept": "application/json", "Authorization": self.authorization},
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                answer = json.load(response)
        except urllib.error.HTTPError as error:
            try:
                answer = json.load(error)
            except ValueError:
                answer = {}
            if not answer.get("errors"):
                raise StudyError(f"Neo4j at {self.url} answered with HTTP {error.code}") from error
        except TimeoutError as error:
            raise StudyError(f"Neo4j at {self.url} took more than {TIMEOUT} seconds to answer") from error
        except (OSError, ValueError) as error:
            raise StudyError(
                f"no answer from Neo4j at {self.url} ({error}); ./run starts it, and NEO4J_URL says where another one is"
            ) from error
        # The status says nothing about the statement: an error while it runs comes in the body too.
        if answer.get("errors"):
            raise StudyError(f"Neo4j refused the statement: {answer['errors'][0]['message']}")
        return answer
