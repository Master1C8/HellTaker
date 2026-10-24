import base64
from copy import deepcopy
from io import BytesIO
import unittest
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_compiler import compile_blocks, compile_carrier
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow
from helltaker_localization.dialogue_rows import append_display_rows
from tools.build_shaped_dialogue_probe import SAMPLES

class DisplayCompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        original=core.PROJECT/'evidence/fitted-long-hi-dialogue-02/original-sharedassets0.assets'
        raw=original.read_bytes()
        manifest=core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')
        if core.sha(raw)!=manifest['sharedassets0.assets']['sha256']:raise ValueError('Original fixture changed')
        asset=next(o.assets_file for o in UnityPy.load(raw).objects)
        cls.target=bytes(asset.objects[358].read_typetree()['m_FontData'])
        cls.arabic=bytes(asset.objects[359].read_typetree()['m_FontData'])

    def donor(self,locale):
        if locale in ('ar','fa'):return self.arabic
        vendor=core.PROJECT/'resources/fonts/vendor/noto-complex'
        name='NotoSans'+{'he':'Hebrew','hi':'Devanagari','th':'Thai'}[locale]+'Latin-Regular.ttf'
        blob=(vendor/name).read_bytes()
        self.assertEqual(core.sha(blob),core.read_json(vendor/'provenance.json')['outputs'][name]['sha256'])
        return blob

    def block(self,text,node='node0',index=0):
        return {'nodeId':node,'indices':[index],'expectedSourceRows':['source'],
                'records':[{'id':'record'+str(index),'text':text}]}

    def test_all_five_scripts_preserve_one_logical_record_across_two_rows(self):
        table=core.join_table([('source','\r\n')])
        for locale in SAMPLES:
            with self.subTest(locale=locale):
                text=' '.join([SAMPLES[locale][0]]*2)
                block=self.block(text)
                payload,font,plan=compile_carrier(table,core.sha(table),[block],self.target,self.donor(locale),locale,
                    {'node0':[LayoutBudget(350,240,80,size) for size in (30,28,26,24,22,20)]})
                self.assertTrue(payload.startswith(table))
                lines=plan['remaps'][0]['lines']
                self.assertEqual(len(lines),2)
                self.assertEqual(''.join(line['logical'] for line in lines),text)
                self.assertEqual(plan['remaps'][0]['compiledIndices'],[1,2])
                self.assertEqual(plan['displayFontSha256'],core.sha(font))
                cmap=TTFont(BytesIO(font)).getBestCmap()
                for value,_ in core.split_table(payload)[1:]:
                    self.assertTrue(all(ord(c) in cmap for c in value))
                again=compile_carrier(table,core.sha(table),[block],self.target,self.donor(locale),locale,
                    {'node0':[LayoutBudget(350,240,80,size) for size in (30,28,26,24,22,20)]})
                self.assertEqual((payload,font),(again[0],again[1]))

    def test_later_block_cannot_invalidate_earlier_shared_font_cell(self):
        table=core.join_table([('source','\r\n')]*2)
        blocks=[self.block('A'),self.block('عَرَبِيّ','node1',1)]
        common={'node0':[LayoutBudget(500,200,30,30)],'node1':[LayoutBudget(500,200,80,30)]}
        _,_,plan=compile_carrier(table,core.sha(table),blocks,self.target,self.arabic,'ar',common)
        height=plan['finalLineCell']-0.1
        # The planner still fits one line; only the final shared-cell guard rejects.
        changed={**common,'node0':[LayoutBudget(500,height,30,30)]}
        with self.assertRaisesRegex(LayoutOverflow,'Final shared font metrics exceed consumer height: node0'):
            compile_carrier(table,core.sha(table),blocks,self.target,self.arabic,'ar',changed)

    def test_distinct_role_families_keep_identical_carrier_geometry(self):
        blocks = [self.block('مرحبا')]
        budgets = {'node0': [LayoutBudget(500, 200, 80, 36)]}
        results = [compile_blocks(blocks, self.target, self.arabic, 'ar', budgets,
                                  font_family=family)
                   for family in ['VN Full ar Body', 'VN Full ar Display']]
        names = [TTFont(BytesIO(r[2]))['name'].getDebugName(1) for r in results]
        self.assertEqual(names, ['VN Full ar Body', 'VN Full ar Display'])
        self.assertEqual(results[0][1], results[1][1])
        self.assertEqual(results[0][3], results[1][3])

    def test_mixed_native_sizes_share_pool_and_check_each_cell(self):
        blocks=[self.block('ABC','header'),self.block('ABC','choice',1)]
        sizes={'header':40,'choice':30}
        budgets={node:[LayoutBudget(500,200,80,size)] for node,size in sizes.items()}
        args=(blocks,self.target,self.donor('he'),'he',budgets)
        _,encoded,_,plan=compile_blocks(*args,native_sizes=sizes,
                                       line_limits=dict.fromkeys(sizes,1))
        self.assertEqual(encoded['header'],encoded['choice'])
        self.assertEqual(plan['clusterPool'],{'unique':3,'occurrences':6})
        # Same outlines rendered at 40 px need a taller native cell than at 30 px.
        height=plan['finalLineCell']*40/36-0.1
        changed={**budgets,'header':[LayoutBudget(500,height,30,40)]}
        with self.assertRaisesRegex(LayoutOverflow,'Final shared font metrics exceed consumer height: header'):
            compile_blocks(blocks,self.target,self.donor('he'),'he',changed,
                           native_sizes=sizes,line_limits=dict.fromkeys(sizes,1))

    def test_protected_blank_retains_native_slot_before_visible_text(self):
        table=core.join_table([('', '\r\n'),('source','\r\n')])
        block={'nodeId':'node0','indices':[0,1],'expectedSourceRows':['','source'],
               'records':[{'id':'blank','text':''},{'id':'visible','text':'תודה'}]}
        payload,_,plan=compile_carrier(table,core.sha(table),[block],self.target,self.donor('he'),'he',
                                      {'node0':[LayoutBudget(960,120,60,36)]})
        self.assertEqual(plan['remaps'][0]['compiledIndices'],[2,3])
        self.assertEqual(core.split_table(payload)[2],('', '\r\n'))
        self.assertTrue(core.split_table(payload)[3][0])
        self.assertEqual([r['logical'] for r in plan['remaps'][0]['lines']],['','תודה'])

    def test_unknown_markup_and_encoded_line_loss_rejected(self):
        table=core.join_table([('source','\r\n')]);block=self.block('<b>العربية</b>')
        with self.assertRaisesRegex(ValueError,'markup'):
            compile_carrier(table,core.sha(table),[block],self.target,self.arabic,'ar',{'node0':[LayoutBudget(500,200,80,30)]})
        block=self.block('ABC');block['lines']=[{'sourceId':'record0','logical':'ABC','startUtf16':0,'endUtf16':3}]
        append_display_rows(table,core.sha(table),[block],encoded_lines={'node0':['\ue100']},font_sha256='a'*64)
        with self.assertRaisesRegex(ValueError,'lost its display glyphs'):
            append_display_rows(table,core.sha(table),[block],encoded_lines={'node0':['']},font_sha256='a'*64)
        with self.assertRaisesRegex(ValueError,'only bound BMP PUA'):
            append_display_rows(table,core.sha(table),[block],encoded_lines={'node0':['\ue100\n']},font_sha256='a'*64)
