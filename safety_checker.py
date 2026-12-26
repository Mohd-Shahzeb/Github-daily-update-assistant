import os
import re
import tokenize


SECRET_PATTERNS = (
    ("API key", re.compile(r"(?i)(api[_-]?key|gemini[_-]?api[_-]?key)\s*[=:]\s*[^\s]+")),
    ("Password", re.compile(r"(?i)(password|passwd|pwd)\s*[=:]\s*[^\s]+")),
    ("Private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("Generic bearer token", re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]{20,}")),
)


def _check_file_syntax(repo_path, filename):
    file_path = os.path.join(repo_path, filename)
    if not os.path.isfile(file_path) or not filename.endswith(".py"):
        return None

    try:
        with tokenize.open(file_path) as source_file:
            compile(source_file.read(), filename, "exec")
    except (SyntaxError, UnicodeDecodeError) as error:
        line = getattr(error, "lineno", None)
        location = f" at line {line}" if line else ""
        return f"{filename}: Python syntax error{location}: {error}"

    return None


def run_safety_checks(repo_path, files, diff_text):
    """Check changed files for secrets and Python syntax errors."""
    issues = []

    for pattern_name, pattern in SECRET_PATTERNS:
        if pattern.search(diff_text):
            issues.append(f"Potential secret detected: {pattern_name}.")

    checked_files = set()
    for file_info in files:
        filename = file_info["name"]
        if filename in checked_files:
            continue
        checked_files.add(filename)

        syntax_issue = _check_file_syntax(repo_path, filename)
        if syntax_issue:
            issues.append(syntax_issue)

    return {
        "passed": not issues,
        "issues": issues,
    }
