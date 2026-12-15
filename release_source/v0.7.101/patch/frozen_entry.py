"""Standalone EXE entry; Python and all dependencies are bundled."""
import ctypes
import json
import os
from pathlib import Path
import sys
import traceback


def health_check(output,full_ui=True):
    import faulthandler
    import customtkinter as ctk
    from app import App
    from vision import Vision
    from version import VERSION
    from windows_shortcuts import write_link,read_link
    from PIL import ImageGrab
    output=Path(output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    def checkpoint(stage):
        print('HEALTH_CHECK '+stage,flush=True)
        output.with_suffix('.progress.json').write_text(json.dumps({'stage':stage,'full_ui':full_ui,'version':VERSION}),encoding='utf-8')
    checkpoint('vision')
    vision = Vision()
    # Verify the new navigation module and modal assets in the packaged EXE.
    from start_navigation import prepare_start
    import numpy as np
    frame = np.full((540, 960, 3), 115, dtype=np.uint8)
    for name in ('exit_title', 'exit_cancel', 'exit_confirm'):
        x1, y1, x2, y2 = vision.specs[name]['box']
        frame[y1:y2, x1:x2] = vision.templates[name][0]
    modal = vision.recognize(frame)
    assert callable(prepare_start) and modal.state == 'exit_dialog'
    assert all(name in modal.matches for name in ('exit_title', 'exit_cancel', 'exit_confirm'))
    from daily_actions import SWEEP_DUNGEONS
    from daily_state import DAILY_TASKS
    assert SWEEP_DUNGEONS=={'equipment','summon'} and len(DAILY_TASKS)==5
    assert len(vision.daily.specs)>=100
    from daily_state import DAILY_STEPS
    from daily_execution import DailyExecution
    from execution_trace import ExecutionTrace
    from donation_evidence import changed_counter
    assert sum(map(len,DAILY_STEPS.values()))==22
    assert callable(DailyExecution.daily_run_step) and callable(changed_counter)
    assert ExecutionTrace().snapshot()['run_id']
    from validate_autumn import event_frame,PAGE
    autumn=vision.recognize(event_frame(vision.autumn,*PAGE,'autumn_empty','autumn_zero'))
    assert autumn.state=='autumn' and 'autumn_empty' in autumn.matches and 'autumn_active' not in autumn.matches
    from input_safety import verified_tap
    from action_state import ActionState,account_scope
    from validate_overlays import composite
    top=vision.recognize(composite(vision,'main_menu','main_character','main_pet','top_pass','top_event','top_worldboss'))
    assert all('top_'+k in top.matches for k in ('pass','event','worldboss'))
    guard=ActionState();guard.reserve('autumn');guard.reset('autumn')
    assert guard.pending('autumn') and callable(verified_tap) and account_scope('legacy','')=='legacy'
    # Release builds run every packaged regression before publication. Legacy
    # update helpers allow only 90s for extraction, startup and process exit.
    # Keep their startup probe to real assets/UI/tray/shortcut checks below.
    if full_ui:
        # Exercise the actual observation/cache boundaries in the frozen package.
        import unittest
        from health_progress import run_suite
        from validate_efficiency import ObservationTests,RecognitionCostTests,DiscoveryAndIdleTests
        suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(case)
            for case in (ObservationTests,RecognitionCostTests,DiscoveryAndIdleTests))
        result=run_suite(suite,output)
        assert result.wasSuccessful(),(result.errors,result.failures)
        from validate_update_network import NetworkTests
        from validate_world_boss import RouteTests
        from validate_daily_dialogs import DialogVisionTests,GuildCoinFlowTests
        from validate_daily_transitions import TransitionTests,NativeControlTests
        from validate_audit import FacilityRecoveryTests,SweepAndWorkshopTests,UpdateRecoveryTests
        from validate_navigation_recovery import ExitGeometryTests,NavigationChangeTests
        from validate_daily_execution import BoundaryTests,EvidenceTests,DailyExecutionTests
        from validate_pass_purchase import PurchaseTests
        from validate_guild_empty import GuildEmptyTests
        from validate_settings_lifecycle import SettingsLifecycleTests
        from validate_retry_resolution import RetryResolutionTests
        from validate_history_lifecycle import HistoryLifecycleTests
        from validate_reward_recovery import RewardRecoveryTests
        from validate_autumn_native import NativeAutumnTests
        from validate_navigation_native import NativeNavigationTests
        from validate_update_diagnostics import UpdateDiagnosticsTests
        from validate_pending_history import HistoryCountTests,PendingHistoryTests
        from validate_raid_retry import RaidRetryTests
        from validate_raid_native import NativeRaidTests
        from validate_pass_native import NativePassTests
        from validate_training_completion import TrainingTests
        from validate_sweep_transition import SweepTransitionTests
        from validate_compact_reliability import CompactReliabilityTests,ResumeTests,GuildSafetyTests,EmptyDashboardTests,ResumeInitializationTests,FinalReviewScopeTests,KeyProgressTests
        from validate_native_sweep_battle import NativeSweepBattleTests
        from validate_guild_resume import GuildResumeTests
        from validate_sweep_retry import SweepRetryTests
        from validate_session_workflow import SessionTests,DailySelectionTests,PresentationBoundaryTests,EmptyDailyRowsTests
        from validate_game_watch import WatchTests,PackageRecoveryTests,FooterStabilityTests,SharedWatchTests,ReliabilityWatchV093Tests,WatchFreshnessV093Tests
        from validate_startup_recovery import StartupRecoveryTests,InterruptedStartupTests
        from validate_v065_donation import GuildDonationTests
        from validate_v066_guild_loot import GuildLootRuleTests
        from validate_v064_completion import CompletionHandoffTests
        from validate_v063_recovery import NetworkDispatchTests,WatchStatusTests,EntryHandoffTests
        from validate_network_recovery import NetworkRecoveryTests,NetworkRecognitionTests
        from validate_game_recovery import GameRecoveryTests,RecoveryIntegrationTests,LateFocusRaceTests
        from validate_dungeon_resume import DungeonResumeTests
        from validate_training_retry import NativeTrainingRetryTests,ExplicitDungeonRetryTests
        from validate_diagnostic_recovery import DiagnosticRecognitionTests,DiagnosticFlowTests
        from validate_combat_start import CombatStartTests
        from validate_dungeon_native import NativeDungeonTests
        from validate_input_provenance import InputProvenanceTests
        from validate_input_evidence import InputEvidenceTests
        from validate_dungeon_confirmation import DungeonConfirmationTests
        from validate_completion_recheck import CompletionRecheckTests
        from validate_completion_review_ui import CompletionReviewUITests,CompletionReviewFleetTests
        suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(case)
            for case in (EntryHandoffTests,NetworkDispatchTests,WatchStatusTests,NetworkRecoveryTests,NetworkRecognitionTests,WatchTests,PackageRecoveryTests,FooterStabilityTests,SharedWatchTests,ReliabilityWatchV093Tests,WatchFreshnessV093Tests,StartupRecoveryTests,InterruptedStartupTests,EmptyDailyRowsTests,PresentationBoundaryTests,LateFocusRaceTests,SessionTests,DailySelectionTests,GameRecoveryTests,RecoveryIntegrationTests,CompactReliabilityTests,ResumeTests,GuildSafetyTests,EmptyDashboardTests,ResumeInitializationTests,FinalReviewScopeTests,KeyProgressTests,NativeSweepBattleTests,GuildResumeTests,SweepRetryTests))
        suite.addTests(unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(case)
            for case in (GuildLootRuleTests,GuildDonationTests,CompletionHandoffTests,SweepTransitionTests,DungeonResumeTests,NativeTrainingRetryTests,ExplicitDungeonRetryTests,DiagnosticRecognitionTests,DiagnosticFlowTests,NativePassTests,TrainingTests,CombatStartTests,NativeDungeonTests,NativeRaidTests,DungeonConfirmationTests,CompletionRecheckTests,CompletionReviewUITests,CompletionReviewFleetTests,HistoryCountTests,PendingHistoryTests,RaidRetryTests,InputProvenanceTests,InputEvidenceTests,NativeAutumnTests,NativeNavigationTests,RetryResolutionTests,HistoryLifecycleTests,RewardRecoveryTests,UpdateDiagnosticsTests,
                         SettingsLifecycleTests,GuildEmptyTests,PurchaseTests,NetworkTests,RouteTests,DialogVisionTests,GuildCoinFlowTests,
                         BoundaryTests,EvidenceTests,DailyExecutionTests,TransitionTests,NativeControlTests,
                         FacilityRecoveryTests,SweepAndWorkshopTests,UpdateRecoveryTests,ExitGeometryTests,NavigationChangeTests)))
        import validate_v090_profiles,validate_v090_stop,validate_v090_spending,validate_v090_connection,validate_v090_updates
        import validate_v101_watch_startup
        import validate_v100_treasure
        import validate_v099_boss_storage
        import validate_v094_prevention,validate_v095_donation,validate_v096_recovery,validate_v097_guild_shop,validate_v098_guild_lifecycle
        import validate_v089_recovery
        import validate_v088_speed
        import validate_v087_farm
        import validate_v086_recognition
        import validate_v085_offer
        import validate_v084_summon_layout
        import validate_v083_audit
        import validate_v082_transitions
        import validate_v081_duplicate
        import validate_v080_lifecycle
        import validate_v079_rewards
        import validate_v078_routes
        import validate_v077_routes
        import validate_v076_safety
        import validate_v075_recovery,validate_v075_store,validate_v075_performance
        import validate_v074_network_single
        import validate_v073_summon_reveal
        import validate_v072_free_daily
        import validate_v071_reliability
        import validate_v070_input,validate_v070_state,validate_v070_storage,validate_v070_diagnostics,validate_v070_recovery
        import validate_v069_diagnostics,validate_v069_outcomes
        import validate_v068_boss_glyph,validate_v068_action_storage
        import validate_v067_raid_navigation,validate_today_overview,validate_today_overview_ui,validate_run_archive
        for module in (validate_v101_watch_startup,validate_v100_treasure,validate_v099_boss_storage,validate_v098_guild_lifecycle,validate_v097_guild_shop,validate_v096_recovery,validate_v095_donation,validate_v094_prevention,validate_v090_profiles,validate_v090_stop,validate_v090_spending,validate_v090_connection,validate_v090_updates,validate_v089_recovery,validate_v088_speed,validate_v087_farm,validate_v086_recognition,validate_v085_offer,validate_v084_summon_layout,validate_v083_audit,validate_v082_transitions,validate_v081_duplicate,validate_v080_lifecycle,validate_v079_rewards,validate_v078_routes,validate_v077_routes,validate_v076_safety,validate_v075_recovery,validate_v075_store,validate_v075_performance,validate_v074_network_single,validate_v073_summon_reveal,validate_v072_free_daily,validate_v071_reliability,validate_v070_input,validate_v070_state,validate_v070_storage,validate_v070_diagnostics,validate_v070_recovery,validate_v069_diagnostics,validate_v069_outcomes,validate_v068_boss_glyph,validate_v068_action_storage,validate_v067_raid_navigation,validate_today_overview,validate_today_overview_ui,validate_run_archive):
            suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
        result=run_suite(suite,output)
        assert result.wasSuccessful(),(result.errors,result.failures)
    native=np.full((540,960,3),110,np.uint8)
    for name in ('guild_title','guild_tabs','guild_menu','guild_donate_open'):
        x,y,r,b=vision.daily.specs[name]['box'];native[y:b,x:r]=vision.daily.templates[name][0]
    native=np.clip(native.astype(float)*[1.22065,1.17493,1.12426]+[22.12782,2.31765,-4.33370],0,255).astype(np.uint8)
    native_screen=vision.recognize(native)
    assert native_screen.state=='daily_guild_menu'
    assert 'daily_guild_donate_open' in native_screen.matches
    assert 'daily_guild_attended' not in native_screen.matches
    # Package-level regression: tactics is not needed to open boss ranking.
    boss_frame=np.full((540,960,3),110,np.uint8)
    for name in ('x_boss_mission','x_boss_rank_open','x_boss_supply'):
        x,y,r,b=vision.specs[name]['box'];boss_frame[y:b,x:r]=vision.templates[name][0]
    assert vision.recognize(boss_frame).state=='boss'
    from world_boss import WorldBossActions
    assert callable(WorldBossActions.open_boss_selection)
    root=ctk.CTk()
    if not full_ui:root.withdraw()
    trace=output.with_suffix('.threads.log').open('w',encoding='utf-8')
    faulthandler.enable(file=trace,all_threads=True)
    # CPython's native watchdog walks live frames without the GIL (gh-116008,
    # gh-140815). On 3.12 it can itself crash halfway through a timed dump.
    # Keep fatal-signal diagnostics, but sample progress with owned Python
    # frame references under the GIL. All UI assertions still run unchanged.
    import threading
    trace_stop=threading.Event()
    def sample_threads():
        while not trace_stop.wait(25):
            print('Health check thread snapshot',file=trace)
            for ident,stack in sys._current_frames().items():
                print('Thread '+str(ident),file=trace)
                traceback.print_stack(stack,file=trace)
            trace.flush()
    trace_worker=threading.Thread(target=sample_threads,name='health-trace',daemon=True)
    trace_worker.start()
    app=None
    try:
        checkpoint('startup_ui')
        app=App(root,autoconnect=False,tray=False);app.config['update_check']=False
        root.update()
        assert app.start_button.winfo_exists() and app.pause_button.winfo_exists()
        assert app.stop_button.cget('state')=='disabled'
        assert app.fleet_button.cget('command') is not None
        if full_ui:
            checkpoint('fleet_ui')
            from validate_fleet_ui import check
            check(app)
            checkpoint('run_controls_ui')
            from validate_run_controls_ui import check as check_run_controls
            check_run_controls(app,output)
            checkpoint('workspace_ui')
            from validate_workspace_ui import check as check_workspace
            check_workspace(app,output)
            checkpoint('improvements_ui')
            from validate_improvements_ui import check as check_improvements
            check_improvements(app,output)
            checkpoint('compact_ui')
            from validate_compact_ui import check as check_compact
            check_compact(app,output)
            checkpoint('workflow_ui')
            from validate_workflow_ui import check as check_workflow
            check_workflow(app,output)
            from validate_today_overview_ui import check as check_today_overview
            check_today_overview(app,output)
            checkpoint('distribution_safety_ui')
            from validate_v090_ui import check as check_distribution_safety
            check_distribution_safety(app,output)
            checkpoint('rendering_ui')
            from validate_rendering_ui import check as check_rendering
            check_rendering(app)
        checkpoint('tray')
        app.setup_tray()
        import time
        deadline=time.monotonic()+5
        # Tray image encoding can trigger cyclic GC of discarded Tk fonts.
        # Tk only services those cross-thread destructors inside mainloop();
        # repeated update() calls leave them waiting and falsely fail startup.
        def await_tray():
            if app.tray_ready or time.monotonic()>=deadline:root.quit()
            else:root.after(25,await_tray)
        root.after(0,await_tray)
        root.mainloop()
        if not app.tray_ready:faulthandler.dump_traceback(file=trace,all_threads=True)
        assert app.tray is not None and app.tray_ready,'Tray initialization failed'
        if full_ui:
            checkpoint('taskbar_ui')
            from validate_taskbar_ui import check as check_taskbar
            check_taskbar(app)
        app.tray.close();app.tray=None
        if full_ui:
            app.updates_dialog();root.update()
            ImageGrab.grab().save(output.with_suffix('.png'))
        checkpoint('shortcut')
        test_link=output.with_suffix('.lnk');exe=Path(sys.executable).resolve()
        write_link(test_link,exe,'',exe.parent,exe)
        target,args=read_link(test_link)
        assert Path(target).resolve()==exe and args==''
    finally:
        if app is not None:
            app.closing=True;app.update_stop.set();app.stop.set()
            if getattr(app,'tray',None) is not None:app.tray.close()
            if getattr(app,'hotkey_listener',None) is not None:app.hotkey_listener.close()
        root.destroy()
        trace_stop.set();trace_worker.join()
        faulthandler.disable();trace.close()
    checkpoint('complete')
    output.write_text(json.dumps({'ok':True,'version':VERSION,'frozen':bool(getattr(sys,'frozen',False)),
        'ui':True,'startup_ui':True,'packaged_regression_checks':full_ui,'full_ui_checks':full_ui,'fleet_ui':full_ui,'run_controls_ui':full_ui,
        'workspace_ui':full_ui,'vector_rendering_ui':full_ui,'game_theme_ui':full_ui,'improvements_ui':full_ui,'taskbar_ui':full_ui,'start_navigation':True,'daily_tasks':True,'pass_purchase':True,'guild_empty':True,'facility_manual_retry':True,'retry_resolution':True,'history_lifecycle':True,'reward_recovery':True,'update_diagnostics':True,'tray':True,'shortcut':True,
        'daily_native_color':True,'worldboss_recovery':True,'daily_step_recovery':True,'diagnostic_trace':True,'autumn_rewards':True,'native_sweep_battle':True,'guild_pending_resume':True,'sweep_transition_recovery':True,'dungeon_pending_resume':True,'training_native_retry':True,'diagnostic_recovery':True,'training_repeatable_donation':True,'native_paid_pass':True,'training_input_evidence':True,'dungeon_native_entry':True,'combat_start_confirmation':True,'raid_native_entry':True,'dungeon_confirmation':True,'dungeon_completion_review':True,'raid_repeat_recovery':True,'pending_history_counts':True,'input_provenance':True,'input_evidence':True,'autumn_native_zero':True,'native_navigation':True,'input_safety':True,'pass_icon_identity':True,'efficiency_safety':True,
        'distribution_safety_v090':full_ui,'fresh_run_recovery_v089':full_ui,'free_claim_speed_v088':full_ui,'farm_storage_v087':full_ui,'excavation_store_v086':full_ui,'offer_navigation_v085':full_ui,'summon_layout_v084':full_ui,'final_route_audit_v083':full_ui,'transition_recovery_v082':full_ui,'duplicate_session_v081':full_ui,'claim_lifecycle_v080':full_ui,'reward_confirmation_v079':full_ui,'normal_boss_v078':full_ui,'native_free_routes_v077':full_ui,'audit_safety_v076':full_ui,'cooperative_recovery_v075':full_ui,'store_proof_v075':full_ui,'reference_reuse_v075':full_ui,'network_single_v074':full_ui,'summon_reveal_v073':full_ui,'free_daily_v072':full_ui,'storage_halt_v071':full_ui,'durable_records_v071':full_ui,'settlement_status_v071':full_ui,'safe_recovery_v070':full_ui,'settlement_wait_v070':full_ui,'diagnostic_retention_v069':full_ui,'outcome_guidance_v069':full_ui,'boss_glyph_v068':full_ui,'action_storage_v068':full_ui,'today_overview_v067':full_ui,'dated_run_archive_v067':full_ui,'navigation_recheck_v067':full_ui,'guild_loot_after_entries_v066':True,'completion_handoff_v064':True,'recovery_handoff_v063':True,'network_dialog_recovery':True,'independent_game_watch':True,'startup_confirmation':True,'session_workflow':True,'game_exit_recovery':True,'workflow_ui':full_ui,'compact_reliability':True,'compact_ui':full_ui,'guild_donation_all_v065':True,'worldboss_plan':True,'update_retry':True,
        'native_exit_recovery':True,'rotating_workshop':True,'cross_feature_audit':True,'daily_animation_recovery':True,'guild_native_controls':True,'daily_dialogs':True,'combat_transitions':True,'first_failure_evidence':True,
        'bits':ctypes.sizeof(ctypes.c_void_p)*8},ensure_ascii=False),encoding='utf-8')


def main():
    data=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MumuCollector';data.mkdir(parents=True,exist_ok=True)
    if len(sys.argv)>=3 and sys.argv[1]=='--health-check':
        health_check(sys.argv[2],full_ui='--full-ui-checks' in sys.argv);return
    if len(sys.argv)>=3 and sys.argv[1]=='--update-worker':
        from exe_updater import worker
        worker(sys.argv[2],recover='--recover' in sys.argv);return
    from instance_lock import InstanceLock
    lock=InstanceLock(data/'collector.lock')
    if not lock.acquire():
        ctypes.windll.user32.MessageBoxW(None,'이미 실행 중인 창키 도우미를 사용해 주세요.','창키 도우미',0x40);return
    try:
        from exe_updater import recover_pending,cleanup_updates
        if recover_pending(data):return
        cleanup_updates(data)
        from app import main as app_main
        app_main(lock)
    finally:lock.release()


if __name__=='__main__':
    try:main()
    except Exception:
        data=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MumuCollector';data.mkdir(parents=True,exist_ok=True)
        log=data/'exe_error.log';log.write_text(traceback.format_exc(),encoding='utf-8')
        if len(sys.argv)==1:ctypes.windll.user32.MessageBoxW(None,'실행 오류가 발생했습니다.\n기록: '+str(log),'창키 도우미',0x10)
        sys.exit(1)

