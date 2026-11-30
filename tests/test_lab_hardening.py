import hashlib
import importlib.machinery
import importlib.util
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

if __name__=='__main__': unittest.main()
