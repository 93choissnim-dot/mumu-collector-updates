"""Treasure event identities, zero/active separation and season migration."""
from pathlib import Path
import unittest
from unittest.mock import patch
import cv2
import numpy as np
from vision import Vision,Match
from collector import Halt,ScreenChanged
import validate_autumn as legacy

class TreasureVisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.v=Vision();cls.t=cls.v.autumn.treasure
    def frame(self,active=False,notice=None):
        names=legacy.PAGE+('autumn_active' if active else 'autumn_empty',)
        if not active:names+=('autumn_zero',)
        return legacy.event_frame(self.t,*names,notice=active if notice is None else notice)
    def test_menu_tab_searches_label_not_position(self):
        im=legacy.event_frame(self.t,*legacy.MENU)
        x,y,r,b=self.t.specs['autumn_tab']['box'];tile=im[y:b,x:r].copy();im[y:b,x:r]=110;im[y+100:b+100,x:r]=tile
        s=self.v.recognize(im);self.assertEqual(s.state,'event_menu')
        self.assertAlmostEqual(s.matches['autumn_tab'].center[1],(y+b)/2+100)
    def test_active_and_zero_at_multiple_resolutions(self):
        for active in (False,True):
            for width in (960,1280,1920):
                s=self.v.recognize(cv2.resize(self.frame(active),(width,width*9//16)))
                self.assertEqual(s.state,'autumn');self.assertIn('treasure_event_identity',s.matches)
                self.assertIn('autumn_active' if active else 'autumn_empty',s.matches)
                self.assertNotIn('autumn_empty' if active else 'autumn_active',s.matches)
    def test_original_native_active_glyph_remains_supported(self):
        im=self.frame(True);x,y,r,b=self.t.specs['autumn_active']['box']
        im[y:b,x:r]=self.t.original_active[0]
        self.assertIn('autumn_active',self.v.recognize(im).matches)
    def test_home_without_keyboard_hint_remains_supported(self):
        im=self.frame(True);x,y,r,b=self.t.specs['autumn_home']['box']
        im[y:b,x:r]=self.t.original_templates['autumn_home'][0]
        self.assertIn('autumn_active',self.v.recognize(im).matches)
        im=legacy.event_frame(self.t,*legacy.MENU);x,y,r,b=self.t.specs['event_home']['box']
        im[y:b,x:r]=self.t.original_templates['event_home'][0]
        self.assertIn('autumn_tab',self.v.recognize(im).matches)

    def test_missing_anchor_cannot_authorize_claim(self):
        for missing in legacy.PAGE:
            im=self.frame(True);x,y,r,b=self.t.specs[missing]['box'];im[y:b,x:r]=110
            self.assertNotIn('autumn_active',self.v.recognize(im).matches)
    def test_zero_or_missing_notice_blocks_active(self):
        for notice,zero in ((False,False),(True,True)):
            im=self.frame(True,notice)
            if zero:
                x,y,r,b=self.t.specs['autumn_zero']['box'];im[y:b,x:r]=self.t.templates['autumn_zero'][0]
            self.assertNotIn('autumn_active',self.v.recognize(im).matches)
    def test_empty_without_zero_is_not_completion(self):
        im=self.frame();x,y,r,b=self.t.specs['autumn_zero']['box'];im[y:b,x:r]=110
        self.assertNotIn('autumn_empty',self.v.recognize(im).matches)
    def test_dim_or_wrong_color_cannot_authorize_claim(self):
        self.assertNotIn('autumn_active',self.v.recognize((self.frame(True)*.45).astype(np.uint8)).matches)
        im=self.frame(True);x,y,r,b=self.t.specs['autumn_active']['box'];im[y:b,x:r]=np.clip(im[y:b,x:r].astype(float)+[40,-20,50],0,255)
        self.assertNotIn('autumn_active',self.v.recognize(im).matches)

class TreasureRouteTests(unittest.TestCase):
    def collector(self,**options):
        d,c=legacy.RouteTests().collector(**options);original=d.screen
        def screen():
            s=original()
            if s.state=='autumn':s.matches['treasure_event_identity']=Match('treasure_event_identity',1,0,(0,0))
            return s
        d.screen=screen
        return d,c
    def test_claim_once_never_enhances(self):
        d,c=self.collector(reward=True)
        self.assertEqual(c.cycle(['autumn'],True),{'autumn':'collected'})
        self.assertEqual(d.claims,1);self.assertEqual(d.state,'sleep')
        self.assertEqual(c.action_state.get('autumn')['event_identity'],'treasure_enhancement')
    def test_old_pending_is_archived_uncertain_not_confirmed_by_new_empty(self):
        d,c=self.collector(empty=True)
        with patch('action_state.VERSION','0.7.99'):c.action_state.reserve('autumn')
        old=c.action_state.pending('autumn')['id']
        self.assertEqual(c.cycle(['autumn']),{'autumn':'skipped'})
        e=c.action_state.get('autumn');self.assertEqual(e['last_input']['id'],old)
        self.assertFalse(e['input_resolution']['confirmed']);self.assertEqual(e['input_resolution']['source'],'event_changed')
        self.assertEqual(d.claims,0)
    def test_old_pending_does_not_block_current_claim(self):
        d,c=self.collector(reward=True)
        with patch('action_state.VERSION','0.7.99'):c.action_state.reserve('autumn')
        self.assertEqual(c.cycle(['autumn']),{'autumn':'collected'});self.assertEqual(d.claims,1)
        history=c.action_state.get('autumn')['input_history'];self.assertTrue(any(not e['resolution']['confirmed'] for e in history))
    def test_same_event_pending_is_not_retired_by_epoch(self):
        d,c=self.collector();c.action_state.update('autumn',event_identity='treasure_enhancement');c.action_state.reserve('autumn')
        request=c.action_state.pending('autumn');d.state='autumn'
        self.assertFalse(c.reconcile_treasure_event(d.screen()));self.assertEqual(c.action_state.pending('autumn'),request)
    def test_unknown_or_future_provenance_is_preserved(self):
        for version in ('invalid','0.7.100','99.0.0'):
            d,c=self.collector();c.action_state.update('autumn',pending={'claim':{'action':'claim','version':version}});before=c.action_state.get('autumn');d.state='autumn'
            with self.assertRaises(Halt):c.reconcile_treasure_event(d.screen())
            self.assertEqual(c.action_state.get('autumn'),before);self.assertFalse(d.actions)
    def test_old_event_cannot_confirm_treasure_pending(self):
        d,c=self.collector();c.action_state.update('autumn',event_identity='treasure_enhancement');c.action_state.reserve('autumn')
        before=c.action_state.get('autumn');old=legacy.Device(empty=True);old.state='autumn'
        with self.assertRaises(Halt):c.reconcile_treasure_event(old.screen())
        self.assertEqual(c.action_state.get('autumn'),before)

    def test_event_switch_before_dispatch_blocks_click(self):
        d,c=self.collector();d.state='autumn';old=c.screen()
        old_event=legacy.Device();old_event.state='autumn'
        d.screen=old_event.screen
        with self.assertRaises((Halt,ScreenChanged)):c.free_claim_tap(old,'autumn_active','autumn')
        self.assertEqual(d.claims,0);self.assertIsNone(c.action_state.pending('autumn'))
    def test_route_does_not_adopt_changed_event_on_retry(self):
        d,c=self.collector();original=c.tap;other=legacy.Device();other.state='autumn'
        def tap(screen,name=None,point=None,**kw):
            if name=='autumn_active':d.screen=other.screen
            return original(screen,name,point,**kw)
        c.tap=tap
        menu=c.ensure_menu()
        with self.assertRaises(Halt):c.collect_autumn(menu)
        self.assertEqual(d.claims,0);self.assertEqual(other.claims,0)
        self.assertIsNone(c.action_state.pending('autumn'))

    def test_new_event_stuck_claim_is_not_repeated(self):
        d,c=self.collector(stuck=True)
        self.assertEqual(c.cycle(['autumn']),{'autumn':'attempted'});self.assertEqual(d.claims,1)

if __name__=='__main__':unittest.main()
