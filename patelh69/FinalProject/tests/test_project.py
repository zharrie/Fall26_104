"""Regression tests use temporary data and never modify bundled sample records."""
import io
import json
from pathlib import Path
import shutil
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from http.server import BaseHTTPRequestHandler, HTTPServer
from contextlib import redirect_stdout
import ai_assistant
import llm_client
import rag
from models import Student, Undergraduate, Graduate
from manager import GradeManager
from algorithms import merge_sort
from exceptions import GradeError, InvalidGradeError, DuplicateStudentError, UnknownStudentError, DataFileError
from file_handler import load_json
from cli import run
ROOT = Path(__file__).resolve().parents[1]

class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name)
        for name in ('students.json','topics.json'):
            shutil.copy(ROOT/'data'/name,self.data/name)
        self.manager = GradeManager(self.data/'students.json'); self.manager.load()
        self.topics = ai_assistant.load_topics(self.data/'topics.json')

    def test_01_answerable_and_five_retrieval_queries(self):
        for q,sid in [('Which topics should S-104 review before the final exam?','S-104'),
                      ("Summarise S-102 strengths and weaknesses.",'S-102'),
                      ('Explain CS-101 practice for S-103.','S-103'),
                      ('What is the GPA for S-111?','S-111'),
                      ('Review research methods for S-112.','S-112')]:
            answer,hits=ai_assistant.ask(q,self.manager,self.topics,offline=True)
            self.assertEqual(hits[0]['student_id'],sid)
            self.assertLessEqual(len(hits),5)
            self.assertIn(self.manager.find(sid).facts()['gpa'],answer)
            enrolled={g['course'] for g in self.manager.find(sid).grades}
            self.assertTrue(all(t['topic_code'] in enrolled for t in hits[1:]))
        self.assertIn('No weak topics',ai_assistant.ask('Summarise S-102 strengths.',self.manager,self.topics,offline=True)[0])

    def test_02_unanswerable(self):
        for q in ['Review S-999.','Tell S-104 about dinosaurs.','What is S-104 salary?', 'Review BIO-999 for S-104.']:
            answer,hits=ai_assistant.ask(q,self.manager,self.topics,offline=True)
            self.assertIn('not contain enough information',answer); self.assertEqual(hits,[])
        with patch('llm_client.generate',return_value='NOT_IN_SOURCES'):
            answer,_=ai_assistant.ask('Review S-104.',self.manager,self.topics)
            self.assertIn('not contain enough information',answer)

    def test_03_model_stopped_and_menu_continues(self):
        # A reserved but non-listening loopback port guarantees connection refusal.
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); host='http://127.0.0.1:'+str(sock.getsockname()[1])
            out=io.StringIO()
            with patch.object(llm_client,'HOST',host), patch('builtins.input',side_effect=['8','S-104','Review S-104.','7','0']), redirect_stdout(out):
                run(self.data,timeout=0.1)
        result=out.getvalue()
        self.assertIn('[warning]',result); self.assertIn('offline summary',result)
        self.assertIn('mean_gpa',result); self.assertIn('Goodbye',result)

    def test_04_missing_corrupt_and_schema_data(self):
        path=self.data/'students.json'; original=path.read_text()
        path.unlink()
        with self.assertRaisesRegex(DataFileError,'Missing data file'): self.manager.load()
        for contents, message in [('[{','Corrupt JSON'), ('{}','expected a JSON list'),('[{"kind":"Unknown"}]','Invalid student data')]:
            path.write_text(contents)
            with self.assertRaisesRegex(DataFileError,message): self.manager.load()
            with self.assertRaises(DataFileError): self.manager.remove('S-101')
            self.assertEqual(path.read_text(),contents)
        path.write_text(original); self.manager.load()
        with patch('pathlib.Path.read_text',side_effect=PermissionError):
            with self.assertRaisesRegex(DataFileError,'Permission denied'): load_json(path)
        (self.data/'topics.json').write_text('[{')
        with self.assertRaisesRegex(DataFileError,'Corrupt JSON'): ai_assistant.load_topics(self.data/'topics.json')

    def test_05_invalid_input(self):
        out=io.StringIO()
        with patch('builtins.input',side_effect=['abc','99','8','S-104','','1','name','wrong','0']),redirect_stdout(out):
            run(self.data,offline=True)
        result=out.getvalue()
        self.assertEqual(result.count('Invalid choice'),2)
        self.assertIn('Please enter a question',result)
        self.assertIn('Direction must be asc or desc',result)
        self.assertIn('Goodbye',result)

    def test_gpa_validation_inheritance(self):
        student=Student('S-900','Example')
        self.assertEqual(student.gpa(),0); self.assertEqual(student.facts()['status'],'NO GRADES')
        student.add_grade('CS-101',90,3,'2026-10-01'); student.add_grade('MATH-101',60,1,'2026-10-02')
        self.assertEqual(student.gpa(),3.25); self.assertEqual(student.average(),82.5)
        self.assertIn('major:',Undergraduate('S-901','Example','Math').summary())
        self.assertIn('thesis:',Graduate('S-902','Example','Logic').summary())
        for value in [-1,101,'abc','nan','inf',True]:
            with self.assertRaises(InvalidGradeError): Student('S-900','Example').add_grade('X',value)
        with self.assertRaises(GradeError): student.add_grade('NEW',80,3,'2026-02-31')
        with self.assertRaises(GradeError): student.add_grade('CS-101',80)

    def test_merge_sort_edge_cases_stability(self):
        for values in [[],[1],[3,1,2,1],[4,4,4],list(range(30,-1,-1))]:
            self.assertEqual(merge_sort(values),sorted(values))
            self.assertEqual(merge_sort(values,reverse=True),sorted(values,reverse=True))
        pairs=[(2,'a'),(1,'b'),(2,'c')]
        self.assertEqual(merge_sort(pairs,key=lambda x:x[0]),[(1,'b'),(2,'a'),(2,'c')])
        self.assertEqual(merge_sort(pairs,key=lambda x:x[0],reverse=True),[(2,'a'),(2,'c'),(1,'b')])
        self.assertEqual(pairs,[(2,'a'),(1,'b'),(2,'c')])

    def test_crud_roundtrip_and_save_failure_rollback(self):
        self.manager.add(Graduate('S-900','Sample','Test'))
        self.manager.add_grade('S-900',course='RES-501',score=95,credits=3,assessed_on='2026-10-01')
        other=GradeManager(self.manager.path); other.load()
        self.assertIsInstance(other.find('S-900'),Graduate)
        self.assertEqual(other.find('S-900').gpa(),4)
        with self.assertRaises(DuplicateStudentError): self.manager.add(Student('S-900','Duplicate'))
        with patch('file_handler.os.replace',side_effect=PermissionError):
            with self.assertRaisesRegex(DataFileError,'Permission denied'): self.manager.remove('S-900')
        self.assertIn('S-900',self.manager.students)
        self.manager.remove_grade('S-900','RES-501')
        self.manager.remove('S-900'); other.load()
        with self.assertRaises(UnknownStudentError): other.find('S-900')
        self.assertEqual(len(other.students),16)

    def test_transport_http_missing_timeout_malformed_and_retry(self):
        for failure in [TimeoutError('slow'),HTTPError(llm_client.HOST,404,'missing',{},None),ValueError('bad JSON')]:
            with patch('llm_client._post',side_effect=failure):
                answer,_=ai_assistant.ask('Review S-104.',self.manager,self.topics)
                self.assertIn('Using deterministic offline summary',answer)
        for body in [{},[],{'response':None},{'response':''}]:
            with patch('llm_client._post',return_value=body):
                with self.assertRaises(llm_client.LLMUnavailable): llm_client.generate('test')
        calls=[]
        def post(payload,timeout):
            calls.append(dict(payload))
            if len(calls)==1: raise HTTPError(llm_client.HOST,400,'unsupported think',{},None)
            return {'response':'OK'}
        with patch('llm_client._post',side_effect=post): self.assertEqual(llm_client.generate('test'),'OK')
        self.assertIn('think',calls[0]); self.assertNotIn('think',calls[1])

    def test_real_local_http_transport(self):
        payloads=[]
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                payloads.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
                self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
                self.wfile.write(b'{"response":"Practice loops. [CS-101]"}')
            def log_message(self,*args): pass
        server=HTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            with patch.object(llm_client,'HOST','http://127.0.0.1:'+str(server.server_port)):
                answer,_=ai_assistant.ask('Review S-104.',self.manager,self.topics)
            self.assertIn('[AI generated',answer)
            self.assertIn('Use ONLY',payloads[0]['prompt'])
            self.assertFalse(payloads[0]['stream'])
        finally:
            server.shutdown(); server.server_close(); thread.join()

    def test_context_and_guardrails(self):
        hits=rag.retrieve('Review S-104.',self.manager.find('S-104'),self.topics)
        context,kept=rag.build_context(hits,limit=1)
        self.assertEqual(context,''); self.assertEqual(kept,[])
        for bad in ['S-999 should study CS-101.','GPA: 4.0']:
            with patch('llm_client.generate',return_value=bad):
                answer,_=ai_assistant.ask('Review S-104.',self.manager,self.topics)
                self.assertIn('failed source/GPA checks',answer)
        answer,hits=ai_assistant.ask('Compare S-104 and S-102.',self.manager,self.topics)
        self.assertEqual(hits,[]); self.assertIn('exactly one',answer)
        # Values, not JSON keys, contribute to retrieval keywords.
        self.assertEqual(rag.terms({'secret_field':'hello'}),{'hello'})

if __name__=='__main__': unittest.main(verbosity=2)
