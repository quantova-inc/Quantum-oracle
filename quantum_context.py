import re

NOT_OURS = re.compile(
    r"(^|/)(vendor|third_party|thirdparty|external|node_modules|\.yarn|"
    r"target|dist|out|generated|bindings|"
    r"testdata|test_data|fixtures?|corpus|kat|katfiles|vectors?|"
    r"docs?|doc|website|site)(/|$)"
    r"|\.(md|rst|adoc|html|pdf|po|pot)$", re.I)

EXERCISING = re.compile(
    r"(^|/)(tests?|spec|specs|benches?|bench|examples?|example|demo|"
    r"samples?|mocks?|fuzz|fuzzing)(/|$)"
    r"|_test\.[a-z0-9]+$|\.test\.[a-z0-9]+$|_spec\.[a-z0-9]+$"
    r"|(^|/)(test|tests|bench|mock|fuzz|example)[._-]"
    r"|[._-](test|tests|bench|mock|fuzz|spec|example)\.[a-z0-9]+$", re.I)

# A line that names a scheme in order to refuse it. An index reading these as
# adoption publishes the opposite of what the code says.
NEGATED = re.compile(
    r"\b(not|no|never|without|unsupported|unimplemented|deprecat\w*|"
    r"disabl\w*|remov\w*|reject\w*|forbid\w*|denied?|deny|ban\w*|"
    r"todo|fixme|planned|future|upcoming|coming|soon|will be|intend\w*|"
    r"consider\w*|evaluat\w*|propos\w*|draft|rfc|once we|when we)\b", re.I)

# A line that is only a comment, in any of the languages this index reads.
COMMENT_LINE = re.compile(
    r"^\s*(//|#|\*|/\*|\*/|--|;|%|<!--|\"\"\"|'''|\(\*)")

# Code switched off at build time is code that does not run.
DISABLED = re.compile(
    r"//go:build\s+(never|ignore|exclude)|\+build\s+(never|ignore)|"
    r"#if\s+0\b|#ifdef\s+NEVER|@Ignore\b|#\[cfg\(\s*feature\s*=\s*\"[^\"]*\"\s*\)\]"
    r"|\bif\s+false\b|@Deprecated\b|#\[deprecated", re.I)


def ours(path):
    """Whether this file is the project's own code at all."""
    return not bool(NOT_OURS.search(path or ""))


def exercising(path):
    """Whether it exercises the code rather than being the code."""
    return bool(EXERCISING.search(path or ""))


def weight_for(path, base):
    """What a finding in this file is worth."""
    if not ours(path):
        return 0.0
    return round(base * 0.55, 3) if exercising(path) else base


def negated_near(text, line_no=None, window=1):
    """Whether the scheme is named in order to refuse or defer it."""
    if not text:
        return False
    lines = text.splitlines()
    if line_no is None:
        return False
    lo = max(0, line_no - 1 - window)
    hi = min(len(lines), line_no + window)
    return bool(NEGATED.search(" ".join(lines[lo:hi])))


def disabled_near(text, line_no=None, window=6):
    """Whether this code is switched off at build time."""
    if not text:
        return False
    lines = text.splitlines()
    if line_no is None:
        return bool(DISABLED.search(text[:2000]))
    lo = max(0, line_no - 1 - window)
    hi = min(len(lines), line_no + window)
    return bool(DISABLED.search(" ".join(lines[lo:hi])))
