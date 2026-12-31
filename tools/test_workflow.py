import contextlib, io, json, pathlib, tempfile, unittest
import track, logscan

class Checks(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path=pathlib.Path(d.name)/'input'
    def data(self,s,encoding='utf8'):
        self.path.write_text(s,encoding=encoding)
        return self.path
    def test_group_and_focus(self):
        f=self.data('0.01.234 W model has unused tensor x\n0.01.235 W model has unused tensor y\nError: capping\n')
        r=logscan.scan(f)
        self.assertEqual([g['count'] for g in r['shown']],[1,2])
        self.assertEqual(logscan.scan(f,find='TENSOR Y')['shown'][0]['first'],2)
        self.assertEqual(logscan.scan(f,errors=True)['matches'],1)
    def test_secrets(self):
        s=logscan.clean('Authorization: Bearer fakeABC password="hi there" --api-key fakeDEF token_count=768 {"token":"fakeGHI"}')
        self.assertNotIn('fake',s)
        self.assertNotIn('hi there',s)
        self.assertIn('token_count=768',s)
    def test_empty(self):
        self.assertEqual(logscan.scan(self.data(''))['lines_scanned'],0)
    def test_prose(self):
        self.assertEqual(logscan.level('Assistant: warning at 1800 records'),'other')
        self.assertEqual(logscan.level('Question: what is the warning record count?'),'other')
        self.assertEqual(logscan.level('2026-01-01 [WARNING] bad input'),'warning')
    def test_ansi_utf16_context(self):
        f=self.data('ok\n\x1b[31mValueError: bad\x1b[0m\nend\n','utf-16')
        r=logscan.scan(f,at=2,context=1)
        self.assertEqual(r['context'],{1:'ok',2:'ValueError: bad',3:'end'})
        self.assertEqual(r['shown'][0]['level'],'error')
        self.assertEqual(logscan.scan(f,at=1)['lines_scanned'],1)
    def test_noise_and_repeat(self):
        f=self.data('No error\nerrors: 0\n'+'2026-12-20 12:00:00 Error: disk full\n'*5000+'Done\n')
        r=logscan.scan(f)
        self.assertEqual((r['matches'],r['groups'],r['shown'][0]['last']),(5000,1,5002))
    def test_alert_at_end(self):
        f=self.data('OK\n'*10000+'fatal: missing file\n')
        self.assertEqual(logscan.scan(f)['shown'][0]['first'],10001)
    def test_journal(self):
        fields=['preflight','A limit','Lost startup','Check ceiling','case 1']
        for i in range(2):track.add(self.path,'2026-12-20',fields)
        self.assertEqual(len(self.path.read_text().splitlines()),1)
        with contextlib.redirect_stdout(io.StringIO()) as s:track.review(self.path)
        self.assertIn('1 incidents',s.getvalue())
        self.assertNotIn('Lost startup',s.getvalue())
    def test_integrity(self):
        fields=['preflight','A limit','Lost startup','Check ceiling','case 1']
        self.data('{bad json}\n')
        with self.assertRaises(ValueError):track.add(self.path,'2026-12-20',fields)
        self.assertEqual(self.path.read_text().strip(),'{bad json}')
        with self.assertRaises(ValueError):track.add(self.path,'2026-12-20',fields[:4]+['token=private'])
    def test_bounded(self):
        f=self.data(''.join(f'Error: row {i}\n' for i in range(4100)))
        r=logscan.scan(f,top=2)
        self.assertEqual((r['matches'],len(r['shown']),r['ungrouped_matches']),(4100,2,4))
if __name__=='__main__':unittest.main()
