"""Run with python3 test_shotkit.py. These are local contract tests, without an iOS build."""
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

api = runpy.run_path(str(Path(__file__).with_name('shotkit')))


class RunnerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.src = base / 'My App'
        self.src.mkdir()
        self.work = base / 'generated'
        self.recipe = base / 'recipe.json'
        self.plan = dict(scenes=['feed','detail'], entry='Entry.swift',
                         edits=[dict(file='Entry.swift',find='old',replace='new')])
        (self.src/'Entry.swift').write_text('old')
        self.recipe.write_text(json.dumps(self.plan))

    def prepare(self):
        api['prepare'](self.src, self.recipe, self.work)

    def test_isolation(self):
        self.prepare()
        self.assertEqual((self.src/'Entry.swift').read_text(),'old')
        self.assertIn('new', (self.work/'project/Entry.swift').read_text())
        (self.src/'change').write_text('unrelated')
        with self.assertRaisesRegex(ValueError,'drifted'):
            api['verify_source'](self.work)

    def test_drift(self):
        (self.src/'Entry.swift').write_text('old old')
        with self.assertRaisesRegex(ValueError,'anchor'):
            self.prepare()

    def test_escape(self):
        self.plan['edits'][0]['file']='../../My App/Entry.swift'
        self.recipe.write_text(json.dumps(self.plan))
        with self.assertRaisesRegex(ValueError,'escapes'):
            self.prepare()
        self.assertEqual((self.src/'Entry.swift').read_text(),'old')

    def test_guard_original(self):
        self.work=self.src/'output'
        with self.assertRaisesRegex(ValueError,'outside'):
            self.prepare()

    def test_direction(self):
        order=api['language_order'](['ar','en','de','he','zh-Hans'],'en')
        self.assertEqual(order,['en','de','zh-Hans','ar','he'])
        first=list(api['operations'](order,False,0,2))
        second=list(api['operations'](order,False,1,2))
        self.assertEqual(first[-1],('restore','en'))
        self.assertEqual(second[0],('next','en'))
        self.assertEqual([lang for op,lang in first+second if op=='language'],order*2)
        self.assertEqual(list(api['operations'](['ar'],True,1,2)),[('next','ar'),('native','ar')])
        self.assertEqual(api['language_order'](['en','ar','fa','ar-Latn'],'ar'),['ar','fa','ar-Latn','en'])

    def test_display(self):
        with patch('subprocess.check_output',return_value='') as cmd:
            for screen,flags in [(None, []), (1, ['--display=1']), (3, ['--display=3'])]:
                api['screenshot']('device', Path('frame.png'), screen)
                self.assertEqual(cmd.call_args.args[0],
                    ['xcrun','simctl','io','device','screenshot',*flags,'frame.png'])

    def test_simulator_environment(self):
        # Stop at launch. Only SIMCTL_CHILD_ variables reach the simulator process.
        for native in (False, True):
            with patch.dict(api['walk'].__globals__, sim=self.launch):
                with self.assertRaisesRegex(RuntimeError, 'launch checked'):
                    self.native = native
                    api['walk']('sim', dict(bundle='app'), dict(delayMs=2100),
                                None, None, ['en'], native, None)

    def launch(self, device, command, *args, env):
        self.assertEqual(command, 'launch')
        self.assertTrue(env.get('SIMCTL_CHILD_LS_SESSION'))
        self.assertEqual(env['SIMCTL_CHILD_LS_NATIVE'], str(int(self.native)))
        self.assertEqual(env['SIMCTL_CHILD_LS_DELAY'], '2100')
        raise RuntimeError('launch checked')

    def test_archive(self):
        archive = runpy.run_path(str(Path(__file__).with_name('export_raw.py')))['export']
        folder = self.work / 'batch'
        folder.mkdir(parents=True)
        record = dict(launches=[123], scenes=['list'], languages=['fr'], frames=1,
                      source=dict(changedAddedRemoved=[]))
        api['save'](folder / 'audit.json', record)
        name = 'list--fr.png'
        png = b'\x89PNG\r\n\x1a\n' + bytes(16)
        (folder / name).write_bytes(png)
        event = dict(file=name, native=False, sha256=hashlib.sha256(png).hexdigest())
        (folder / 'events.jsonl').write_text(json.dumps(dict(op='language',event=event)))
        out = self.work / 'raw'
        archive(folder, 'phone', out)
        self.assertEqual((out / 'phone/fr/list.png').read_bytes(),png)
        with self.assertRaises(FileExistsError):
            archive(folder, 'phone', out)
        with self.assertRaises(ValueError):
            archive(folder, '../escape', self.work/'bad')
        (folder / name).write_bytes(png + b'changed')
        with self.assertRaisesRegex(ValueError,'Invalid frame'):
            archive(folder, 'phone', self.work/'edited')

    def test_audit(self):
        self.prepare()
        out=self.work/'batch'
        out.mkdir()
        api['save'](self.work/'app.json',{'languages':['en','de']})
        launch=dict(pid=7,native=False,original='en',session='s')
        rows=[dict(launch=launch)]
        for index,scene in enumerate(self.plan['scenes']):
            for language in ([None] if index else [])+['en','de']:
                event=dict(launch,lang=language or 'de',serial=len(rows),transitions=index,
                           visits=self.plan['scenes'][:index+1],instance=f'controller {index}')
                if language:
                    p=out/f'{scene}--{language}.png'
                    p.write_bytes(p.name.encode())
                    event.update(file=p.name,sha256=api['digest'](p))
                rows.append(dict(op='language' if language else 'next',event=event))
        def run():
            (out/'events.jsonl').write_text('\n'.join(json.dumps(r) for r in rows))
            return api['audit'](self.work)
        self.assertEqual(run()['frames'],4)
        for key,value in [('pid',8),('instance','replacement'),('lang','en'),('transitions',2),
                          ('visits',['feed','detail','detail']),('serial',0)]:
            original=rows[-1]['event'][key]
            rows[-1]['event'][key]=value
            with self.subTest(key=key), self.assertRaises(ValueError):
                run()
            rows[-1]['event'][key]=original
        p.write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError,'Bad frame'):
            run()
        rows.pop()
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            run()


if __name__=='__main__':
    unittest.main()
