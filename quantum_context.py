# -*- coding: utf-8 -*-
"""The exclusions every reader in this index has to share.

Three of the ten fixes already made were applied in one module and not the
others, and an audit walked straight through the gaps. The hash reader learned
to skip vendored code and the evidence filter never did, so a chain that
vendors a library containing Dilithium was published as running Dilithium on
mainnet. The rules belong in one place that every reader imports.

Nothing here decides what a scheme is. It decides where a claim is allowed to
come from, which is a separate question and the one that was being answered
inconsistently.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import re

# Code that is present but is not this project's running implementation.
# A vendored library is somebody else's code sitting in the tree, a test
# fixture is input to a test, and a fuzzing corpus is noise by design. A
# chain vendoring a crypto library for one curve gets the whole library
# including schemes it never calls.
# Somebody else's code, or data rather than code. Nothing here is this
# project's own work and nothing here runs on its network.
NOT_OURS = re.compile(
    r"(^|/)(vendor|third_party|thirdparty|external|node_modules|\.yarn|"
    r"target|dist|out|generated|bindings|"
    r"testdata|test_data|fixtures?|corpus|kat|katfiles|vectors?|"
    r"record-files|record_files|"
    r"docs?|doc|website|site)(/|$)"
    r"|\.(md|rst|adoc|html|pdf|po|pot)$"
    # A Java project keeps the input to its tests here, and it is data rather
    # than code however it is spelled. A record stream in one of these, named
    # by a timestamp and holding base64, carried the letters of a broken post
    # quantum scheme inside it and was published as a finding about the chain.
    r"|(^|/)src/test/resources(/|$)", re.I)

# This project's own code, but exercising rather than running. A test that
# calls a scheme proves the implementation exists and is reachable, which is
# real evidence and weaker than the implementation itself. Discarding these
# outright threw away a hundred and twenty two files holding confirmed
# findings, including the only place one chain's post quantum access keys
# appear anywhere in its tree. They are carried at reduced weight instead.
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


# A file that carries data rather than instructions. These extensions are read
# at all because manifests use them, and a manifest is the one thing in the set
# that states a real claim about a build. Everything else in these formats is a
# record, a configuration, a translation table, a set of test vectors or a dump
# of chain state, and a scheme name inside one of those is not an
# implementation of it.
#
# Bittensor keeps a 1.4 megabyte snapshot.json of account balances at the root
# of its repository. Base58 spells a great many three letter runs by accident,
# and uov, the multivariate signature scheme, is one of them. The reader found
# it, confirmed it as an identifier standing beside cryptographic work, and
# published it as a signature scheme in the build that network runs, on the
# chain then sitting at the top of the board.
DATA_FORMAT = re.compile(r"\.(json|yaml|yml|xml|toml|lock|sum|csv|tsv|txt)$", re.I)

# The manifests, which declare what a build is made against and are the reason
# those extensions are read at all.
MANIFEST_FILE = re.compile(
    r"(^|/)(go\.(mod|sum)|cargo\.(toml|lock)|package(-lock)?\.json|"
    r"pyproject\.toml|requirements[^/]*\.txt|poetry\.lock|gemfile\.lock|"
    r"pom\.xml|yarn\.lock|pnpm-lock\.yaml|composer\.(json|lock)|"
    r"packages\.config|flake\.lock|cabal\.project(\.freeze)?)$", re.I)


# The same rule again for the two directories a dependency manager installs
# into whose names only mean that when they are capitalised. CocoaPods writes
# a copy of every pod an iOS project depends on into Pods, and Carthage does
# the same next to it. Matched without ignoring case, because a lowercase
# pods directory is an ordinary source directory in a great deal of
# orchestration code and throwing that away would be the opposite mistake.
INSTALLED = re.compile(r"(^|/)(Pods|Carthage)(/|$)")


def data_only(path):
    """Whether this file is a record rather than code, and not a manifest."""
    p = path or ""
    return bool(DATA_FORMAT.search(p)) and not bool(MANIFEST_FILE.search(p))


def ours(path):
    """Whether this file is the project's own code at all."""
    p = path or ""
    return not bool(NOT_OURS.search(p)) and not bool(INSTALLED.search(p))


def exercising(path):
    """Whether it exercises the code rather than being the code."""
    return bool(EXERCISING.search(path or ""))


def weight_for(path, base):
    """What a finding in this file is worth.

    A test naming a scheme is evidence the scheme is implemented and reachable.
    It is not evidence the scheme runs on the network, so it is carried at a
    little over half.
    """
    if not ours(path):
        return 0.0
    return round(base * 0.55, 3) if exercising(path) else base


def negated_near(text, line_no=None, window=1):
    """Whether the scheme is named in order to refuse or defer it.

    Only the line itself and its immediate neighbours are read, because a
    refusal three hundred lines away is about something else.
    """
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
