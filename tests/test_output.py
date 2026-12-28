"""Exercise CLI output modes without network requests or an interactive pager."""
import json
from unittest.mock import patch

import pytest

from stacksearch import __main__ as cli


@pytest.mark.parametrize("flag", ["--json", "--raw-data", "--raw", "-j", "-r"])
def test_raw_output(flag, capsys):
    results = {"Question?": ["A", "B"], "Unanswered": []}
    with patch.object(cli, "sync_search", return_value=results), patch.object(
        cli, "console"
    ) as console, patch("sys.argv", ["stacksearch", "query", flag, "--pager"]):
        with pytest.raises(SystemExit) as exit_info:
            cli.main()
    assert exit_info.value.code == 0
    assert json.loads(capsys.readouterr().out) == {"stackoverflow": results}
    console.pager.assert_not_called()


@pytest.mark.parametrize("colors", [False, True])
def test_pager(colors, capsys):
    args = ["stacksearch", "query", "--pager"]
    if colors:
        args.append("--pager-colors")
    with patch.object(cli, "sync_search", return_value={"Question": ["Answer"]}), patch(
        "sys.argv", args
    ), patch.object(cli.console, "pager") as pager:
        cli.main()
    output = capsys.readouterr().out
    assert "stackoverflow" in output
    assert "Question" in output and "Answer" in output
    pager.assert_called_once_with(styles=colors)
    pager.return_value.__enter__.assert_called_once()
    pager.return_value.__exit__.assert_called_once_with(None, None, None)
