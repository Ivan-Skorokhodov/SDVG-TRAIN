import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

def load(name, path):
    loader=importlib.machinery.SourceFileLoader(name,str(path))
    spec=importlib.util.spec_from_loader(name,loader)
    mod=importlib.util.module_from_spec(spec); loader.exec_module(mod)
    return mod

packet=load('qualification_packet',ROOT/'scripts/qualification_packet.py')
jest=load('check_jest_identities',ROOT/'scripts/check-jest-identities')

class PacketTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.local={'stage':'QUALIFICATION','qualification':'INCONCLUSIVE','baseline_repro':'NOT_RUN','upstream_commit':'a','upstream_tree':'b','ready_for_ab':False,'main_ab_authorized':False,'production_trust':False}
        self.handoff={**self.local,'gates':[{'gate_id':g,'status':'PENDING'} for g in sorted(packet.GATES)]}
        self.source={'commit':'a','tree':'b'}
        (self.root/'owner-handoff.json').write_text(json.dumps(self.handoff))
        self.manifest=self.root/'SHA256SUMS'
        self.manifest.write_text(hashlib.sha256((self.root/'owner-handoff.json').read_bytes()).hexdigest()+'  owner-handoff.json\n')
    def test_valid(self):
        self.assertEqual(packet.verify_manifest(self.root),1)
        self.assertEqual(len(packet.verify_status(self.local,self.handoff,self.source)),18)
    def test_extra_file(self):
        (self.root/'extra').write_text('extra')
        with self.assertRaises(ValueError): packet.verify_manifest(self.root)
    def test_tamper(self):
        (self.root/'owner-handoff.json').write_text('{}')
        with self.assertRaises(ValueError): packet.verify_manifest(self.root)
    def test_missing(self):
        (self.root/'owner-handoff.json').unlink()
        with self.assertRaises(ValueError): packet.verify_manifest(self.root)
    def test_duplicate_manifest(self):
        self.manifest.write_text(self.manifest.read_text()*2)
        with self.assertRaises(ValueError): packet.verify_manifest(self.root)
    def test_traversal(self):
        self.manifest.write_text('0'*64+'  ../outside\n')
        with self.assertRaises(ValueError): packet.verify_manifest(self.root)
    def test_symlink(self):
        (self.root/'extra').symlink_to('/etc/passwd')
        with self.assertRaises(ValueError): packet.verify_manifest(self.root)
    def test_invalid_gate(self):
        self.handoff['gates'][0]['status']='GREEN'
        with self.assertRaises(ValueError): packet.verify_status(self.local,self.handoff,self.source)
    def test_duplicate_gate(self):
        self.handoff['gates'][1]=self.handoff['gates'][0]
        with self.assertRaises(ValueError): packet.verify_status(self.local,self.handoff,self.source)
    def test_wrong_source(self):
        with self.assertRaises(ValueError): packet.verify_status(self.local,self.handoff,{'commit':'c','tree':'b'})
    def test_no_authorization(self):
        self.local['ready_for_ab']=self.handoff['ready_for_ab']=True
        with self.assertRaises(ValueError): packet.verify_status(self.local,self.handoff,self.source)
    def test_boolean_type(self):
        self.handoff['ready_for_ab']=0
        with self.assertRaises(ValueError): packet.verify_status(self.local,self.handoff,self.source)
    def test_duplicate_json_key(self):
        p=self.root/'owner-handoff.json'; p.write_text('{"a":1,"a":2}')
        with self.assertRaises(ValueError): packet.read_json(p)

class JestTests(unittest.TestCase):
    def setUp(self):
        self.expected={'suite_path':'a/spec.ts','full_names':['first','second']}
        self.report={'testResults':[{'name':'/checkout/a/spec.ts','status':'passed','assertionResults':[{'status':'passed','fullName':n} for n in self.expected['full_names']]}],'numTotalTestSuites':1,'numPassedTestSuites':1,'success':True,'numTotalTests':2,'numPassedTests':2,**{k:0 for k in ('numFailedTests','numPendingTests','numTodoTests','numFailedTestSuites','numPendingTestSuites')}}
    def test_valid(self): jest.check(self.report,self.expected)
    def test_same_count_wrong_names(self):
        self.report['testResults'][0]['assertionResults'][0]['fullName']='fake'
        with self.assertRaises(AssertionError): jest.check(self.report,self.expected)
    def test_zero_tests(self):
        self.report['testResults'][0]['assertionResults']=[]
        with self.assertRaises(AssertionError): jest.check(self.report,self.expected)
    def test_duplicate_names(self):
        self.report['testResults'][0]['assertionResults'][0]['fullName']='second'
        with self.assertRaises(AssertionError): jest.check(self.report,self.expected)
    def test_interruption(self):
        self.report['wasInterrupted']=True
        with self.assertRaises(AssertionError): jest.check(self.report,self.expected)

class SourceTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.up=self.root/'up'; self.up.mkdir()
        self.git(self.up,'init','-q')
        (self.up/'tracked').write_text('tracked\n')
        (self.up/'.gitignore').write_text('ignored\n')
        self.git(self.up,'add','.')
        self.git(self.up,'-c','user.name=Test','-c','user.email=test@invalid','commit','-qm','base')
        self.lab=self.root/'lab'; (self.lab/'scripts').mkdir(parents=True)
        shutil.copy2(ROOT/'scripts/source',self.lab/'scripts/source')
        (self.lab/'source.env').write_text(f'MEDUSA_ORIGIN={self.up.as_uri()}\nMEDUSA_COMMIT={self.git(self.up,"rev-parse","HEAD")}\nMEDUSA_TREE={self.git(self.up,"rev-parse","HEAD^{tree}")}\n')
        self.assertEqual(self.invoke('fetch').returncode,0)
    def git(self,path,*args):
        return subprocess.check_output(['git','-C',str(path),*args],text=True).strip()
    def invoke(self,action):
        return subprocess.run(['bash',str(self.lab/'scripts/source'),action],capture_output=True,text=True)
    def test_clean_pin(self): self.assertEqual(self.invoke('verify').returncode,0)
    def test_ignored_file(self):
        (self.lab/'source/ignored').write_text('untracked ignored content')
        self.assertNotEqual(self.invoke('verify').returncode,0)
    def test_dirty_source(self):
        (self.lab/'source/tracked').write_text('changed')
        self.assertNotEqual(self.invoke('verify').returncode,0)
    def test_symlink_root(self):
        source=self.lab/'source'; original=self.lab/'original'; source.rename(original)
        source.symlink_to(original,target_is_directory=True)
        self.assertNotEqual(self.invoke('verify').returncode,0)

class PreflightTests(unittest.TestCase):
    def test_preflight_emits_manifest_and_json(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        lab=Path(temp.name)
        (lab/'scripts').mkdir()
        shutil.copy2(ROOT/'scripts/qualification-preflight',lab/'scripts/qualification-preflight')
        (lab/'runs').mkdir()
        proc=subprocess.run(['python3',str(lab/'scripts/qualification-preflight')],
                            capture_output=True,text=True,timeout=180)
        self.assertEqual(proc.returncode,0,proc.stderr)
        out=next((lab/'runs').glob('qualification-preflight-*'))
        report=json.loads((out/'preflight.json').read_text())
        self.assertEqual(report['schema'],'medusa-lab-preflight/1')
        self.assertIsInstance(report['resource_feasible_for_docker_baseline'],bool)
        self.assertIsInstance(report['blockers'],list)
        self.assertIsInstance(report['elapsed_seconds'],float)
        self.assertEqual(report['cost']['estimated_cost_usd'],0)
        for key in ('host','source','requirements','gates_not_covered_here'):
            self.assertIn(key,report)
        for key in ('cgroup','disk','tools','services','caches','network'):
            self.assertIn(key,report['host'])
        checked=subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=out,capture_output=True,text=True)
        self.assertEqual(checked.returncode,0,checked.stderr)
        # A preflight is not an execution grant, even when resources look fine.
        self.assertEqual(report['gates_not_covered_here']['runtime_scope_confirmed'],False)


class PreflightLogicTests(unittest.TestCase):
    def test_low_docker_root_disk_and_inodes_block_feasibility(self):
        pre=load('qualification_preflight',ROOT/'scripts/qualification-preflight')
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        lab=Path(temp.name)
        docker_root=lab/'docker-root'
        docker_root.mkdir()
        original_lab=pre.LAB
        pre.LAB=lab
        try:
            pre.disk=lambda path:{'path':str(path),'total_gib':100,'free_gib':0.5,'used_percent':99,
                                  'inodes_total':1000,'inodes_free':0}
            pre.docker_state=lambda:{'available':True,'server':'test','compose':'test',
                                     'info':{'docker_root_dir':str(docker_root)},'system_df':{}}
            pre.meminfo=lambda:{'MemTotal':16*1024**3,'MemAvailable':8*1024**3}
            pre.tool_versions=lambda:{}
            pre.cache_sizes=lambda:{}
            pre.network_probe=lambda:{'reachable':False}
            pre.listening_port=lambda port:False
            pre.cgroup=lambda:{'files':{'memory.max':str(1024**3),'memory.current':str(int(0.75*1024**3)),'cpu.max':'50000 100000'},
                               'version':2,'own':{'v2':'/test','v1':{}}}
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(pre.main(),0)
        finally:
            pre.LAB=original_lab
        report=json.loads(next((lab/'runs').glob('qualification-preflight-*/preflight.json')).read_text())
        self.assertFalse(report['resource_feasible_for_docker_baseline'])
        joined=' '.join(report['blockers'])
        self.assertIn('DOCKER_ROOT_DISK_FREE_',joined)
        self.assertIn('DOCKER_ROOT_INODES_FREE_',joined)
        self.assertIn('CGROUP_MEMORY_MAX_',joined)
        self.assertIn('CGROUP_CPU_MAX_',joined)
        self.assertIn('CGROUP_MEMORY_AVAILABLE_',joined)
        self.assertIn('cgroup',report['host'])
        self.assertIn('own',report['host']['cgroup'])


class CheckQualificationTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.up=self.root/'up'; self.up.mkdir()
        self.git(self.up,'init','-q')
        (self.up/'tracked').write_text('tracked\n')
        self.git(self.up,'add','.')
        self.git(self.up,'-c','user.name=Test','-c','user.email=test@invalid','commit','-qm','base')
        self.lab=self.root/'lab'
        for name in ('source','check-qualification'):
            target=self.lab/'scripts'/name; target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/'scripts'/name,target)
        shutil.copy2(ROOT/'scripts/qualification_packet.py',self.lab/'scripts/qualification_packet.py')
        self.commit=self.git(self.up,'rev-parse','HEAD')
        self.tree=self.git(self.up,'rev-parse','HEAD^{tree}')
        (self.lab/'source.env').write_text(
            f'MEDUSA_ORIGIN={self.up.as_uri()}\nMEDUSA_COMMIT={self.commit}\nMEDUSA_TREE={self.tree}\n')
        fetched=subprocess.run(['bash',str(self.lab/'scripts/source'),'fetch'],capture_output=True,text=True)
        self.assertEqual(fetched.returncode,0,fetched.stderr)
        local=json.loads((ROOT/'qualification-17865.json').read_text())
        local.update(upstream_commit=self.commit,upstream_tree=self.tree)
        self.local=local
        (self.lab/'qualification-17865.json').write_text(json.dumps(local))
        self.packet=self.root/'packet'; self.packet.mkdir()
        handoff={**local,'gates':[{'gate_id':g,'status':'PENDING'} for g in sorted(packet.GATES)]}
        (self.packet/'owner-handoff.json').write_text(json.dumps(handoff))
        self.write_manifest()

    def git(self,path,*args):
        return subprocess.check_output(['git','-C',str(path),*args],text=True).strip()

    def write_manifest(self):
        entries=[f'{hashlib.sha256((self.packet/"owner-handoff.json").read_bytes()).hexdigest()}  owner-handoff.json']
        (self.packet/'SHA256SUMS').write_text('\n'.join(entries)+'\n')

    def invoke(self):
        return subprocess.run(['bash',str(self.lab/'scripts/check-qualification'),str(self.packet)],
                              capture_output=True,text=True)

    def test_valid_packet(self):
        proc=self.invoke()
        self.assertEqual(proc.returncode,0,proc.stderr)
        self.assertIn('"packet_integrity": "PASS"',proc.stdout)
        self.assertIn('"authority_verified": false',proc.stdout)

    def test_extra_file_rejected(self):
        (self.packet/'extra').write_text('x')
        proc=self.invoke()
        self.assertNotEqual(proc.returncode,0)
        self.assertIn('Manifest coverage mismatch',proc.stderr)

    def test_wrong_gate_rejected(self):
        handoff=json.loads((self.packet/'owner-handoff.json').read_text())
        handoff['gates'][0]['status']='GREEN'
        (self.packet/'owner-handoff.json').write_text(json.dumps(handoff))
        self.write_manifest()
        proc=self.invoke()
        self.assertNotEqual(proc.returncode,0)
        self.assertIn('Invalid gate status',proc.stderr)


if __name__=='__main__': unittest.main()
