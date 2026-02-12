# ============================================================
# Research Agent - Searches and analyzes information
# ============================================================

from typing import Any, Dict, List, Optional
from agents.base_agent import BaseAgent


class ResearchAgent(BaseAgent):
    """
    Agent specialized in searching and analyzing information.
    Uses web search, document reading, and data analysis tools.
    """

    def _setup(self):
        """Initialize research-specific settings."""
        agent_config = self.config.get("agents", {}).get("research_agent", {})
        self.max_retries = agent_config.get("max_retries", 3)
        self.timeout = agent_config.get("timeout", 120)
        self.sources: List[str] = []

    def run(self, task: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a research task.

        Args:
            task: The research question or topic.
            **kwargs: Additional arguments like 'sources', 'depth'.

        Returns:
            Dict containing research results and sources.
        """
        self.logger.info(f"Starting research task: {task}")
        depth = kwargs.get("depth", "standard")

        # Step 1: Search for information
        search_results = self._search(task)

        # Step 2: Analyze and synthesize
        analysis = self._analyze(search_results, depth=depth)

        # Step 3: Store in memory
        result = {
            "task": task,
            "findings": analysis,
            "sources": self.sources,
            "depth": depth,
        }
        self.add_to_memory({"role": "research", "content": result})

        self.logger.info(f"Research completed. Found {len(self.sources)} sources.")
        return result

    def _search(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for information using registered tools.

        Args:
            query: The search query.

        Returns:
            List of search results.
        """
        results = []
        if "web_search" in self.tools:
            try:
                web_results = self.execute_tool("web_search", query=query)
                results.extend(web_results)
            except Exception as e:
                self.logger.error(f"Web search failed: {e}")

        if "document_reader" in self.tools:
            try:
                doc_results = self.execute_tool("document_reader", query=query)
                results.extend(doc_results)
            except Exception as e:
                self.logger.error(f"Document reader failed: {e}")

        return results

    def _analyze(self, data: List[Dict[str, Any]], depth: str = "standard") -> str:
        """
        Analyze and synthesize research data.

        Args:
            data: Raw research data.
            depth: Analysis depth ('quick', 'standard', 'deep').

        Returns:
            Synthesized analysis string.
        """
        if not data:
            return "No data found for analysis."

        # Placeholder for LLM-based analysis
        summary = f"Analyzed {len(data)} sources at '{depth}' depth."
        self.sources = [d.get("source", "unknown") for d in data if "source" in d]

        return summary

    def search_and_summarize(self, query: str, max_results: int = 5) -> str:
        """
        Quick search and summarize convenience method.

        Args:
            query: The search query.
            max_results: Maximum number of results to summarize.

        Returns:
            Summarized findings.
        """
        result = self.run(query, depth="quick")
        return result.get("findings", "No findings.")
