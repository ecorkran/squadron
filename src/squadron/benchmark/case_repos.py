"""One checkout per project: the map every benchmark command reads a case's repository from.

``--repo`` is given once per project. A case names its project, never a path, so each command
resolves the case's checkout here. The map is checked before any dispatch (slice 428 D12).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path

from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.identity import derive_project_id

REPO_FLAG = "--repo"

ProjectIdOf = Callable[[Path], str]


class CaseReposError(Exception):
    """A ``--repo`` map that cannot serve the cases: a project twice, or a project unmatched."""


def derive_project_id_value(path: Path) -> str:
    """The stable project id of the checkout at *path* (``metrology.identity``)."""
    return derive_project_id(str(path)).value


class CaseRepos:
    """The checkout of each project, from the ``--repo`` paths given."""

    def __init__(self, checkouts: Mapping[str, Path]) -> None:
        self._checkouts = dict(checkouts)

    @classmethod
    def from_paths(
        cls, paths: Sequence[Path], project_id_of: ProjectIdOf = derive_project_id_value
    ) -> CaseRepos:
        """Map each path's project id to the path; two paths of one project are refused."""
        checkouts: dict[str, Path] = {}
        for path in paths:
            project = project_id_of(path)
            if project in checkouts:
                raise CaseReposError(
                    f"{REPO_FLAG} is given twice for project {project}: "
                    f"{checkouts[project]} and {path}; give one checkout per project"
                )
            checkouts[project] = path
        return cls(checkouts)

    @property
    def first_checkout(self) -> Path:
        """The first ``--repo`` given: the user's own checkout, for a case with no project here.

        A public case belongs to someone else's project, so no ``--repo`` matches it; its leak
        rules still protect the user's checkout.
        """
        for path in self._checkouts.values():
            return path
        raise CaseReposError(f"no {REPO_FLAG} given")

    @property
    def projects(self) -> frozenset[str]:
        return frozenset(self._checkouts)

    def checkout_for(self, case: BenchmarkCase) -> Path:
        """The checkout of *case*'s project, or an error naming the project."""
        project = case.project_id.value
        try:
            return self._checkouts[project]
        except KeyError:
            raise CaseReposError(
                f"case {case.case_id} belongs to project {project}, which no {REPO_FLAG} "
                f"given matches; pass {REPO_FLAG} PATH for it"
            ) from None

    def refuse_unmatched(self, cases: Iterable[BenchmarkCase]) -> None:
        """Raise ``CaseReposError`` for the first case whose project has no checkout."""
        for case in cases:
            self.checkout_for(case)
