"""NewsAgent: collect, filter and store car news articles."""

from .models import Article
from .pipeline import RunResult, run

__all__ = ["Article", "RunResult", "run"]
