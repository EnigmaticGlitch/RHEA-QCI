"""Seal and verify a hash manifest for the derived investigation artifacts."""
import argparse,hashlib,importlib.util,json,os,pathlib,sys
class Done(Exception):pass
def main(kit,folder,verify):
    kit=kit.resolve();folder=folder.resolve()
    sys.path.insert(0,str(kit))
    spec=importlib.util.spec_from_file_location('audit48',kit/'audit_v48.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    def run(root):
        from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
        from segmented_substrate import canonical
        files=['diagnose_v48.py','scope_currency_probe.py','summarize_diagnostics.py','authenticate_bundle.py','diagnostic_ledger_v48.json','diagnostic_receipts_v48.json','diagnostic_provenance_v48.json','scope_currency_probe_v48.json','diagnostic_summary_v48.json','review_notes_v48.json','failure_review_v48.csv','RHEA_v48_Root_Cause_Report.md']
        manifest={n:hashlib.sha256((folder/n).read_bytes()).hexdigest() for n in files}
        raw=canonical(manifest)
        crypto=RHEACryptoMethod();crypto._root=(folder/'RHEA_v48_Diagnostic_Key.bin').read_bytes()
        ctx='v48/causal-review/manifest'
        if verify:
            assert json.loads((folder/'diagnostic_manifest_v48.json').read_text())==manifest
            assert crypto.open((folder/'diagnostic_manifest_v48.bin').read_bytes(),context=ctx,purpose='diagnostic-manifest')==raw
        else:
            packet=crypto.seal(raw,context=ctx,purpose='diagnostic-manifest')
            assert crypto.open(packet,context=ctx,purpose='diagnostic-manifest')==raw
            (folder/'diagnostic_manifest_v48.json').write_text(json.dumps(manifest,indent=2))
            (folder/'diagnostic_manifest_v48.bin').write_bytes(packet)
        crypto.close();print('Authenticated manifest over',len(manifest),'investigation files');raise Done
    cwd=pathlib.Path.cwd();argv=sys.argv;sys.argv=[str(kit/'audit_v48.py')];mod.run=run
    try:mod.main()
    except Done:pass
    finally:sys.argv=argv;os.chdir(cwd)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--kit',required=True,type=pathlib.Path);p.add_argument('--verify',action='store_true');p.add_argument('--folder',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent);a=p.parse_args();main(a.kit,a.folder,a.verify)
