import re
import time

def extract_text(response) -> str:
    content = response.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict):
                parts.append(part.get("text", ""))
            else:
                parts.append(str(part))
        return "".join(parts)
    return str(content)


def invoke_with_retry(llm, prompt, max_retries: int = 5, default_wait: float = 20.0):
    last_error = None
    for attempt in range(max_retries):
        try:
            return llm.invoke(prompt)
        except Exception as e:
            error_text = str(e)
            is_rate_limit = "429" in error_text or "RESOURCE_EXHAUSTED" in error_text
            if not is_rate_limit:
                raise
 
            last_error = e
            match = re.search(r"retry in ([\d.]+)s", error_text)
            wait_seconds = float(match.group(1)) + 1 if match else default_wait * (attempt + 1)

            time.sleep(wait_seconds)
 
    raise last_error