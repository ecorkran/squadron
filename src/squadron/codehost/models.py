"""Typed records for code-host entities.

Field names are the architecture's — they are the contract slices 382, 384, and
385 import, so they are not renamed here.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class PullRequestState(StrEnum):
    """Lifecycle state of a pull request.

    GraphQL returns these uppercase; mapping is explicit at the parse boundary
    rather than relying on case coincidence.
    """

    OPEN = "OPEN"
    CLOSED = "CLOSED"
    MERGED = "MERGED"


class RefRole(StrEnum):
    """Which end of a pull request range a ref represents."""

    BASE = "base"
    HEAD = "head"


def pr_key(host: str, owner: str, repository: str, number: int) -> str:
    """How a pull request is written in a marker or a message: ``host/owner/repo#number``.

    The one formatter, so a saved review's PR can be compared with the resolved one by key.
    """
    return f"{host}/{owner}/{repository}#{number}"


@dataclass(frozen=True)
class PullRequestRecord:
    """Identity of a pull request, produced once and passed around after."""

    host: str
    owner: str
    repository: str
    number: int
    base_ref: str
    head_ref: str
    head_sha: str
    url: str

    @property
    def key(self) -> str:
        """Stable identifier for this pull request.

        **Not** safe for a path: it carries ``/`` and ``#`` deliberately, so it
        reads the way a PR is written (``github.com/acme/widgets#83``). Use
        :attr:`path_key` for anything that becomes a filename or directory
        name.
        """
        return pr_key(self.host, self.owner, self.repository, self.number)

    @property
    def path_key(self) -> str:
        """:attr:`key` with path-hostile characters flattened.

        One consumer: the scratch worktree's directory name
        (``ScratchWorktree.__enter__``, 382). It stays fully qualified because
        every repository's worktrees share one root.

        The PR review artifact used this too until slice 926, which moved it to
        its own ``pr-{number}`` stem so a repository-scoped reviews directory
        does not repeat host/owner/repo in every name. The divergence is
        deliberate: nothing reads the pairing (the worktree is removed at run
        end, and ``sweep_orphans`` finds worktrees by lock file), so do not
        route the artifact back through this property.
        """
        return self.key.replace("/", "-").replace("#", "-")


@dataclass(frozen=True)
class ResolvedPullRequest:
    """A record plus the content fields a review needs."""

    record: PullRequestRecord
    title: str
    body: str
    state: PullRequestState
    author_login: str
    base_sha: str
    is_cross_repository: bool
    head_repository: str
    linked_issue_numbers: tuple[int, ...]


@dataclass(frozen=True)
class RepositoryLocator:
    """The repository a target resolved to, and the remote it came from."""

    host: str
    owner: str
    repository: str
    remote_name: str


@dataclass(frozen=True)
class LocalRemote:
    """A git remote and the repository coordinates parsed out of its URL.

    ``host`` is ``None`` when the URL matches no known shape. Such a remote is
    never a candidate for selection, but it is retained so ambiguity messages
    can name it — dropping it silently is the failure mode that guards against.
    """

    name: str
    host: str | None
    owner: str | None
    repository: str | None
    url: str


#: How many characters of a commit sha an operator-facing message shows.
SHA_DISPLAY_LENGTH = 7


def short_sha(sha: str) -> str:
    """A sha as shown in messages: its first ``SHA_DISPLAY_LENGTH`` characters and ``…``."""
    return f"{sha[:SHA_DISPLAY_LENGTH]}…"


@dataclass(frozen=True)
class RefAdjustment:
    """A place where the sha reviewed differs from the sha the host first reported.

    Recorded as data so the command prints it once, and the review artifact can
    name the sha actually reviewed. ``source`` is a phrase for how ``used_sha`` was
    obtained (``fetched by sha``, ``fetched from refs/heads/main``).
    """

    role: RefRole
    reported_sha: str
    used_sha: str
    source: str
    reason: str

    def describe(self) -> str:
        """The one line a command prints for this adjustment."""
        return f"{self.role.value}: {self.reason}; reviewed {short_sha(self.used_sha)} {self.source}"


@dataclass(frozen=True)
class FetchedRange:
    """The result of fetching a pull request's base and head."""

    base_ref: str
    head_ref: str
    base_sha: str
    head_sha: str
    merge_base: str
    diff_range: str
    changed_paths: tuple[str, ...]
    adjustments: tuple[RefAdjustment, ...] = ()


@dataclass(frozen=True)
class ReviewDiscussion:
    """One review comment thread anchored at a file and line."""

    path: str
    line: int
    author_login: str
    body: str
    url: str


@dataclass(frozen=True)
class ThreadDraft:
    """One line comment to open as a thread: a path, a new-side line and a body."""

    path: str
    line: int
    body: str


@dataclass(frozen=True)
class ReviewThread:
    """A review thread as the host reports it, with its first comment's fields.

    ``line`` is ``None`` when the thread is outdated (the host no longer places it).
    """

    id: str
    path: str
    line: int | None
    resolved: bool
    outdated: bool
    author_login: str
    body: str
    url: str


@dataclass(frozen=True)
class PostedReview:
    """A review the host accepted."""

    id: int
    url: str


@dataclass(frozen=True)
class HostComment:
    """A top-level comment on a pull request."""

    id: str
    author_login: str
    body: str
    url: str


@dataclass(frozen=True)
class OperatorIdentity:
    """Who the operator is authenticated as on a given host."""

    host: str
    login: str


@dataclass(frozen=True)
class IssueComment:
    """One comment on an issue. Timestamps are timezone-aware.

    ``by_insider``: its author owns the repository, is a member of its organization or an
    invited collaborator (either may have read access only), or is the signed-in user.
    Anyone else is an outsider.
    """

    author_login: str
    by_insider: bool
    body: str
    created_at: datetime
    last_edited_at: datetime | None


@dataclass(frozen=True)
class IssueSnapshot:
    """An issue as the host reports it now, with the edit history it exposes.

    ``title_renamed_at`` holds the time of each title rename event: an issue title
    carries no ``lastEditedAt``, so the events are the only record of title edits.
    ``by_insider`` is as for ``IssueComment``.
    """

    locator: RepositoryLocator
    number: int
    author_login: str
    by_insider: bool
    title: str
    body: str
    created_at: datetime
    last_edited_at: datetime | None
    comments: tuple[IssueComment, ...]
    title_renamed_at: tuple[datetime, ...]
