"""Scoped edits to the exact dev112 decoded runtime. No historical owner mutation."""
import re
from pathlib import Path

B='Le/e/a/PlaybackTabReturn;'
CONTROLLER='e/e/a/VideoTabInlineController248'
BACKUP='e/e/a/SettingsBackup'
FRAGMENT='com/sauzask/nicoid/NicoidVideoFragment'
VERSION='e/e/a/PatchVersion237'
# These user-setting keys are backed by actual getInt/putInt or getBoolean/putBoolean
# consumers, not by the Preference widget class. Preserve admission (containsKey).
TYPED={
 'int': ('comment_fetch_limit','legacy_comment_limit','comment_duration_seconds','comment_font_weight','comment_opacity_percent','comment_rows','comment_shadow_dp','comment_shadow_tenths','comment_size_percent','continuous_play_mode','custom_background','gesture_sensitivity','local_watch_history_limit','mini_anchor_x_ppm','mini_anchor_y_ppm','mini_width_dp','multiple_video_tabs_height_dp','nicoid_app_tab_layout','nicoid_exit_mode','nicoid_glass_blur_strength','nicoid_live_app_bar_position','nicoid_nicorepo_tab_v1','nicolive_exit_mode','nicolive_start_tab','nicolive_tap_behavior','ranking_sort_span','ranking_sort_type','search_Type','shorts_display_order','tab_playback_default'),
 'boolean': ('comment_avoid_overlap','comment_bold','comment_font_enabled','comment_limit_extended','continuous_play','custom_palette_enabled','gesture_brightness','gesture_horizontal_reversal_enabled','gesture_horizontal_seek','gesture_swipe_background','gesture_swipe_popup','gesture_vertical_reversal_enabled','gesture_volume','list_gestures_display','list_gestures_enabled','material_you_mode','mini_remember_geometry','multiple_video_tabs','multiple_video_tabs_at_bottom','nicoid_ambient_full_spread','nicoid_audio_focus_enabled','nicoid_comment_auto_follow_v1','nicoid_comment_length_include_fixed','nicoid_comment_speed_sync','nicoid_fullscreen_link262','nicoid_fullscreen_resume262','nicoid_fullscreen_tap262','nicoid_glass_choice_dialogs','nicoid_glass_dialog_edge','nicoid_glass_fullscreen_controls','nicoid_glass_main_bars','nicoid_glass_normal_controls','nicoid_keep_audio_screen_off','nicoid_nicorepo_compact_v1','nicoid_restore_tab_scroll','nicoid_seek_timestamp','nicoid_single_tap_region_open_only','nicoid_tab_add_button','nicoid_tab_list_button','nicoid_video_tag_chips','nicolive_anonymous','nicolive_auto_catch_up','nicolive_float_refresh','nicolive_low_latency','nicolive_resume_chase','nicolive_start_time','player_controls_outside_video','player_isloop','player_no_wait','player_sleep_play','player_statusbar_hide','popup_double_tap_seek','popup_move_lock_1','save_playback_position','search_suggestions_enabled','seek_comment_density','show_nicolive_menu','show_shorts_menu','show_watch_progress','tab_swipe_animation','tab_switch_keep_playing','thumbnail_rounded_corners','video_info_follow_button','video_menu_visible_18169'),
 'set': ('nicoid_tab_bar_buttons','nicolive_ng_users','nicolive_ng_words','player_buttons_hidden_v1','player_popup_buttons_hidden_v1'),
}
def once(s,old,new):
    if s.count(old)!=1:raise ValueError('missing or ambiguous anchor '+old[:120])
    return s.replace(old,new,1)
def method(s,sig,edit):
    pat=re.compile(r'(?ms)^\.method [^\n]* '+re.escape(sig)+r'\n.*?^\.end method$')
    rows=list(pat.finditer(s))
    if len(rows)!=1:raise ValueError('method anchor '+sig)
    m=rows[0];return s[:m.start()]+edit(m.group())+s[m.end():]
def controller(s):
    # Only after explicitPlay248's existing ownership and pending-request gates.
    return method(s,'explicitPlay248(Ljava/lang/Object;)Z',lambda x:once(x,
        '    invoke-direct {v0, p0, v1}, Le/e/a/VideoTabInlineController248;->quietPlayer248(Ljava/lang/Object;Z)V',
        f'    iget-object v2, v0, Le/e/a/VideoTabInlineController248;->fragment:Ljava/lang/Object;\n\n    invoke-static {{v2}}, {B}->explicitOther(Ljava/lang/Object;)V\n\n    invoke-direct {{v0, p0, v1}}, Le/e/a/VideoTabInlineController248;->quietPlayer248(Ljava/lang/Object;Z)V'))
def fragment(s):
    # A quiet unrelated view must not clear the media receiver of the service.
    # All other fragment lifecycle operations retain their original behavior.
    return method(s,'a0()V',lambda x:once(x,
        '    const/4 v0, 0x0\n\n    sput-object v0, Lcom/sauzask/nicoid/NicoidMediaButtonReceiver;->b:Le/e/a/l3/e;',
        f'    invoke-static {{p0}}, {B}->protectsOther(Ljava/lang/Object;)Z\n\n    move-result v0\n\n    if-nez v0, :protected_receiver\n\n    const/4 v0, 0x0\n\n    sput-object v0, Lcom/sauzask/nicoid/NicoidMediaButtonReceiver;->b:Le/e/a/l3/e;\n\n    :protected_receiver'))
def settings(s):
    # Run after existing known() registrations and runtime discovery; fixed
    # consumer types take precedence even on a fresh receiver. No unknown key
    # becomes admitted by the backup file or by this table.
    def fix(x):
        body=['    sget-object v0, Le/e/a/SettingsBackup;->TYPES:Ljava/util/Map;']
        for t,keys in TYPED.items():
            body.append(f'    const-string v1, "{t}"')
            for i,k in enumerate(keys):
                label=f'fixed_{t}_{i}'
                body += [f'    const-string v2, "{k}"','    invoke-interface {v0, v2}, Ljava/util/Map;->containsKey(Ljava/lang/Object;)Z','    move-result v3',f'    if-eqz v3, :{label}','    invoke-interface {v0, v2, v1}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;',f'    :{label}']
        x=once(x,'    goto :goto_e6','    goto/16 :goto_e6')
        return once(x,'    if-nez p0, :cond_ed\n\n    return-void','    if-nez p0, :cond_ed\n\n'+'\n\n'.join(body)+'\n\n    return-void')
    return method(s,'known(Landroid/content/SharedPreferences;)V',fix)
