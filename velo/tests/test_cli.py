import pytest
import yaml
from conftest import GBFS_URL

from velo.cli import main


@pytest.fixture
def installed(tmp_path, monkeypatch, fake_api):
    config_file = tmp_path / "config.yaml"
    monkeypatch.setenv("VELO_CONFIG", str(config_file))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert main(["init"]) == 0
    config = yaml.safe_load(config_file.read_text(encoding="utf-8"))
    config["network"]["gbfs_url"] = GBFS_URL
    config["data"]["folder"] = str(tmp_path / "data")
    config_file.write_text(yaml.safe_dump(config), encoding="utf-8")
    assert main(["init"]) == 0
    return tmp_path


def test_full_workflow(installed, capsys):
    assert main(["status"]) == 0
    assert "en service 3 / 4" in capsys.readouterr().out
    assert main(["station", "search", "gare"]) == 0
    assert "Gare Lille Europe" in capsys.readouterr().out
    assert main(["favorites", "add", "43"]) == 0
    assert main(["favorites"]) == 0
    assert "vide" in capsys.readouterr().out
    assert main(["alerts", "--low-bikes", "3"]) == 0
    assert "Vide ou presque (2)" in capsys.readouterr().out
    assert main(["collect", "--once"]) == 0
    assert main(["history"]) == 0
    assert "1 période(s)" in capsys.readouterr().out


def test_errors_give_exit_code_1_without_traceback(installed, capsys):
    assert main(["favorites", "add", "999"]) == 1
    error = capsys.readouterr().err
    assert "inconnue" in error
    assert "Traceback" not in error
