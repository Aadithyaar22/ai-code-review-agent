import asyncio
import subprocess
from unittest.mock import AsyncMock

import pytest

from reviewer import cli
from reviewer.cli import collect_diff
from reviewer.models import Report


def test_staged_diff_includes_unicode_filename(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "core.quotePath", "true"], cwd=tmp_path, check=True)
    filename = "résumé.py"
    source = "def describe():\n    return 'ready'\n"
    (tmp_path / filename).write_text(source, encoding="utf-8")
    subprocess.run(["git", "add", "--", filename], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)

    targets = collect_diff(staged=True, ref=None, patterns=[])

    assert [(target.path, target.code, target.changed) for target in targets] == [
        (filename, source, {1, 2}),
    ]


def test_staged_diff_preserves_lines_that_look_like_diff_headers(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    filename = "example.py"
    source = 'example = """\n++ b/fake.py\nThis line belongs to example.py\n"""\n'
    (tmp_path / filename).write_text(source, encoding="utf-8")
    subprocess.run(["git", "add", "--", filename], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)

    targets = collect_diff(staged=True, ref=None, patterns=[])

    assert [(target.path, target.code, target.changed) for target in targets] == [
        (filename, source, {1, 2, 3, 4}),
    ]


@pytest.mark.parametrize("diff_option", ["--staged", "--diff"])
def test_empty_diff_still_reviews_explicit_file(tmp_path, monkeypatch, diff_option):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = "value = 42\n"
    (tmp_path / "example.py").write_text(source, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    review = AsyncMock(return_value=Report(target="example.py"))
    monkeypatch.setattr(cli, "review_source", review)

    args = cli.build_parser().parse_args(["example.py", diff_option])

    assert asyncio.run(cli.run(args)) == 0
    review.assert_awaited_once()
    assert review.await_args.args[:2] == ("example.py", source)
    assert review.await_args.kwargs["changed"] is None


def test_empty_staged_diff_alone_exits_cleanly(tmp_path, monkeypatch, capsys):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)
    review = AsyncMock()
    monkeypatch.setattr(cli, "review_source", review)

    args = cli.build_parser().parse_args(["--staged"])

    assert asyncio.run(cli.run(args)) == 0
    assert "No reviewable changes." in capsys.readouterr().err
    review.assert_not_awaited()
