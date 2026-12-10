from django.conf import settings
from django.contrib import admin
from django.urls import path

from accounts.views import view_login, view_logout, view_create_first_user, view_login_verify, \
    view_passkey_login_options, view_passkey_login
from audit_log.views import view_login_history, view_change_log, view_change_detail
from backup.views import view_backup_profile_list, view_manage_backup_profile, view_backup_list, view_backup_details, \
    view_debug_run_backups, view_compare_backups, view_backup_download, view_backup_delete, \
    view_backup_config_change
from backup_data.views import view_cron_generate_backup_schedule, view_cron_create_backup_tasks, \
    view_cron_perform_backup_tasks, view_cron_housekeeping
from dashboard.views import view_dashboard, view_status, view_about, backup_statistics_data, router_status_data, view_changes, \
    view_whats_new
from fleet_commander.views import view_command_list, view_command_details, view_manage_command, \
    view_manage_command_variant, view_manage_command_schedule, view_job_list, view_job_details, view_task_details, \
    view_cron_create_command_jobs, view_cron_perform_command_tasks, view_execute_command, view_run_command_multiple, view_execute_on_router, view_edit_system_variant, \
    view_abort_command_task, view_abort_command_job, view_schedule_defaults
from import_tool.views import view_import_tool_list, view_import_csv_file, view_import_details, run_import_task
from message_center.views import view_message_channel_list, view_manage_message_settings, view_manage_message_channel, \
    view_debug_test_messages, view_cron_concatenate_notifications, view_cron_send_messages, view_cron_daily_reports, \
    view_message_history
from monitoring.views import view_export_router_list, view_update_router_status, view_router_config_timestamp, \
    view_router_last_status_change
from router_manager.views import view_test_router_connection, view_create_instant_backup_multiple_routers, view_router_list, view_manage_router, \
    view_router_group_list, view_ssh_key_list, view_manage_router_group, view_manage_sshkey, view_router_details, \
    view_create_instant_backup_task, view_router_availability, view_cron_update_router_information, \
    view_manage_router_groups_multiple, view_edit_routers_multiple, view_update_routers_information_multiple, \
    view_enable_routers_multiple
from routerfleet_tools.views import view_cron_check_updates
from routerfleet_tools.tool_views import view_tools, view_backup_cleanup, view_backup_export
from routerfleet_tools.https_views import view_https
from console.views import view_console
from message_center.email_views import view_email_settings
from routerfleet_tools.system_views import view_system, view_notifications, view_notification_channel, view_display, view_updates, \
    view_device_information
from django.views.generic import RedirectView
from router_manager.device_type_views import view_device_types, view_device_type, view_device_type_new, view_device_type_try
from firmware import views as firmware_views
from user_manager.views import view_manage_user, view_user_list, view_user_settings, view_totp_setup, view_password_change, view_passkey_options, view_passkey_add, view_passkey_delete

from accounts import password_reset  # noqa: E402

import router_manager.views as router_views  # noqa: E402
import discovery.views as discovery_views  # noqa: E402
import routerfleet_tools.access_views as access_views  # noqa: E402
from dashboard import search as dashboard_search  # noqa: E402
urlpatterns = [
    path('debug/run_backups/', view_debug_run_backups, name='debug_run_backups'),
    path('debug/test_messages/', view_debug_test_messages, name='debug_test_messages'),
    path('', view_dashboard, name='dashboard'),
    path('status/', view_status, name='status'),
    path('about/', view_about, name='about'),
    path('tools/', view_tools, name='tools'),
    path('tools/backup_cleanup/', view_backup_cleanup, name='backup_cleanup'),
    path('tools/backup_export/', view_backup_export, name='backup_export'),
    path('system/https/', view_https, name='system_https'),
    path('system/https/access/', access_views.view_access, name='http_access'),
    path('router_status_data/', router_status_data, name='router_status_data'),
    path('backup_statistics_data/', backup_statistics_data, name='backup_statistics_data'),
    path('user/list/', view_user_list, name='user_list'),
    path('user/manage/', view_manage_user, name='manage_user'),
    path('user/settings/', view_user_settings, name='user_settings'),
    path('user/settings/totp/', view_totp_setup, name='totp_setup'),
    path('user/settings/password/', view_password_change, name='password_change'),
    path('user/settings/passkeys/options/', view_passkey_options, name='passkey_options'),
    path('user/settings/passkeys/add/', view_passkey_add, name='passkey_add'),
    path('user/settings/passkeys/delete/', view_passkey_delete, name='passkey_delete'),
    path('accounts/create_first_user/', view_create_first_user, name='create_first_user'),
    path('accounts/login/', view_login, name='login'),
    path('accounts/login/verify/', view_login_verify, name='login_verify'),
    path('accounts/password_reset/', password_reset.view_password_reset, name='password_reset'),
    path('accounts/password_reset/sent/', password_reset.view_password_reset_sent, name='password_reset_sent'),
    path('accounts/reset/<uidb64>/<token>/', password_reset.ResetConfirmView.as_view(), name='password_reset_confirm'),
    path('accounts/reset/done/', password_reset.view_password_reset_done, name='password_reset_done'),
    path('accounts/passkey/options/', view_passkey_login_options, name='passkey_login_options'),
    path('accounts/passkey/login/', view_passkey_login, name='passkey_login'),
    path('accounts/logout/', view_logout, name='logout'),
    path('router/list/', view_router_list, name='router_list'),
    path('router/manage/', view_manage_router, name='manage_router'),
    path('router/test_connection/', view_test_router_connection, name='test_router_connection'),
    path('router/console/', view_console, name='router_console'),
    path('system/', view_system, name='system'),
    path('system/notifications/', view_notifications, name='system_notifications'),
    path('system/display/', view_display, name='system_display'),
    path('system/device-information/', view_device_information, name='system_device_information'),
    path('system/updates/', view_updates, name='system_updates'),
    path('system/device-types/', view_device_types, name='device_types'),
    path('system/device-types/new/', view_device_type_new, name='device_type_new'),
    path('system/device-types/edit/', view_device_type, name='device_type_edit'),
    path('system/device-types/try/', view_device_type_try, name='device_type_try'),
    path('system/firmware/', firmware_views.view_repository, name='firmware'),
    path('system/firmware/upload/', firmware_views.view_upload, name='firmware_upload'),
    path('system/firmware/image/', firmware_views.view_image, name='firmware_image'),
    path('system/firmware/rollout/start/', firmware_views.view_start_rollout, name='firmware_rollout_start'),
    path('system/firmware/rollout/', firmware_views.view_rollout, name='firmware_rollout'),
    path('system/firmware/update/', firmware_views.view_update_devices, name='firmware_update_devices'),
    path('cron/firmware_rollouts/', firmware_views.view_cron_rollouts, name='cron_firmware_rollouts'),
    path('system/notifications/channel/', view_notification_channel, name='system_notification_channel'),
    path('system/notifications/email/', view_email_settings, name='email_settings'),
    # The pages notifications had before System Settings; bookmarks still arrive
    path('message_center/email/', RedirectView.as_view(url='/system/notifications/email/', permanent=True)),
    path('router/details/', view_router_details, name='router_details'),
    path('router/availability/', view_router_availability, name='router_availability'),
    path('router/inspect/', router_views.view_router_inspect, name='router_inspect'),
    path('changes/', view_changes, name='changes'),
    path('updates/', view_whats_new, name='whats_new'),
    path('search/', dashboard_search.view_search, name='search'),
    path('router/group_list/', view_router_group_list, name='router_group_list'),
    # SSH keys have a menu item of their own (0.42); the old addresses lead there
    path('ssh_keys/', view_ssh_key_list, name='ssh_keys_list'),
    path('ssh_keys/manage/', view_manage_sshkey, name='manage_sshkey'),
    path('ssh_keys/reveal/', router_views.view_reveal_sshkey, name='sshkey_reveal'),
    path('router/ssh_keys/', RedirectView.as_view(url='/ssh_keys/', permanent=True)),
    path('router/manage_sshkey/', RedirectView.as_view(url='/ssh_keys/manage/', permanent=True, query_string=True)),
    path('router/discovered/', discovery_views.view_discovered, name='discovered'),
    path('discovery/', discovery_views.view_discovery, name='discovery'),
    path('router/discovered/add/', discovery_views.view_add_discovered, name='discovered_add'),
    path('cron/discovery/', discovery_views.view_cron_discovery, name='cron_discovery'),
    path('router/manage_group/', view_manage_router_group, name='manage_router_group'),
    path('router/create_instant_backup/', view_create_instant_backup_task, name='create_instant_backup_task'),
    path('router/create_instant_backup/multiple/', view_create_instant_backup_multiple_routers, name='create_instant_backup_multiple'),
    path('router/manage_groups/multiple/', view_manage_router_groups_multiple, name='manage_router_groups_multiple'),
    path('router/edit/multiple/', view_edit_routers_multiple, name='edit_router_multiple'),
    path('router/enable/multiple/', view_enable_routers_multiple, name='enable_router_multiple'),
    path('router/update_information/multiple/', view_update_routers_information_multiple, name='update_routers_information_multiple'),
    path('router/import_tool/', view_import_tool_list, name='import_tool_list'),
    path('router/import_tool/csv/', view_import_csv_file, name='import_csv_file'),
    path('router/import_tool/details/', view_import_details, name='import_details'),
    path('router/import_tool/run_import_task/', run_import_task, name='run_import_task'),
    path('backup/profile_list/', view_backup_profile_list, name='backup_profile_list'),
    path('backup/manage_profile/', view_manage_backup_profile, name='manage_backup_profile'),
    path('backup/backup_list/', view_backup_list, name='backup_list'),
    path('backup/backup_details/', view_backup_details, name='backup_info'),
    path('backup/compare/', view_compare_backups, name='compare_backups'),
    path('backup/config_change/', view_backup_config_change, name='backup_config_change'),
    path('backup/download/', view_backup_download, name='download_backup'),
    path('backup/delete/', view_backup_delete, name='delete_backup'),
    path('monitoring/export_router_list/', view_export_router_list, name='export_router_list'),
    path('monitoring/update_router_status/', view_update_router_status, name='update_router_status'),
    path('monitoring/router_config_timestamp/', view_router_config_timestamp, name='router_config_timestamp'),
    path('monitoring/last_status_change/', view_router_last_status_change, name='last_status_change'),
    path('cron/generate_backup_schedule/', view_cron_generate_backup_schedule, name='generate_backup_schedule'),
    path('cron/create_backup_tasks/', view_cron_create_backup_tasks, name='create_backup_tasks'),
    path('cron/perform_backup_tasks/', view_cron_perform_backup_tasks, name='perform_backup_tasks'),
    path('cron/housekeeping/', view_cron_housekeeping, name='housekeeping'),
    path('cron/check_updates/', view_cron_check_updates, name='check_updates'),
    path('cron/update_router_information/', view_cron_update_router_information, name='update_router_information'),
    path('cron/concatenate_notifications/', view_cron_concatenate_notifications, name='concatenate_notifications'),
    path('cron/send_messages/', view_cron_send_messages, name='send_messages'),
    path('cron/daily_reports/', view_cron_daily_reports, name='daily_reports'),
    path('audit_log/login_history/', view_login_history, name='audit_log_login_history'),
    path('audit_log/change_log/', view_change_log, name='audit_log_change_log'),
    path('audit_log/change_detail/', view_change_detail, name='audit_log_change_detail'),
    path('message_center/channel_list/', view_message_channel_list, name='message_channel_list'),
    path('message_center/manage_settings/', view_manage_message_settings, name='manage_message_settings'),
    path('message_center/manage_channel/', view_manage_message_channel, name='manage_message_channel'),
    path('message_center/message_history/', view_message_history, name='message_history'),
    path('fleet_commander/', view_command_list, name='fleet_commander_command_list'),
    path('fleet_commander/command/details/', view_command_details, name='fleet_commander_command_details'),
    path('fleet_commander/command/execute/', view_execute_command, name='fleet_commander_execute_command'),
    path('fleet_commander/command/manage/', view_manage_command, name='fleet_commander_manage_command'),
    path('fleet_commander/variant/manage/', view_manage_command_variant, name='fleet_commander_manage_variant'),
    path('fleet_commander/schedule/manage/', view_manage_command_schedule, name='fleet_commander_manage_schedule'),
    path('fleet_commander/schedule/defaults/', view_schedule_defaults, name='schedule_defaults'),
    path('fleet_commander/job/list/', view_job_list, name='fleet_commander_job_list'),
    path('fleet_commander/job/details/', view_job_details, name='fleet_commander_job_details'),
    path('fleet_commander/task/details/', view_task_details, name='fleet_commander_task_details'),
    path('fleet_commander/task/abort/', view_abort_command_task, name='fleet_commander_abort_task'),
    path('fleet_commander/job/abort/', view_abort_command_job, name='fleet_commander_abort_job'),
    path('fleet_commander/command/execute_multiple/', view_run_command_multiple, name='fleet_commander_execute_multiple'),
    path('fleet_commander/router/execute/', view_execute_on_router, name='fleet_commander_execute_on_router'),
    path('fleet_commander/system/variant/', view_edit_system_variant, name='fleet_commander_system_variant'),
    path('cron/create_command_jobs/', view_cron_create_command_jobs, name='cron_create_command_jobs'),
    path('cron/perform_command_tasks/', view_cron_perform_command_tasks, name='cron_perform_command_tasks'),
]

# The Django admin: off in production (entrypoint.sh), on in development
if getattr(settings, 'DJANGO_ADMIN_ENABLED', True):
    urlpatterns.append(path('admin/', admin.site.urls))
