"""Session replay logger — appends every executed cell to a timestamped .py file."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class SessionLogger:
    """
    Writes every ``execute_python`` cell to a timestamped .py replay file.

    Usage::

        sl = SessionLogger(Path("repl_sessions"))
        path = sl.open_session()   # creates the file, writes header
        sl.log_cell(code, cell_index=1)
        sl.close()

    The logger is *safe to skip*: if the file cannot be opened or written
    for any reason, a warning is emitted and execution continues normally.
    """

    def __init__(self, log_dir: Path) -> None:
        self._log_dir = log_dir
        self._fh: Optional[object] = None
        self._path: Optional[Path] = None

        try:
            log_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.warning("Session log: could not create log dir %s: %s", log_dir, e)

    def open_session(self) -> Optional[Path]:
        """
        Open a new session file and write the header.

        Returns the path to the opened file, or ``None`` if the file could
        not be created.
        """
        filename = f"session_{datetime.now():%Y%m%d_%H%M%S}.py"
        path = self._log_dir / filename
        try:
            self._fh = path.open("w", encoding="utf-8")
            self._path = path
            header = (
                "# repl-mcp session replay\n"
                f"# Started: {filename}\n"
                f"# Replay:  python {path}\n"
                "#\n"
            )
            self._fh.write(header)
            self._fh.flush()
        except Exception as e:
            logger.warning("Session log: could not open %s: %s", path, e)
            self._fh = None
            self._path = None
        return self._path

    def log_cell(self, code: str, cell_index: int, reset: bool = False) -> None:
        """
        Append *code* as a new cell to the replay file.

        If *reset* is ``True``, a ``# --- RESET ---`` comment is prepended
        before the cell separator.
        """
        if self._fh is None:
            return
        try:
            if reset:
                self._fh.write("# --- RESET ---\n")
            self._fh.write(f"# --- cell {cell_index} ---\n")
            self._fh.write(code)
            if not code.endswith("\n"):
                self._fh.write("\n")
            self._fh.write("\n")
            self._fh.flush()
        except Exception as e:
            logger.warning("Session log: could not write cell %d: %s", cell_index, e)

    def close(self) -> None:
        """Flush and close the session file. No-op if already closed."""
        if self._fh is None:
            return
        try:
            self._fh.flush()
            self._fh.close()
        except Exception as e:
            logger.warning("Session log: could not close file: %s", e)
        finally:
            self._fh = None
