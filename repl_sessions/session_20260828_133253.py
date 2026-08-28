# repl-mcp session replay
# Started: session_20260828_133253.py
# Replay:  python repl_sessions/session_20260828_133253.py
#
# --- cell 1 ---
import asyncio as _a
try:
    _a.get_running_loop()
    print('ON_LOOP_THREAD')
except RuntimeError:
    print('OFF_LOOP_THREAD')

