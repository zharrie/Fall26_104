"""Reproduce the five handout scenarios; all destructive cases use temporary data."""
import io
from contextlib import redirect_stdout
import shutil
import socket
import tempfile
from pathlib import Path
from unittest.mock import patch
from cli import run
from manager import GradeManager
from ai_assistant import ask, load_topics
import llm_client
ROOT=Path(__file__).resolve().parent

def menu(data,inputs,**options):
    output=io.StringIO()
    with patch('builtins.input',side_effect=inputs),redirect_stdout(output):
        run(data,**options)
    # Keep significant observed lines; full menu repeats are omitted.
    return '\n'.join(line for line in output.getvalue().splitlines()
                     if line and not line.startswith(('Student Grade','1 List','4 Remove','7 Class','0 Exit')))

def main():
    manager=GradeManager(ROOT/'data/students.json'); manager.load()
    topics=load_topics(ROOT/'data/topics.json')
    print('TEST 1: ANSWERABLE (explicit offline mode)')
    print(ask('Which topics should S-104 review?',manager,topics,offline=True)[0])
    print('\nTEST 2: UNANSWERABLE')
    print(ask('Which topics should S-999 review?',manager,topics,offline=True)[0])
    with tempfile.TemporaryDirectory() as folder:
        data=Path(folder)
        for name in ('students.json','topics.json'): shutil.copy(ROOT/'data'/name,data/name)
        print('\nTEST 3: MODEL STOPPED equivalent: real connection refusal on non-listening loopback port')
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            with patch.object(llm_client,'HOST','http://127.0.0.1:'+str(sock.getsockname()[1])):
                print(menu(data,['8','S-104','Review S-104.','7','0'],timeout=0.2))
        print('\nTEST 4: MISSING / CORRUPT DATA (temporary copies)')
        (data/'students.json').unlink()
        print(menu(data,['0'],offline=True))
        (data/'students.json').write_text('[{',encoding='utf-8')
        print(menu(data,['0'],offline=True))
        shutil.copy(ROOT/'data/students.json',data/'students.json')
        print('\nTEST 5: INVALID INPUT (abc, 99, empty question, then exit)')
        print(menu(data,['abc','99','8','S-104','','0'],offline=True))

if __name__=='__main__': main()
