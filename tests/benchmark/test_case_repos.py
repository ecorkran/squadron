"""``CaseRepos``: one checkout per project, and the directory that owns the store (slice 428 D12)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.benchmark import production_deps
from squadron.benchmark.case_repos import CaseRepos, CaseReposError
from squadron.benchmark.grade_services import build_production_grade_services
from squadron.cli.commands.benchmark_common import open_store
from squadron.cli.commands.benchmark_judge import judge_deps
from tests.metrology.test_benchmark_store import make_case

A_PROJECT = "github.com/acme/alpha"
B_PROJECT = "github.com/acme/beta"
PROJECTS = {Path("/repos/a"): A_PROJECT, Path("/repos/b"): B_PROJECT}


def project_of(path: Path) -> str:
    return PROJECTS[path]


def test_each_project_gets_the_path_given_for_it() -> None:
    repos = CaseRepos.from_paths([Path("/repos/a"), Path("/repos/b")], project_of)

    assert repos.checkout_for(make_case(project_value=A_PROJECT)) == Path("/repos/a")
    assert repos.checkout_for(make_case(project_value=B_PROJECT)) == Path("/repos/b")


def test_the_order_of_the_paths_does_not_change_the_checkout_a_case_gets() -> None:
    forward = CaseRepos.from_paths([Path("/repos/a"), Path("/repos/b")], project_of)
    backward = CaseRepos.from_paths([Path("/repos/b"), Path("/repos/a")], project_of)
    case = make_case(project_value=B_PROJECT)

    assert forward.checkout_for(case) == backward.checkout_for(case) == Path("/repos/b")


def test_two_paths_of_one_project_are_refused_naming_the_project_and_both_paths() -> None:
    with pytest.raises(CaseReposError) as refused:
        CaseRepos.from_paths([Path("/repos/a"), Path("/clone/a")], lambda path: A_PROJECT)

    message = str(refused.value)
    assert A_PROJECT in message and "/repos/a" in message and "/clone/a" in message


def test_a_case_of_an_unmatched_project_is_refused_naming_the_case_and_project() -> None:
    repos = CaseRepos.from_paths([Path("/repos/a")], project_of)
    case = make_case(project_value=B_PROJECT)

    with pytest.raises(CaseReposError) as refused:
        repos.checkout_for(case)

    assert case.case_id in str(refused.value) and B_PROJECT in str(refused.value)


def test_refuse_unmatched_checks_every_case_before_returning() -> None:
    repos = CaseRepos.from_paths([Path("/repos/a")], project_of)
    matched, unmatched = make_case(project_value=A_PROJECT), make_case(project_value=B_PROJECT)

    repos.refuse_unmatched([matched])
    with pytest.raises(CaseReposError, match=B_PROJECT):
        repos.refuse_unmatched([matched, unmatched])


def test_the_first_checkout_is_the_first_path_given() -> None:
    repos = CaseRepos.from_paths([Path("/repos/b"), Path("/repos/a")], project_of)

    assert repos.first_checkout == Path("/repos/b")


def _project_dir(root: Path, name: str, store: Path, project: str) -> Path:
    directory = root / name
    directory.mkdir()
    settings = f'"metrology.store_dir" = "{store}"\n"metrology.project_id" = "{project}"\n'
    (directory / ".squadron.toml").write_text(settings, encoding="utf-8")
    return directory


def test_every_command_reads_the_store_from_its_own_directory_not_from_a_repo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``run --repo A --repo B`` and ``judge --repo B --repo A`` use the directory's store."""
    command_store = tmp_path / "command-store"
    command_dir = _project_dir(tmp_path, "command", command_store, "command-project")
    repo_a = _project_dir(tmp_path, "a", tmp_path / "a-store", A_PROJECT)
    repo_b = _project_dir(tmp_path, "b", tmp_path / "b-store", B_PROJECT)
    monkeypatch.setattr(production_deps, "resolve_sq_path", lambda: "/abs/sq")
    monkeypatch.setattr(production_deps, "uv_cache_dir", lambda runner: tmp_path / "uv-cache")
    monkeypatch.setenv("HOME", str(tmp_path))
    projects = {repo_a: A_PROJECT, repo_b: B_PROJECT}
    for order in ([repo_a, repo_b], [repo_b, repo_a]):
        repos = CaseRepos.from_paths(order, projects.__getitem__)

        run = production_deps.build_production_services(command_dir, repos)

        assert run.store.metrology_store.store_dir == command_store
        assert run.command_dir == command_dir
    assert build_production_grade_services(command_dir).store.metrology_store.store_dir == command_store
    assert judge_deps(command_dir).store.metrology_store.store_dir == command_store
    assert open_store(command_dir).metrology_store.store_dir == command_store
