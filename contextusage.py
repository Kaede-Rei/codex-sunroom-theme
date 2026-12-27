"""Read bounded, per-thread context and token counters. Never retain chat text."""
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import closing
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sqlite3
import time
from uuid import UUID


BLOCK = 64 * 1024
MAX_TAIL = 4 * 1024 * 1024
MAX_SAFE_INTEGER = (1 << 53) - 1
# The indexed file can change while both the old and new files remain readable.
INDEX_REFRESH_SECONDS = 15
PAGINATED_SUFFIX = re.compile(r'_[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\.jsonl\Z')
# Match the outer event envelope only. A message (including pasted JSON) is never
# a usage record. Avoid decoding message bodies, images and tool outputs.
RECORD = re.compile(
    rb'^\s*\{[^{}]*?"type"\s*:\s*"(?:compacted|turn_context|session_meta|'
    rb'event_msg"\s*,\s*"payload"\s*:\s*\{\s*"type"\s*:\s*'
    rb'"(?:token_count|context_compacted|thread_rolled_back|task_started))"')


def measurement(line):
    # A new turn, rollback or compaction invalidates the previous window until
    # the next complete measurement. Never fall back to total_token_usage.
    if len(line) > BLOCK or b'"token_count"' not in line[:512]:
        return None
    try:
        record = json.loads(line)
        event = record['payload']
        if record['type'] != 'event_msg' or event['type'] != 'token_count':
            return None
        info = event['info']
        used = info['last_token_usage']['total_tokens']
        window = info.get('model_context_window')
        if type(used) is not int or not 0 <= used <= MAX_SAFE_INTEGER:
            return None
        # Some restored histories contain a count but no capacity. Keep that
        # separate from a measured percentage, and never invent a denominator.
        if window is not None:
            if type(window) is not int or not 0 < window <= MAX_SAFE_INTEGER:
                return None
            used = min(used, window)
        totals = info.get('total_token_usage')
        if not isinstance(totals, dict):
            return used, window

        def counter(key):
            value = totals.get(key)
            return value if type(value) is int and 0 <= value <= MAX_SAFE_INTEGER else None

        inputs, outputs = counter('input_tokens'), counter('output_tokens')
        cached = counter('cached_input_tokens')
        if inputs is None or (cached is not None and cached > inputs):
            cached = None
        if inputs is None and outputs is None:
            return used, window
        try:
            stamp = datetime.fromisoformat(record.get('timestamp', ''))
            ms = int(stamp.timestamp() * 1000) if stamp.tzinfo else None
        except (ValueError, TypeError, OverflowError, OSError):
            ms = None
        return used, window, inputs, outputs, cached, None, ms
    except (KeyError, TypeError, ValueError, RecursionError):
        pass
    return None


def with_rate(current, previous):
    """Wall-clock throughput, not raw decoding speed. Never bridge a reset."""
    if not previous or len(previous) != 7 or previous[3] is None or previous[6] is None:
        return current
    delta, elapsed = current[3] - previous[3], current[6] - previous[6]
    if delta <= 0 or not 250 <= elapsed <= 120000:
        return current
    return (*current[:5], round(delta * 1000 / elapsed, 1), current[6])


def latest(stream, start, size, previous):
    """Use adjacent distinct readings. Repeated reports keep the first timestamp."""
    newest = baseline = None
    floor = max(start, size - MAX_TAIL)
    pos, end, suffix = size, None, b''
    while pos > floor:
        length = min(pos - floor, BLOCK)
        pos -= length
        stream.seek(pos)
        chunk = stream.read(length)
        if len(chunk) != length:
            raise OSError('rollout changed during read')
        if end is None:
            newline = chunk.rfind(b'\n')
            if newline < 0:
                continue
            end = pos + newline + 1
            chunk = chunk[:newline]
        lines = chunk.split(b'\n')
        lines[-1] += suffix
        for i in range(len(lines) - 1, -1 if pos == start else 0, -1):
            if RECORD.match(lines[i][:512]):
                value = measurement(lines[i])
                if not value or len(value) != 7 or value[3] is None or value[6] is None:
                    # A turn boundary or incomplete report ends the search.
                    return end, with_rate(newest, baseline) if newest else value
                if newest is None or (baseline is None and value[:5] == newest[:5]):
                    newest = value
                elif baseline is None or value[:5] == baseline[:5]:
                    baseline = value
                else:
                    return end, with_rate(newest, baseline)
        suffix = lines[0][:BLOCK + 1]
    if newest is not None:
        # Treat the last complete poll like the next record in the reverse
        # scan. Never cross a skipped region or replace an established rate
        # with a duplicate from the following poll.
        if floor == start and previous and len(previous) == 7 and previous[6] is not None:
            if baseline is None and previous[:5] == newest[:5]:
                return end, previous
            if baseline is None or previous[:5] == baseline[:5]:
                baseline = previous
        return end, with_rate(newest, baseline)
    # Do not retain raw line fragments between ticks. Revisit an unfinished line
    # from its start after the writer appends a newline.
    return end if end is not None else start, previous if floor == start else None


class Rollout:
    def __init__(self, path):
        self.path = path
        self.stamp = self.value = None
        self.offset = 0
        self.recheck_at = time.monotonic() + INDEX_REFRESH_SECONDS

    def poll(self):
        with self.path.open('rb') as stream:
            stat = os.fstat(stream.fileno())
            stamp = stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns
            if stamp != self.stamp:
                if not self.stamp or stamp[:2] != self.stamp[:2] or stat.st_size <= self.stamp[2]:
                    self.offset, self.value = 0, None
                self.offset, self.value = latest(stream, self.offset, stat.st_size, self.value)
                self.stamp = stamp
            return self.value


class ContextUsage:
    def __init__(self, home=None):
        self.home = Path(home or os.environ.get('CODEX_HOME') or Path.home() / '.codex')
        self.logs = {}
        self.retry_at = {}
        self.pending = {}
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='Sunroom context')

    def close(self):
        self.retain(set())
        self.pool.shutdown(wait=False, cancel_futures=True)

    def locate(self, chat):
        home = self.home.resolve(strict=True)
        databases = (p for p in home.glob('state_*.sqlite') if p.stem[6:].isdigit())
        db = max(databases, key=lambda p: int(p.stem[6:]))
        with closing(sqlite3.connect(db.as_uri() + '?mode=ro', uri=True, timeout=.25)) as conn:
            row = conn.execute('SELECT rollout_path FROM threads WHERE id=?', (chat,)).fetchone()
        if not row or not isinstance(row[0], str):
            return None
        # Codex sometimes indexes local drive paths with the Windows extended prefix.
        filename = row[0]
        if os.name == 'nt' and re.match(r'^\\\\\?\\[a-zA-Z]:\\', filename):
            filename = filename[4:]
        path = Path(filename)
        # Paginated histories use -<thread>_<uuid>.jsonl. Strip only a
        # canonical extra UUID; never identify the thread by that second id
        # or search the directory for another copy of the conversation.
        name = PAGINATED_SUFFIX.sub('.jsonl', path.name)
        if not name.startswith('rollout-') or not name.endswith('-' + chat + '.jsonl'):
            return None
        # Windows may supply a short (8.3) CODEX_HOME and index that spelling.
        # Accept either spelling before resolving, but require the final file to
        # remain inside the canonical session tree in both cases.
        folders = ('sessions', 'archived_sessions')
        roots = tuple(home / name for name in folders)
        aliases = tuple(self.home.absolute() / name for name in folders)
        if '..' in path.parts or not any(path.is_relative_to(root) for root in roots + aliases):
            return None
        resolved = path.resolve(strict=True)
        if resolved.name == path.name and any(resolved.is_relative_to(root) for root in roots):
            return Rollout(resolved)

    def read(self, chat, *, timeout=None):
        try:
            if not isinstance(chat, str) or str(UUID(chat)) != chat:
                return None
            if time.monotonic() < self.retry_at.get(chat, 0):
                return None
            log = self.logs.get(chat)
            if not log or time.monotonic() >= log.recheck_at:
                # Recheck only active threads, on the existing worker. A slow
                # lookup must not clear a confirmed reading on every refresh.
                if chat not in self.pending:
                    self.pending[chat] = self.pool.submit(self.locate, chat)
                if not wait([self.pending[chat]], timeout=timeout).done:
                    return log.value if log else None
                found = self.pending.pop(chat).result()
                if log and found and log.path == found.path:
                    log.recheck_at = found.recheck_at
                else:
                    # A new path needs a fresh offset and throughput baseline.
                    log = found
            if log:
                self.retry_at.pop(chat, None)
                self.logs[chat] = log
                return log.poll()
        except (ValueError, OSError, RuntimeError, sqlite3.Error):
            pass
        self.logs.pop(chat, None)
        self.retry_at[chat] = time.monotonic() + 2
        return None

    def packet(self, chat):
        value = self.read(chat, timeout=.002)
        if value is None and chat in self.retry_at:
            return 'unavailable'
        # Do not send the internal time anchor to the page.
        return value[:6] if value else None

    def retain(self, chats):
        for chat in self.pending.keys() - chats:
            self.pending.pop(chat).cancel()
        for cache in (self.logs, self.retry_at):
            for chat in cache.keys() - chats:
                del cache[chat]
