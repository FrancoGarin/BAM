"""Local synthetic checks of the actual notebook Tool cell (no GUI, no network).
Run: python -m unittest discover -s tests -v
"""
import ast
import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scipy import ndimage as ndi
from scipy.interpolate import griddata
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

NOTEBOOK = Path(__file__).resolve().parents[1] / 'BAM.ipynb'
SOURCE = next(''.join(c['source']) for c in json.loads(NOTEBOOK.read_text(encoding='utf-8'))['cells'] if c['cell_type']=='code' and 'NODATA_POLICY =' in ''.join(c['source']))


def tool_namespace(source=SOURCE, **settings):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in settings:
            node.value = ast.Constant(settings[node.targets[0].id])
    ast.fix_missing_locations(tree)
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            exec(compile(tree,'<BAM Tool>','exec'),ns)
        finally:
            plt.close('all')
    return ns


def helpers():
    names = {'read_validated_band','raster_validity_report','enforce_nodata_policy','masked_threshold_and_fill','masked_overlap','write_validity_raster'}
    tree=ast.parse(SOURCE)
    tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    ns=dict(np=np, rasterio=rasterio, ndi=ndi, griddata=griddata, Path=Path, safe_output_destination=lambda p:str(p))
    exec(compile(tree,'<BAM helpers>','exec'),ns)
    return ns


def write_input(path,a,nodata=None,mask=None):
    with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
        with rasterio.open(path,'w',driver='GTiff',height=a.shape[0],width=a.shape[1],count=1,dtype=a.dtype,transform=from_origin(500000,3000000,10,10),crs='EPSG:32617',nodata=nodata) as dst:
            dst.write(a,1)
            if mask is not None: dst.write_mask(mask)


class TestNoData(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name); self.h=helpers()
        self.a=np.zeros((8,8),dtype=np.float32); self.a[1:5,1:5]=1
        self.b=np.zeros_like(self.a); self.b[2:6,2:6]=2

    def run_tool(self, policy, a=None,b=None, mask=None, nodata=None, mode='S2M', source=SOURCE, output='out', **extra):
        write_input(self.root/'a.tif',self.a if a is None else a,nodata=nodata,mask=mask)
        write_input(self.root/'b.tif',self.b if b is None else b)
        settings=dict(INPUT_PATH=str(self.root),INDEPENDENT_RASTER_NAME='a.tif',DEPENDENT_RASTER_NAME='b.tif',PROJECT_DIR=str(self.root/output),RUN_ID='TEST_001',NODATA_POLICY=policy,COMP_MODE=mode,MANUAL_PLR=False,SKELETON_AGGREGATED_PLR=True,PLOT_MAX_DISTANCES=False,SAVE_PLOTS=False,AUTO_RASTER_RESOURCE_LIMITS=False)
        settings.update(extra)
        return tool_namespace(source,**settings)

    def test_masks_and_nonfinite_union(self):
        a=self.a.copy(); a[0,0]=np.nan; a[0,1]=np.inf; a[0,2]=-np.inf; a[0,3]=-9999
        write_input(self.root/'a.tif',a,nodata=-9999)
        _,_,m,n=self.h['read_validated_band'](self.root/'a.tif')
        self.assertEqual(m.sum(),1); self.assertEqual(n.sum(),3)
        v,r=self.h['raster_validity_report'](m,n,m,n,'MASK')
        self.assertEqual(r['INVALID_IN_BOTH'],4); self.assertEqual(r['EXCLUDED_PIXELS'],4); self.assertEqual(v.sum(),60)

    def test_reject_before_outputs(self):
        a=self.a.copy(); a[0,0]=-9999
        with self.assertRaisesRegex(ValueError,'REJECT:'):
            self.run_tool('REJECT',a=a,nodata=-9999)
        self.assertFalse((self.root/'out').exists())

    def test_no_common_area(self):
        with self.assertRaisesRegex(ValueError,'no common valid'):
            self.run_tool('MASK',mask=np.zeros_like(self.a,dtype=bool))
        self.assertFalse((self.root/'out').exists())

    def test_mask_counts_and_export(self):
        mask=np.ones_like(self.a,dtype=bool); mask[1,1]=False; mask[2,2]=False
        ns=self.run_tool('MASK',mask=mask)
        self.assertEqual(ns['validity_report']['EXCLUDED_PIXELS'],2)
        self.assertAlmostEqual(ns['JSC'],100*8/21)
        self.assertEqual(ns['PLR'],'N/A'); self.assertEqual(ns['ft_JSC'],'N/A')
        files=list((self.root/'out').rglob('*.tif')); self.assertEqual(len(files),6)
        for path in files:
            with rasterio.open(path) as src:
                if path.name.endswith('_CommonValidity.tif'):
                    self.assertTrue((src.read(1)==mask).all()); self.assertTrue((src.read_masks(1)==255).all())
                else: self.assertTrue(((src.read_masks(1)>0)==mask).all())
                self.assertIsNone(src.nodata)
                self.assertEqual(src.crs.to_epsg(),32617)
            self.assertFalse(Path(str(path)+'.msk').exists())
        with next((self.root/'out').glob('*.csv')).open() as f: row=next(csv.DictReader(f))
        self.assertEqual(row['ANALYSIS_SCOPE'],'MASK_OVERLAP_ONLY'); self.assertEqual(row['EXCLUDED_PIXELS'],'2')

    def test_holes_all_methods(self):
        a=np.full((9,9),2.,dtype=float); a[4,4]=0; a[1,1]=0; a[1,2]=0; a[7,7]=0; a[0,7]=0
        valid=np.ones_like(a,dtype=bool); valid[1,2]=False; valid[7,7]=False
        for method in ('constant','mean','median','nearest_neighbor','bilinear','bicubic'):
            with self.subTest(method=method):
                z=self.h['masked_threshold_and_fill'](a,valid,0,True,5,method)
                self.assertAlmostEqual(z[4,4],1 if method=='constant' else 2,places=6)
                self.assertEqual(z[1,1],0); self.assertEqual(z[1,2],0); self.assertEqual(z[7,7],0); self.assertEqual(z[0,7],0)

    def test_mask_modes_and_empty_features(self):
        valid=np.ones_like(self.a,dtype=bool); valid[0,0]=False
        for mode in ('M2M','S2S'):
            ns=self.run_tool('MASK',mask=valid,mode=mode,output=mode)
            self.assertAlmostEqual(ns['JSC'],100*9/23); self.assertEqual(ns['PREC'],'N/A')
        ns=self.run_tool('MASK',a=np.zeros_like(self.a),b=np.zeros_like(self.b),mask=valid,output='empty')
        self.assertTrue(np.isnan(ns['JSC']))

    def test_legacy_ignores_mask(self):
        mask=np.ones_like(self.a,dtype=bool); mask[2,2]=False
        ns=self.run_tool('LEGACY',mask=mask,mode='M2M')
        self.assertAlmostEqual(ns['JSC'],100*9/23)
        self.assertEqual(ns['validity_report']['COMMON_VALID_PIXELS'],63)
        self.assertEqual(ns['validity_report']['EXCLUDED_PIXELS'],0)

    def test_clean_all_policies(self):
        keys=('JSC','PREC','SENS','DSC','PLR','saPLR','ft_JSC','ft_PREC','ft_SENS','ft_DSC')
        baseline=self.run_tool('LEGACY',output='legacy')
        for policy in ('REJECT','MASK'):
            ns=self.run_tool(policy,output=policy)
            for key in keys:
                self.assertAlmostEqual(ns[key],baseline[key],msg=key)

    def test_old_csv_refused_before_writes(self):
        out=self.root/'out'; out.mkdir(); (out/'example_test_results.csv').write_text('OLD,HEADER\n')
        with self.assertRaisesRegex(ValueError,'CSV header differs'):
            self.run_tool('REJECT')
        self.assertEqual(list(out.iterdir()),[out/'example_test_results.csv'])

    def test_zero_nodata_collision_output(self):
        # A valid zero in output must not inherit an input's NoData=0 flag.
        a=np.array([[0,1],[0,1]],dtype=np.uint8); valid=np.array([[True,True],[False,True]])
        path=self.root/'test.tif'; profile=dict(transform=from_origin(0,10,1,1),crs='EPSG:32617',nodata=0)
        self.h['write_validity_raster'](path,a,profile,valid)
        with rasterio.open(path) as src:
            self.assertTrue(((src.read_masks(1)>0)==valid).all()); self.assertIsNone(src.nodata)

    def test_zero_override_restores_only_declared_zeros(self):
        a=self.a.copy(); a[0,0]=np.nan; a[0,1]=np.inf
        path=self.root/'a.tif'; write_input(path,a,nodata=0)
        details={}
        _,_,masked,nonfinite=self.h['read_validated_band'](path,True,details=details)
        self.assertFalse(masked.any()); self.assertEqual(nonfinite.sum(),2)
        self.assertEqual(details['restored_zeros'],46)
        a[0,2]=-9999; write_input(path,a,nodata=-9999)
        _,_,masked,nonfinite=self.h['read_validated_band'](path,True)
        self.assertEqual(masked.sum(),1); self.assertTrue(masked[0,2])

    def test_zero_override_preserves_explicit_masks(self):
        path=self.root/'a.tif'; valid=np.ones_like(self.a,dtype=bool); valid[0,0]=False; valid[2,2]=False
        write_input(path,self.a,nodata=0,mask=valid)
        _,_,masked,_=self.h['read_validated_band'](path,True)
        self.assertTrue(np.array_equal(masked,~valid))
        # Also verify an external GDAL mask.
        with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=False):
            with rasterio.open(self.root/'external.tif','w',driver='GTiff',height=8,width=8,count=1,dtype='float32',transform=from_origin(500000,3000000,10,10),crs='EPSG:32617',nodata=0) as dst:
                dst.write(self.a,1); dst.write_mask(valid)
        _,_,masked,_=self.h['read_validated_band'](self.root/'external.tif',True)
        self.assertTrue(np.array_equal(masked,~valid))

    def test_custom_mask_disambiguates_and_checks_grid(self):
        path=self.root/'a.tif'; custom=self.root/'custom.tif'; write_input(path,self.a,nodata=0)
        mask=np.ones((8,8),dtype=np.uint8); mask[0,0]=0; mask[2,2]=0
        write_input(custom,mask)
        _,_,masked,_=self.h['read_validated_band'](path,True,custom)
        self.assertTrue(np.array_equal(masked,mask==0))
        # Nonzero NoData cannot be restored by a custom mask.
        data=self.a.copy(); data[0,1]=-9999; write_input(path,data,nodata=-9999)
        _,_,masked,_=self.h['read_validated_band'](path,True,custom)
        self.assertTrue(masked[0,1]); self.assertEqual(masked.sum(),3)
        write_input(custom,mask,nodata=0)
        with self.assertRaisesRegex(ValueError,'valid 0/1'):
            self.h['read_validated_band'](path,True,custom)
        write_input(custom,mask[:7,:])
        with self.assertRaisesRegex(ValueError,'exactly match'):
            self.h['read_validated_band'](path,True,custom)

    def test_zero_override_full_tool_and_csv(self):
        with self.assertRaisesRegex(ValueError,'REJECT:'):
            self.run_tool('REJECT',nodata=0)
        for policy in ('REJECT','MASK'):
            ns=self.run_tool(policy,nodata=0,output=policy,INDEP_ZERO_IS_VALID=True)
            self.assertAlmostEqual(ns['JSC'],100*9/23)
            self.assertEqual(ns['analysis_scope'],'FULL')
            self.assertEqual(ns['validity_report']['INDEP_RESTORED_ZERO_PIXELS'],48)
            with next((self.root/policy).glob('*.csv')).open() as f: row=next(csv.DictReader(f))
            self.assertEqual(row['INDEP_ZERO_IS_VALID'],'True')
            self.assertEqual(row['INDEP_ORIGINAL_MASK_INVALID'],'48')
            self.assertEqual(row['COMMON_VALID_PIXELS'],'64')

    def test_custom_mask_full_tool(self):
        mask=np.ones((8,8),dtype=np.uint8); mask[0,0]=0
        write_input(self.root/'validity.tif',mask)
        ns=self.run_tool('MASK',nodata=0,INDEP_ZERO_IS_VALID=True,INDEP_VALIDITY_MASK_NAME='validity.tif')
        self.assertEqual(ns['analysis_scope'],'MASK_OVERLAP_ONLY')
        self.assertEqual(ns['validity_report']['EXCLUDED_PIXELS'],1)
        self.assertAlmostEqual(ns['JSC'],100*9/23)
        legacy=self.run_tool('LEGACY',output='legacy_mask_ignored',INDEP_ZERO_IS_VALID=True,
                             INDEP_VALIDITY_MASK_NAME='not_present.tif')
        self.assertFalse(legacy['validity_report']['INDEP_ZERO_IS_VALID'])
        self.assertEqual(legacy['validity_report']['INDEP_VALIDITY_MASK_NAME'],'')
        self.assertAlmostEqual(legacy['JSC'],100*9/23)

    def test_custom_mask_only_excludes(self):
        path=self.root/'a.tif'; custom=self.root/'custom.tif'
        write_input(path,self.a,nodata=0)
        mask=np.ones((8,8),dtype=np.uint8); mask[2,2]=0; mask[0,0]=0
        write_input(custom,mask)
        _,_,masked,_=self.h['read_validated_band'](path,False,custom)
        self.assertTrue(np.array_equal(masked,(self.a==0)|(mask==0)))
        _,_,masked,_=self.h['read_validated_band'](path,True,custom)
        self.assertTrue(np.array_equal(masked,mask==0))
        explicit=np.ones((8,8),dtype=bool); explicit[1,1]=False
        write_input(path,self.a,nodata=0,mask=explicit)
        _,_,masked,_=self.h['read_validated_band'](path,True,custom)
        self.assertTrue(np.array_equal(masked,(~explicit)|(mask==0)))

    def test_custom_mask_reject_and_independent_switches(self):
        mask=np.ones((8,8),dtype=np.uint8); mask[0,0]=0
        write_input(self.root/'validity.tif',mask)
        with self.assertRaisesRegex(ValueError,'REJECT:'):
            self.run_tool('REJECT',nodata=0,INDEP_ZERO_IS_VALID=True,
                          INDEP_VALIDITY_MASK_NAME='validity.tif')
        self.assertFalse((self.root/'out').exists())
        ns=self.run_tool('MASK',nodata=0,DEP_ZERO_IS_VALID=True,output='dep_only')
        self.assertEqual(ns['validity_report']['INDEP_RESTORED_ZERO_PIXELS'],0)
        self.assertEqual(ns['validity_report']['EXCLUDED_PIXELS'],48)
        self.assertTrue(ns['validity_report']['DEP_ZERO_IS_VALID'])
        with self.assertRaisesRegex(ValueError,'Boolean'):
            self.run_tool('REJECT',INDEP_ZERO_IS_VALID='True')

if __name__=='__main__': unittest.main()
