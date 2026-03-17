"""
Bug Hunter Agents - Uses Groq API + MCP Server for bug detection.

Uses the UNIFIED_ANALYSIS approach from prompts.py.
"""
import json
import time
import re
from groq import Groq

from config import (
    GROQ_API_KEY, GROQ_MODEL,
    MAX_RETRIES, RETRY_BASE_DELAY, PER_REQUEST_DELAY, MCP_SEARCH_TOP_K
)
from mcp_client import MCPClient
from prompts import UNIFIED_ANALYSIS_SYSTEM, UNIFIED_ANALYSIS_PROMPT


class BugHunterAgent:
    def __init__(self, mcp_client=None):
        if not GROQ_API_KEY:
            raise ValueError("GROK_API_KEY not set in .env file")

        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

        self.mcp_client = mcp_client or MCPClient()
        if not self.mcp_client.is_connected:
            self.mcp_client.connect()

        print(f"[Agent] Initialized with Groq model={self.model}")

    def _get_documentation(self, context, code):
        if not self.mcp_client.is_connected:
            self.mcp_client.connect()

        query = context if context else "RDI API bug detection"
        api_calls = re.findall(r'rdi\.(\w+)\(\)', code or "")
        if api_calls:
            query += " " + " ".join(set(api_calls[:3]))

        docs = self.mcp_client.search_documents(query)
        if not docs:
            return "No documentation retrieved."

        doc_texts = []
        for i, doc in enumerate(docs[:MCP_SEARCH_TOP_K]):
            text = doc.get("text", str(doc)) if isinstance(doc, dict) else str(doc)
            score = doc.get("score", 0.0) if isinstance(doc, dict) else 0.0
            doc_texts.append(f"[Doc {i+1} (score={score:.3f})]: {text[:300]}")

        return "\n\n".join(doc_texts) if doc_texts else "No documentation retrieved."

    def _number_code_lines(self, code):
        if not code:
            return ""
        lines = code.splitlines()
        return "\n".join(f"{i+1}: {line}" for i, line in enumerate(lines))

    def _call_llm_with_retry(self, system_prompt, user_prompt):
        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"},
                    max_tokens=1024,
                )

                text = response.choices[0].message.content.strip()
                time.sleep(PER_REQUEST_DELAY)

                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                else:
                    print(f"[Agent] Warning: Could not parse JSON: {text[:100]}")
                    return None

            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate" in error_str.lower():
                    retry_match = re.search(r'try again in (\d+(?:\.\d+)?)', error_str.lower())
                    delay = float(retry_match.group(1)) + 1 if retry_match else RETRY_BASE_DELAY * (2 ** attempt)
                    print(f"[Agent] Rate limited (attempt {attempt+1}/{MAX_RETRIES}). Waiting {delay:.0f}s...")
                    time.sleep(delay)
                else:
                    print(f"[Agent] LLM error (attempt {attempt+1}): {error_str[:200]}")
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(2)
                    else:
                        return None
        return None

    def process_item(self, item):
        """
        Input: dict with keys: ID, Context, Code (no Explanation/Correct Code)
        Output: dict with keys: ID, Bug Line, Explanation
        """
        item_id = item.get("ID", "?")
        context = item.get("Context", "")
        code = item.get("Code", "")

        documentation = self._get_documentation(context, code)
        numbered_code = self._number_code_lines(code)
        
        user_prompt = UNIFIED_ANALYSIS_PROMPT.format(
            context=context,
            numbered_code=numbered_code,
            documentation=documentation
        )

        result = self._call_llm_with_retry(UNIFIED_ANALYSIS_SYSTEM, user_prompt)

        if result:
            bug_line = str(result.get("bug_line", "Unknown"))
            explanation = result.get("explanation", "No explanation generated.")
        else:
            bug_line = "Unknown"
            explanation = "Analysis failed (API error or rate limit)."
            print(f"[Agent] WARN: Failed to analyze ID={item_id}")

        return {
            "ID": item_id,
            "Bug Line": bug_line,  # Changed from Bugline to 'Bug Line'
            "Explanation": explanation
        }
