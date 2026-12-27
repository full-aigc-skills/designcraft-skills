"""独立技能源本地合同；不运行原生程序。"""
import importlib.util
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
DOMAIN=json.loads((ROOT/'skill-suite.json').read_text())['domain']

class PackageContract(unittest.TestCase):
    def test_registered_scene_candidate_detects_tampered_content(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture=Path(temp)/'package'
            shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('.git','openspec','__pycache__','.DS_Store'))
            self._validate_fixture(fixture)
            path=fixture/'skills/designcraft-scenario-playbooks/SKILL.md'
            path.write_text(path.read_text()+'\nchanged candidate\n')
            with self.assertRaisesRegex(ValueError,'candidate_digest_mismatch'):
                self._validate_fixture(fixture)

    def test_default_trigger_covers_incomplete_outline_and_document_trigger_is_atomic(self):
        use=(ROOT/'skills/designcraft-use/SKILL.md').read_text()
        document=(ROOT/'skills/designcraft-cli-document/SKILL.md').read_text()
        use_description=re.search(r'^description:\s*(.+)$',use,re.M).group(1)
        document_description=re.search(r'^description:\s*(.+)$',document,re.M).group(1)
        self.assertIn('缺失大纲',use_description)
        self.assertIn('完成版式',use_description)
        self.assertIn('已保存',document_description)
        self.assertIn('不创建空白工程或新文档',document)
        for default_trigger in ('大纲','素材制作','可编辑文档','新建空白文档'):
            self.assertNotIn(default_trigger,document_description)

    def _validate_fixture(self, fixture):
        spec=importlib.util.spec_from_file_location('validator_fixture',fixture/'scripts/validate_package.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=fixture
        return module.validate()

    def test_codex_invocation_policy_rejects_missing_or_ambiguous_values(self):
        for name, value in (('designcraft-use', 'false'), ('designcraft-cli-export', 'false'), ('designcraft-cli', '"false"'), ('designcraft-cli-layout', 'False'), ('designcraft-cli-document', 'false\n  allow_implicit_invocation: true'), ('designcraft-cli-setup', None)):
            with self.subTest(skill=name, value=value), tempfile.TemporaryDirectory() as temp:
                fixture=Path(temp)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
                path=fixture/'skills'/name/'agents/openai.yaml';path.parent.mkdir(exist_ok=True)
                if value is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_text('policy:\n  allow_implicit_invocation: '+value+'\n')
                with self.assertRaisesRegex(ValueError,'skill_invocation_policy_invalid'):
                    self._validate_fixture(fixture)

    def test_codex_skill_budget_counts_utf8_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            fixture=Path(temp)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
            path=fixture/'skills/designcraft-cli-layout/SKILL.md'
            path.write_text(path.read_text()+'\n'+'汉'*2600)
            with self.assertRaisesRegex(ValueError,'skill_host_byte_budget_exceeded'):
                self._validate_fixture(fixture)

    def test_structure_and_resources(self):
        p=ROOT/'scripts/validate_package.py'
        spec=importlib.util.spec_from_file_location('validator',p)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        self.assertEqual(module.validate()['skills'],6)

    def test_broken_local_markdown_reference_is_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__'))
            path=fixture/'skills/designcraft-use/SKILL.md';path.write_text(path.read_text()+'\n[missing](references/not-present.md)\n')
            spec=importlib.util.spec_from_file_location('validator_fixture',fixture/'scripts/validate_package.py')
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=fixture
            with self.assertRaisesRegex(ValueError,'broken_skill_markdown_link'):
                module.validate()

    def test_workflow_quality_requires_success_and_refusal_recovery_cases(self):
        mutations=(
            ('missing_example_link',lambda fixture:(fixture/'skills/designcraft-use/SKILL.md').write_text((fixture/'skills/designcraft-use/SKILL.md').read_text().replace('[场景示例](examples/workflow-cases.md)','')),'entry_contract'),
            ('missing_recovery_case',lambda fixture:(fixture/'skills/designcraft-use/examples/workflow-cases.md').write_text((fixture/'skills/designcraft-use/examples/workflow-cases.md').read_text().replace('## 拒绝与恢复示例：无关请求或结果未知','## 边界示例：无关请求或结果未知')),'scenario_missing'),
            ('missing_next_step',lambda fixture:(fixture/'skills/designcraft-use/examples/workflow-cases.md').write_text((fixture/'skills/designcraft-use/examples/workflow-cases.md').read_text().replace('**安全下一步：**','**后续：**')),'recovery_case_incomplete'),
        )
        for label,mutate,error in mutations:
            with self.subTest(contract=label),tempfile.TemporaryDirectory() as t:
                fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
                mutate(fixture)
                with self.assertRaisesRegex(ValueError,'skill_workflow_quality_invalid:designcraft-use:'+error):
                    self._validate_fixture(fixture)

    def test_cross_skill_relative_reference_is_rejected_even_when_target_exists(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__'))
            path=fixture/'skills/designcraft-use/SKILL.md';path.write_text(path.read_text()+'\n[other skill](../designcraft-cli/SKILL.md)\n')
            spec=importlib.util.spec_from_file_location('cross_skill_validator',fixture/'scripts/validate_package.py')
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=fixture
            with self.assertRaisesRegex(ValueError,'cross_skill_relative_link'):
                module.validate()

    def test_command_coverage_requires_a_single_valid_owner(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__'))
            path=fixture/'command-coverage.json';coverage=json.loads(path.read_text());coverage['gatewayActions'][0]['ownerSkill']='missing-skill';path.write_text(json.dumps(coverage))
            spec=importlib.util.spec_from_file_location('coverage_validator',fixture/'scripts/validate_package.py')
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=fixture
            with self.assertRaisesRegex(ValueError,'command_owner_invalid'):
                module.validate()

    def test_native_catalog_requires_cli_binary_and_catalog_identity(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
            path=fixture/'command-coverage.json';coverage=json.loads(path.read_text());coverage['nativeCatalogStatus']='DISCOVERED';coverage.pop('nativeCatalogIdentity',None);coverage['nativeCommands']=[{'id':'file.new','ownerSkill':'designcraft-cli','validationStatus':'DISCOVERED'}];path.write_text(json.dumps(coverage))
            with self.assertRaisesRegex(ValueError,'native_catalog_identity_invalid'):
                self._validate_fixture(fixture)

    def test_native_catalog_identity_accepts_versioned_hash_bound_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
            result=self._validate_fixture(fixture)
            self.assertEqual(result['nativeInstallation'],'NOT_RUN')
            coverage=json.loads((fixture/'command-coverage.json').read_text())
            self.assertEqual(coverage['nativeCatalogIdentity']['cliVersion'],'0.2.1')
            self.assertEqual(len(coverage['nativeCommands']),432)

    def test_research_source_inventory_cannot_be_promoted_to_native_catalog(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
            path=fixture/'research-command-inventory.json';inventory=json.loads(path.read_text());inventory['commands'][0]['validationStatus']='NATIVE_TESTED';path.write_text(json.dumps(inventory))
            with self.assertRaisesRegex(ValueError,'research_inventory_invalid'):
                self._validate_fixture(fixture)

    def test_native_catalog_coverage_matches_fixed_catalog_exactly(self):
        coverage=json.loads((ROOT/'command-coverage.json').read_text())
        catalog=json.loads((ROOT/coverage['nativeCatalogEvidence']).read_text())
        self.assertEqual(coverage['researchSourceInventory'],'research-command-inventory.json')
        self.assertEqual(coverage['nativeCatalogStatus'],'DISCOVERED')
        self.assertEqual(len(coverage['nativeCommands']),len(catalog))
        self.assertTrue(all(item['validationStatus']=='DISCOVERED' for item in coverage['nativeCommands']))

    def test_native_catalog_coverage_rejects_duplicate_omitted_research_and_unverified_commands(self):
        mutations=(
            ('duplicate',lambda c:c['nativeCommands'].__setitem__(0,dict(c['nativeCommands'][1])),'command_coverage_invalid'),
            ('omitted',lambda c:c['nativeCommands'].pop(),'native_catalog_coverage_mismatch'),
            ('research_only',lambda c:c['nativeCommands'].__setitem__(0,{**c['nativeCommands'][0],'id':'research-only-command'}),'native_catalog_coverage_mismatch'),
            ('unverified',lambda c:c['nativeCommands'][0].__setitem__('validationStatus','DOCUMENTED'),'native_catalog_unverified_command'),
        )
        for label,mutate,error in mutations:
            with self.subTest(case=label),tempfile.TemporaryDirectory() as t:
                fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
                path=fixture/'command-coverage.json';coverage=json.loads(path.read_text());mutate(coverage);path.write_text(json.dumps(coverage))
                with self.assertRaisesRegex(ValueError,error):self._validate_fixture(fixture)

    def test_routing_matrix_requires_every_skill_and_unrelated_examples(self):
        with tempfile.TemporaryDirectory() as t:
            fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
            path=fixture/'skill-routing.json';routing=json.loads(path.read_text());routing['routes'][0]['skill']='missing-skill';path.write_text(json.dumps(routing))
            with self.assertRaisesRegex(ValueError,'skill_routing_matrix_invalid'):
                self._validate_fixture(fixture)

    def test_invalid_skill_set_frontmatter_length_and_resource_are_rejected(self):
        mutations=(
            ('skill_set',lambda fixture:(fixture/'skills/extra').mkdir()),
            ('frontmatter',lambda fixture:(fixture/'skills/designcraft-use/SKILL.md').write_text('---\nname: wrong\ndescription: invalid\n---\n')),
            ('line_limit',lambda fixture:(fixture/'skills/designcraft-use/SKILL.md').write_text((fixture/'skills/designcraft-use/SKILL.md').read_text()+'\n'+'\n'.join('extra' for _ in range(500)))),
            ('resource_drift',lambda fixture:(fixture/'skills/designcraft-use/scripts/cli.py').write_text('drift')),
        )
        for label,mutate in mutations:
            with self.subTest(contract=label),tempfile.TemporaryDirectory() as t:
                fixture=Path(t)/'package';shutil.copytree(ROOT,fixture,ignore=shutil.ignore_patterns('openspec','__pycache__','.DS_Store'))
                mutate(fixture)
                with self.assertRaises(ValueError):
                    self._validate_fixture(fixture)

    def test_each_registered_cli_skill_gateway_runs_alone_in_python_isolated_mode(self):
        raw=[{'name':'doc_info','input_schema':{'type':'object','properties':{}}}] if DOMAIN=='printcraft' else [{'id':'file.new','label':'New','params':'','menu':['File']}]
        for source in sorted(ROOT/'skills'/name for name in json.loads((ROOT/'skill-suite.json').read_text())['skills']):
            with self.subTest(skill=source.name),tempfile.TemporaryDirectory(prefix='独立 技能 ') as t:
                root=Path(t);skill=root/source.name;shutil.copytree(source,skill)
                catalog=root/'catalog.json';catalog.write_text(json.dumps(raw))
                plan=root/'plan.json';plan.write_text(json.dumps({'domain':DOMAIN,'steps':[{'command':raw[0].get('name',raw[0].get('id')),'params':{}}]}))
                cli=[sys.executable,'-I','-B',str(skill/'scripts/commands.py')]
                for action,args in (('list',[]),('describe',[raw[0].get('name',raw[0].get('id'))]),('check',[str(plan)])):
                    with self.subTest(action=action):
                        out=subprocess.run([*cli,action,*args,'--catalog',str(catalog)],capture_output=True,text=True)
                        self.assertEqual(out.returncode,0,out.stdout+out.stderr)
                        reply=json.loads(out.stdout)
                        if action=='list':self.assertEqual(reply['count'],1)
                        if action=='describe':self.assertEqual(reply['id'],raw[0].get('name',raw[0].get('id')))
                        if action=='check':self.assertEqual(reply['structuralCheck'],'PASS')

    def test_invalid_native_subcommand_rejects_before_installation(self):
        with tempfile.TemporaryDirectory() as t:
            runtime=Path(t)/'runtime'
            out=subprocess.run([sys.executable,'-I','-B',str(ROOT/'skills'/f'{DOMAIN}-use'/'scripts/cli.py'),'--runtime-home',str(runtime),'--','sh'],capture_output=True,text=True)
            self.assertNotEqual(out.returncode,0)
            self.assertIn('unsupported_cli_subcommand',out.stderr)
            self.assertFalse(runtime.exists())

    def test_offline_catalog_cannot_start_run_or_create_output(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);catalog=root/'catalog.json';catalog.write_text(json.dumps([{'id':'file.new','label':'New','params':'','menu':['File']}]))
            plan=root/'plan.json';plan.write_text(json.dumps({'domain':DOMAIN,'steps':[{'command':'file.new','params':{}}]}))
            runtime=root/'runtime';output=root/'output'
            out=subprocess.run([sys.executable,'-I','-B',str(ROOT/'skills'/f'{DOMAIN}-use'/'scripts/commands.py'),'run',str(plan),'--catalog',str(catalog),'--runtime-home',str(runtime),'--output',str(output)],capture_output=True,text=True)
            self.assertNotEqual(out.returncode,0)
            self.assertIn('run_requires_live_catalog_and_new_output',out.stdout+out.stderr)
            self.assertFalse(runtime.exists())
            self.assertFalse(output.exists())

if __name__=='__main__':unittest.main()
