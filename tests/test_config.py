import json

import pytest

from reviewer.config import load_config


@pytest.mark.parametrize("value", [0, -1, True, 12.5, "120", None])
def test_load_config_rejects_invalid_chunk_size(tmp_path, value):
    (tmp_path / ".reviewrc.json").write_text(json.dumps({"max_chunk_lines": value}))

    with pytest.raises(SystemExit, match="max_chunk_lines must be a positive integer"):
        load_config(tmp_path)


@pytest.mark.parametrize("value", [[], "not an object", None])
def test_load_config_requires_a_json_object(tmp_path, value):
    (tmp_path / ".reviewrc.json").write_text(json.dumps(value))

    with pytest.raises(SystemExit, match="must contain a JSON object"):
        load_config(tmp_path)


def test_load_config_accepts_a_positive_chunk_size(tmp_path):
    (tmp_path / ".reviewrc.json").write_text('{"max_chunk_lines": 1}')

    assert load_config(tmp_path).max_chunk_lines == 1


@pytest.mark.parametrize("value", [
    -0.01, 1.01, True, False, "0.5", None, [], {}, float("nan"), float("inf"), float("-inf"),
])
def test_load_config_rejects_invalid_confidence(tmp_path, value):
    (tmp_path / ".reviewrc.json").write_text(json.dumps({"min_confidence": value}))

    with pytest.raises(SystemExit, match="min_confidence must be a number between 0 and 1"):
        load_config(tmp_path)


@pytest.mark.parametrize("value", [0, 0.75, 1])
def test_load_config_accepts_valid_confidence(tmp_path, value):
    (tmp_path / ".reviewrc.json").write_text(json.dumps({"min_confidence": value}))

    assert load_config(tmp_path).min_confidence == value
