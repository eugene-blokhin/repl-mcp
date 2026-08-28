"""Tests for SessionLogger."""

import pytest
from pathlib import Path
from repl_mcp.session_logger import SessionLogger


class TestSessionLogger:
    def test_session_file_created_with_header(self, tmp_path):
        sl = SessionLogger(tmp_path)
        path = sl.open_session()
        sl.close()

        assert path is not None
        assert path.exists()
        content = path.read_text()
        assert "# repl-mcp session replay" in content
        assert "# Started:" in content
        assert "# Replay:" in content

    def test_cells_appended_with_separator(self, tmp_path):
        sl = SessionLogger(tmp_path)
        sl.open_session()
        sl.log_cell("x = 1", cell_index=1)
        sl.log_cell("y = 2", cell_index=2)
        sl.close()

        files = list(tmp_path.iterdir())
        content = files[0].read_text()
        assert "# --- cell 1 ---" in content
        assert "x = 1" in content
        assert "# --- cell 2 ---" in content
        assert "y = 2" in content

    def test_reset_inserts_reset_comment(self, tmp_path):
        sl = SessionLogger(tmp_path)
        sl.open_session()
        sl.log_cell("x = 1", cell_index=1)
        sl.log_cell("y = 2", cell_index=1, reset=True)
        sl.close()

        files = list(tmp_path.iterdir())
        content = files[0].read_text()
        assert "# --- RESET ---" in content
        # RESET comment must appear before the cell separator
        reset_pos = content.index("# --- RESET ---")
        sep_pos = content.index("# --- cell 1 ---", reset_pos)
        assert reset_pos < sep_pos

    def test_unwritable_path_does_not_raise(self):
        bad_path = Path("/dev/null/bad")
        sl = SessionLogger(bad_path)
        # open_session should return None, not raise
        result = sl.open_session()
        assert result is None
        # log_cell and close should also not raise
        sl.log_cell("x = 1", cell_index=1)
        sl.close()

    def test_close_is_idempotent(self, tmp_path):
        sl = SessionLogger(tmp_path)
        sl.open_session()
        sl.close()
        sl.close()  # second close must not raise

    def test_log_dir_created_if_missing(self, tmp_path):
        new_dir = tmp_path / "nested" / "logs"
        assert not new_dir.exists()
        sl = SessionLogger(new_dir)
        sl.open_session()
        sl.close()
        assert new_dir.exists()
