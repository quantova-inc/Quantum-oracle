# -*- coding: utf-8 -*-
"""The repositories that make up each project's stack, named rather than asked for.

Listing an organisation's repositories is the one question plain git cannot
answer. Every other read in this index goes over git, which has no quota and
needs no account, but there is no git command that says what a project
publishes. So this file says it instead.

The reason it has to is not convenience. The listing used to come from a signed
in command line tool, which meant the reading depended on a credential, and a
credential is the one thing this index must never carry. It is public, it is
cloned, and a token inside it becomes everybody's token. The anonymous route is
open to anyone but allows sixty questions an hour against more than a hundred
listings, so a run reached its limit partway through and every chain after it
was withheld for a partial read. A reader saw an empty board and no reason.

Naming the repositories fixes both. There is no credential because nothing is
asked, there is no quota because nothing is asked, and the list is in the
repository where anybody can check it against the organisation themselves. A
pinned listing is a complete reading of a known set rather than a truncated
reading of an unknown one, so it passes the gate that a throttle fails.

What it costs is discovery. A repository published after a pin was taken is not
in it. The anonymous listing is still used where the quota allows, and anything
it finds beyond the pin is read and reported, so the pin is a floor and not a
ceiling. Each entry carries the date it was taken so a stale one is visible.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.

# org -> {"taken": date the listing was recorded,
#         "repos": [[full name, description, is a fork], ...]}
#
# Filled by quantum_harvest.py from a run that had the listing, and checked
# against the organisation by anyone who wants to.
ORGS = {}

try:
    from quantum_pinned_data import ORGS as _DATA
    ORGS.update(_DATA)
except ImportError:
    pass


def repos(org):
    """The pinned listing for one organisation, in org_repos shape."""
    hit = ORGS.get((org or "").lower())
    if not hit:
        return None
    return [tuple(r) for r in hit.get("repos") or []]


def taken(org):
    """When the pinned listing was recorded, so a stale one can be seen."""
    hit = ORGS.get((org or "").lower())
    return hit.get("taken") if hit else None


def covered():
    """Every organisation this file speaks for."""
    return sorted(ORGS)
