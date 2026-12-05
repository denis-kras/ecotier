---
description: Show which model did the work for the last prompt and for the whole session, and what it cost at list prices
argument-hint: "[--agents]"
disable-model-invocation: true
---

# ecotier report

The user ran this command to see a report for the current session. Do exactly the steps below and
nothing else.

1. Run the bundled script with Python. It reads this session's transcript on this machine, makes
   no network access and writes nothing:

   ```
   python "${CLAUDE_PLUGIN_ROOT}/scripts/report.py" --session "${CLAUDE_SESSION_ID}" $ARGUMENTS
   ```

   The script reports on this session only. If it says it could not tell which session this is,
   show that message and stop; do not pick another transcript.
   If `python` is not found, try `python3`, then `py`. If none exists, tell the user the report
   needs Python 3 installed, and stop.
2. Show the script's output to the user, in the script's order: the last-prompt table first, then
   the session-total table, each as a table, and then every line under "How to read this", in full. Do not drop, shorten or soften those lines.
3. Do not work out, round or correct any number yourself. If the script fails, show its error
   message and stop. Do not estimate the figures from memory of the session.

Passing `--agents` after the command also lists every subagent with its model and cost.

Do not change any file.
