"""Exercise the real stdio catalog, skip gates and shutdown using a temporary relay."""
import json
from pathlib import Path
from contextlib import closing
import shutil
import subprocess
import sys
import tempfile
import sqlite3
from uuid import uuid4
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE))
from chatrelay import ChatRelay, endpoint, mute_for
import fontprefs
import engine
from whisperconnect import configure, project_for, settings, ConnectionIssue


def connection_check(root, thread):
    home, project = root / 'codex-home', root / '项目'
    home.mkdir()
    project.mkdir()
    with closing(sqlite3.connect(home / 'state_5.sqlite')) as db, db:
        db.execute('CREATE TABLE threads (id TEXT PRIMARY KEY, cwd TEXT)')
        db.execute('INSERT INTO threads VALUES (?,?)', (thread, str(project)))
    user = {'projects': {str(project): {'trust_level': 'trusted'}}}
    assert project_for(thread, home, user) == (project, project)
    try:
        project_for(thread, home, {})
    except ConnectionIssue:
        pass
    else:
        raise AssertionError('untrusted project accepted')
    folder = project / '.codex'
    folder.mkdir()
    path = folder / 'config.toml'
    original = b'# existing comment\r\n[features]\r\nexample = true\r\n'
    path.write_bytes(original)
    def setup():
        return configure(project, project, home, user, Path(sys.executable), root / 'new folder' / 'whisper.py')
    assert setup() == 'configured'
    first = path.read_bytes()
    parsed = settings(first)
    assert first.startswith(original) and parsed['mcp_servers']['sunroom_whisper']['args'][-1] == '--daily'
    assert parsed['hooks']['Stop'][0]['hooks'][0]['command'].endswith('whisper.py" --finished')
    assert setup() == 'ready' and path.read_bytes() == first
    path.write_bytes(first.replace(b'--daily', b'--custom'))
    try:
        setup()
    except ConnectionIssue:
        pass
    else:
        raise AssertionError('existing conflicting configuration replaced')
    assert path.read_bytes() == first.replace(b'--daily', b'--custom')


def busy_shutdown(path):
    # When the worker is handling a packet, a synchronous wake connection can
    # wait forever for a second accept. Put a deadline around the regression.
    script = """
from threading import Event, Thread
from whisper import Relay, post
class BusyGate:
    def __init__(self):
        self.entered, self.finished = Event(), Event()
    def receive(self, packet):
        self.entered.set()
        self.finished.wait(4)
        return False
    def clear(self):
        self.finished.set()
gate = BusyGate()
relay = Relay(gate, 'natural')
sender = Thread(target=post, args=({}, relay.environment()))
sender.start()
assert gate.entered.wait(3)
relay.close()
sender.join(2)
assert not relay.worker.is_alive() and not sender.is_alive()
"""
    subprocess.run([sys.executable, '-B', '-c', script], cwd=path, check=True, timeout=10)


def main():
    with tempfile.TemporaryDirectory(prefix='sunroom-whisper-') as temp:
        path = Path(temp).resolve()
        for name in ('whisper.py','chatrelay.py','chatmute.py','fontprefs.py','guide.txt'):
            shutil.copyfile(SOURCE / name, path / name)
        prefs = path / 'fonts.v1.json'
        assert fontprefs.save({**fontprefs.DEFAULT,'whisperMode':'natural'},prefs)
        thread,turn,call=map(str,(uuid4(),uuid4(),uuid4()))
        connection_check(path, thread)
        busy_shutdown(path)
        # Use a real desktop relay, but keep preferences and all endpoints here.
        with patch.object(engine, 'here', path), patch.object(engine, 'payload', return_value='test'), \
             patch.object(fontprefs, 'read', return_value=fontprefs.read(prefs)):
            room = engine.Rooms(None)
            room.start_chats()
        inbox = room.chat_relay
        def change(**values):
            save = fontprefs.save
            with patch.object(engine, 'here', path), patch.object(fontprefs, 'save', lambda data: save(data,prefs)):
                assert room.save_preferences(values, room.revision)
        process = subprocess.Popen([sys.executable,'-I','-B',str(path/'whisper.py'),'--daily'],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   encoding='utf8')
        message_id = 0
        def request(method, params):
            nonlocal message_id
            message_id += 1
            process.stdin.write(json.dumps(dict(jsonrpc='2.0', id=message_id, method=method, params=params))+'\n')
            process.stdin.flush()
            return json.loads(process.stdout.readline())['result']
        def submit(params):
            return request('tools/call',params)['content'][0]['text']
        line = dict(name='whisper', arguments=dict(text='云沿着合成坐标走了一圈。',phase='closing'))
        valid = dict(**line,_meta={'threadId':thread,'callId':call,
                                   'x-codex-turn-metadata':dict(thread_id=thread,turn_id=turn)})
        try:
            inbox.update({},('natural',False,True,1))
            tool, = request('tools/list', {})['tools']
            assert tool['inputSchema']['properties']['phase']['enum']==['closing']
            assert submit(line)=='skipped', 'missing host metadata should be skipped'
            slot = mute_for(path,thread)
            slot.save(True,0)
            assert submit(valid)=='skipped', 'muted channel should be skipped'
            assert not inbox.drain()
            slot.save(False,slot.read()[1])
            assert submit(valid)=='received'
            event, = inbox.drain()
            assert event[0]==(thread,turn) and event[-1]['phase']=='closing'
            assert submit(valid)=='skipped', 'accepted call cannot be replayed'
            # Codex writes UTF-8 to the hook pipe. Escaping all non-ASCII
            # characters would hide GBK consuming the backslash before a quote.
            stop = dict(hook_event_name='Stop',session_id=thread,turn_id=turn,last_assistant_message='点"保存"')
            subprocess.run([sys.executable, '-I', '-B', str(path/'whisper.py'), '--finished'],
                           input=json.dumps(stop,ensure_ascii=False).encode('utf-8'),capture_output=True,check=True,timeout=6)
            events = inbox.drain()
            assert len(events) == 1, 'UTF-8 Stop hook failed to deliver the closing event'
            end, = events
            assert end[0]==(thread,turn) and end[-1]=='finished'
            change(whisperMode='off')
            assert not inbox.relay.worker.is_alive() and not endpoint(path)
            assert request('tools/list',{})['tools']==[]
            change(whisperMode='natural')
            assert room.chat_relay is not inbox and endpoint(path)
            assert request('tools/list',{})['tools']
            change(whisperClosing=False)
            assert not endpoint(path) and request('tools/list',{})['tools']==[]
            change(whisperWorking=True)
            working, = request('tools/list',{})['tools']
            assert working['inputSchema']['properties']['phase']['enum']==['working']
        finally:
            room.close_chats()
            process.stdin.close()
            try:
                assert process.wait(6)==0
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(4)
                raise
        assert not (path/'whisper-session.bin').exists()
        crash = ('import os;from pathlib import Path;from chatrelay import ChatRelay;'
                 'root=Path.cwd();ChatRelay(root,root);os._exit(19)')
        failed = subprocess.run([sys.executable,'-B','-c',crash],cwd=path,capture_output=True,timeout=8)
        assert failed.returncode==19 and (path/'whisper-session.bin').exists()
        assert not endpoint(path), 'dead launcher still advertised an endpoint'
        restarted = ChatRelay(path,path)
        try:
            assert endpoint(path)
        finally:
            restarted.close()
        assert not (path/'whisper-session.bin').exists()
    print('PASS live relay toggles, busy shutdown, catalog, skips, receipt, replay veto, Stop, stdio exit and stale endpoint after crash')


if __name__ == '__main__':
    main()
