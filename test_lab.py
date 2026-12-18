import json
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler,HTTPServer
from unittest.mock import patch

import auxesis as lab
import example


class Replay(unittest.TestCase):
    def test_packet_is_observations_only(self):
        a=dict(path='m.py',start=2,text='beta\ngamma',reasoning='do not send')
        b=dict(path='m.py',start=1,text='alpha\nbeta',model='identifier')
        packet=lab.packet([a,b,a],[dict(target='test',code=1,output='failed',model='hidden')])
        self.assertEqual(packet['snippets'],[dict(path='m.py',start=1,end=3,text='alpha\nbeta\ngamma')])
        self.assertNotIn('model',packet['tests'][0])
        with self.assertRaises(ValueError):
            lab.packet([a,dict(b,text='alpha\nconflict')])

    def test_fresh_cross_replay(self):
        seen=[]
        def read(task):
            self.assertEqual(set(task),{'id','issue'})
            return dict(snippets=[dict(path='observations',start=1,text='useful',hypothesis='private')])
        def writer(text):
            seen.append(text)
            return 'useful' in text
        rows=list(lab.replay([dict(id='bug',issue='question',gold='hidden')],
                             {'source A':read,'source B':read},{'a':writer,'b':writer},lambda t,a:a))
        self.assertEqual(len(rows),4)
        self.assertEqual(len(set(seen)),1)
        self.assertNotRegex(seen[0],'hidden|source A|private|source B')
        self.assertEqual(lab.matrix(rows)['source A']['b']['rate'],1)
        with self.assertRaises(ValueError):
            lab.matrix(rows[:-1])
        with self.assertRaises(ValueError):
            lab.matrix(rows+rows[:1])

    def test_board_oracle(self):
        m=lab.matrix(lab.replay(example.tasks(),{s:example.reader(s) for s in ('row','column')},
                                {'solver':example.parity_writer},example.grade))
        self.assertEqual(m['row']['solver']['passes'],24)
        self.assertEqual(m['column']['solver']['passes'],48)
        self.assertFalse(example.grade({'world':0},'4 000'))

    def test_command_and_errors(self):
        self.assertEqual(lab.command([sys.executable,'-c','print(input().upper())'])('test').strip(),'TEST')
        with self.assertRaises(subprocess.CalledProcessError):
            lab.command([sys.executable,'-c','raise SystemExit(1)'])('text')

    def test_http_round_trip(self):
        seen=[]
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append((self.path,self.headers.get('Authorization'),json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"1 011"}}]}')
            def log_message(self,*args):
                pass
        with HTTPServer(('127.0.0.1',0),Handler) as server:
            worker=threading.Thread(target=server.handle_request,daemon=True)
            worker.start()
            with patch.dict('os.environ',{'LAB_TEST_KEY':'local-only'}):
                self.assertEqual(lab.chat('local',f'http://127.0.0.1:{server.server_port}/v1','LAB_TEST_KEY')('board'),'1 011')
            worker.join(3)
        self.assertEqual(seen,[('/v1/chat/completions','Bearer local-only',{'model':'local','messages':[{'role':'user','content':'board'}]})])

    def test_archived_scores_are_not_trusted(self):
        case=lab.load_cases()[0]
        list(lab.published([case]))
        case['cells']['HH']['pass_test'] ^= 1
        with self.assertRaises(ValueError):
            list(lab.published([case]))


if __name__=='__main__':
    unittest.main()
