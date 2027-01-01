import subprocess

from reviewer.cli import collect_diff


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
