"""Startup re-arms recovery while in-session disable and offline validation remain effective."""
import queue
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from ui_game_watch import GameWatchUI
import validate_game_recovery as fixtures

class WatchStartupTests(unittest.TestCase):
    def app(self,config=None,live=True):
        app=SimpleNamespace(config=dict(config or {}),events=queue.Queue(),closing=False)
        GameWatchUI.init_game_watch(app,live=live)
        return app
    def test_saved_off_is_enabled_at_startup(self):
        app=self.app({'game_watch':False,'unrelated':'kept'})
        self.assertTrue(app.game_watch.enabled);self.assertIs(app.config['game_watch'],True)
        self.assertEqual(app.config['unrelated'],'kept')
    def test_new_and_saved_on_start_enabled(self):
        for config in ({},{'game_watch':True}):
            app=self.app(config);self.assertTrue(app.game_watch.enabled)
            self.assertIs(app.config['game_watch'],True)
    def test_session_disable_stays_off_until_new_start(self):
        app=self.app();app.watch_value=SimpleNamespace(get=lambda:False);app.save=Mock();app.log=Mock()
        GameWatchUI.toggle_game_watch(app)
        self.assertFalse(app.game_watch.enabled);self.assertFalse(app.config['game_watch'])
        GameWatchUI.poll_game_watch(app)
        self.assertFalse(app.game_watch.enabled);self.assertIsNone(app.watch_thread)
        restarted=self.app(app.config)
        self.assertTrue(restarted.game_watch.enabled)
        app.save.assert_called_once()
    def test_nonlive_validation_never_starts_device_thread(self):
        app=self.app({'game_watch':False},live=False)
        self.assertTrue(app.game_watch.enabled)
        GameWatchUI.poll_game_watch(app)
        self.assertIsNone(app.watch_thread)
    def test_startup_off_record_no_longer_prevents_idle_game_recovery(self):
        app=self.app({'game_watch':False});a,d,recovery,_=fixtures.GameRecoveryTests().setup_recovery()
        def prepare(job,control):
            a.stop=control;recovery.stop=control
            return recovery
        app.game_watch.scan([{'id':'a','enabled':True}],prepare)
        self.assertEqual(len(a.launches()),1)

if __name__=='__main__':unittest.main()
