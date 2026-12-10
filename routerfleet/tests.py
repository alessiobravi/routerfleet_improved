"""Who may reach what.

Every page is tested from three sides: an anonymous visitor, a user one level
below the page's gate, and a user exactly at it. The table below is the
permission model of the application; docs/users.md describes the same table.
"""
from unittest import mock

from pathlib import Path

from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import get_resolver

from audit_log.models import ChangeRecord
from backup_data.models import RouterBackup
from fleet_commander.models import Command, CommandJob, CommandSchedule, CommandTask, CommandVariant
from import_tool.models import CsvData, ImportTask
from message_center.models import MessageChannel
from routerfleet.testing import make_group, make_profile, make_router, make_sshkey, make_user
from user_manager.models import UserAcl

DENIED_TEMPLATE = 'access_denied.html'


class Fixture(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profile = make_profile(name='default')
        cls.router = make_router(backup_profile=cls.profile)
        cls.group = make_group(routers=[cls.router])
        cls.sshkey = make_sshkey()
        cls.backup = RouterBackup.objects.create(router=cls.router, schedule_type='daily', success=True,
                                                 backup_text='/ip address\n')
        cls.backup2 = RouterBackup.objects.create(router=cls.router, schedule_type='daily', success=True,
                                                  backup_text='/ip address\n/ip route\n')
        cls.command = Command.objects.create(name='Show')
        cls.variant = CommandVariant.objects.create(command=cls.command, router_type='routeros', payload='/x')
        cls.schedule = CommandSchedule.objects.create(command=cls.command)
        cls.job = CommandJob.objects.create(command=cls.command)
        cls.task = CommandTask.objects.create(job=cls.job, router=cls.router, command_variant=cls.variant)
        cls.channel = MessageChannel.objects.create(name='ops', channel_type='ntfy', destination='t')
        cls.csv = CsvData.objects.create(raw_csv_data='x', import_data=[])
        cls.import_task = ImportTask.objects.create(csv_data=cls.csv, name='n', username='u', address='a',
                                                    router_type='routeros', import_id=1)
        cls.change = ChangeRecord.objects.create(action='changed', model_label='router_manager.Router')
        cls.admin_acl = UserAcl.objects.get(user=make_user(50))

    def gated(self):
        """(path, minimum level, how a refusal looks: 'page' or 'json')."""
        r, b, c = self.router.uuid, self.backup.uuid, self.command.uuid
        return [
            (f'/backup/backup_details/?uuid={b}', 20, 'page'),
            (f'/backup/compare/?uuid={b}&compare_uuid={self.backup2.uuid}', 20, 'page'),
            (f'/backup/config_change/?uuid={self.backup2.uuid}', 20, 'json'),
            (f'/backup/download/?uuid={b}&type=text', 20, 'page'),
            (f'/router/create_instant_backup/?uuid={r}', 20, 'page'),
            ('/router/manage_groups/multiple/', 20, 'page'),
            ('/fleet_commander/', 20, 'page'),
            (f'/fleet_commander/command/details/?uuid={c}', 20, 'page'),
            ('/fleet_commander/job/list/', 20, 'page'),
            (f'/fleet_commander/job/details/?uuid={self.job.uuid}', 20, 'page'),
            (f'/fleet_commander/task/details/?uuid={self.task.uuid}', 20, 'page'),
            (f'/fleet_commander/task/abort/?uuid={self.task.uuid}', 20, 'page'),
            (f'/fleet_commander/job/abort/?uuid={self.job.uuid}', 20, 'page'),
            ('/message_center/message_history/', 20, 'page'),

            (f'/router/manage/?uuid={r}', 30, 'page'),
            (f'/backup/delete/?uuid={b}', 30, 'page'),
            ('/router/edit/multiple/', 30, 'page'),

            (f'/backup/manage_profile/?uuid={self.profile.uuid}', 40, 'page'),
            (f'/router/manage_group/?uuid={self.group.uuid}', 40, 'page'),
            (f'/ssh_keys/manage/?uuid={self.sshkey.uuid}', 40, 'page'),
            (f'/fleet_commander/command/manage/?uuid={c}', 40, 'page'),
            (f'/fleet_commander/command/execute/?command_uuid={c}', 40, 'page'),
            ('/fleet_commander/command/execute_multiple/', 40, 'page'),
            ('/fleet_commander/router/execute/?uuid=00000000-0000-0000-0000-000000000000', 40, 'page'),
            (f'/fleet_commander/variant/manage/?uuid={self.variant.uuid}', 40, 'page'),
            (f'/fleet_commander/schedule/manage/?uuid={self.schedule.uuid}', 40, 'page'),
            ('/fleet_commander/schedule/defaults/', 40, 'page'),
            ('/message_center/manage_settings/', 50, 'page'),
            (f'/system/notifications/channel/?uuid={self.channel.uuid}', 50, 'page'),

            ('/user/list/', 50, 'page'),
            (f'/user/manage/?uuid={self.admin_acl.uuid}', 50, 'page'),
            ('/audit_log/login_history/', 50, 'page'),
            ('/router/console/?uuid=00000000-0000-0000-0000-000000000000', 30, 'page'),
            ('/system/notifications/email/', 50, 'page'),
            ('/system/', 50, 'page'),
            ('/system/notifications/', 50, 'page'),
            ('/system/display/', 50, 'page'),
            ('/system/updates/', 50, 'page'),
            ('/system/device-types/', 50, 'page'),
            ('/system/device-types/new/', 50, 'page'),
            ('/system/firmware/', 50, 'page'),
            ('/system/firmware/upload/', 50, 'page'),
            ('/system/notifications/channel/', 50, 'page'),
            ('/tools/', 50, 'page'),
            ('/system/https/', 50, 'page'),
            ('/fleet_commander/system/variant/?uuid=00000000-0000-0000-0000-000000000000', 50, 'page'),
            ('/tools/backup_cleanup/', 50, 'page'),
            ('/tools/backup_export/', 50, 'page'),
            ('/audit_log/change_log/', 50, 'page'),
            (f'/audit_log/change_detail/?uuid={self.change.uuid}', 50, 'json'),
            ('/router/import_tool/', 50, 'page'),
            ('/router/import_tool/csv/', 50, 'page'),
            (f'/router/import_tool/details/?uuid={self.csv.uuid}', 50, 'page'),
            (f'/router/import_tool/run_import_task/?uuid={self.import_task.uuid}', 50, 'page'),
        ]

    def gated_posts(self):
        """JSON endpoints that only answer POST."""
        return [
            ('/router/create_instant_backup/multiple/', 20),
            ('/router/update_information/multiple/', 30),
        ]

    # Pages behind a sign-in and nothing else
    login_only = [
        '/status/', '/about/', '/router_status_data/', '/backup_statistics_data/',
        '/router/list/', '/router/group_list/', '/ssh_keys/',
        '/backup/profile_list/', '/backup/backup_list/', '/backup/backup_list/?type=queue',
        '/backup/backup_list/?type=errors', '/user/settings/',
    ]

    def login_only_with_objects(self):
        return [f'/router/details/?uuid={self.router.uuid}',
                f'/router/availability/?uuid={self.router.uuid}']


class AnonymousTests(Fixture):
    def test_every_page_sends_an_anonymous_visitor_to_sign_in(self):
        paths = ([p for p, _, _ in self.gated()] + self.login_only + self.login_only_with_objects()
                 + [p for p, _ in self.gated_posts()])
        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response['Location'].startswith('/accounts/login/'), response['Location'])


class LevelGateTests(Fixture):
    def assert_refused(self, response, kind, path):
        if kind == 'json':
            self.assertEqual(response.status_code, 403, path)
        else:
            self.assertTemplateUsed(response, DENIED_TEMPLATE, msg_prefix=path)

    def assert_allowed(self, response, path):
        self.assertNotEqual(response.status_code, 403, path)
        self.assertNotIn(DENIED_TEMPLATE, [t.name for t in response.templates], path)

    def test_one_level_below_is_refused(self):
        for path, level, kind in self.gated():
            with self.subTest(path=path):
                self.client.force_login(make_user(level - 10))
                self.assert_refused(self.client.get(path), kind, path)

    def test_a_user_without_any_level_is_refused(self):
        self.client.force_login(make_user(None))
        for path, _, kind in self.gated():
            with self.subTest(path=path):
                self.assert_refused(self.client.get(path), kind, path)

    @mock.patch('routerlib.functions.test_authentication', return_value=(False, 'mocked'))
    def test_exactly_at_the_level_is_allowed(self, *_):
        for path, level, _ in self.gated():
            with self.subTest(path=path):
                self.client.force_login(make_user(level))
                self.assert_allowed(self.client.get(path), path)

    def test_json_posts(self):
        for path, level in self.gated_posts():
            with self.subTest(path=path):
                self.client.force_login(make_user(level - 10))
                self.assertEqual(self.client.post(path, {'routers[]': [str(self.router.uuid)]}).status_code, 403)
                self.client.force_login(make_user(level))
                self.assertEqual(self.client.post(path, {'routers[]': [str(self.router.uuid)]}).status_code, 200)
                self.assertEqual(self.client.get(path).status_code, 405)

    def test_login_only_pages_need_a_level_from_viewer_up(self):
        # Since 0.38: an account without an access level (made outside the User
        # Manager) sees none of them; a Viewer sees them all; a superuser too
        from django.contrib.auth.models import User
        for user, allowed in ((make_user(None), False), (make_user(10), True),
                              (User.objects.create_superuser('root-cli', password='x'), True)):
            self.client.force_login(user)
            for path in self.login_only + self.login_only_with_objects():
                with self.subTest(path=path, user=user.username):
                    response = self.client.get(path)
                    if allowed or path.startswith('/user/settings/'):   # own settings: always
                        self.assertEqual(response.status_code, 200, path)
                        self.assertNotIn(DENIED_TEMPLATE, [t.name for t in response.templates])
                    else:
                        self.assertIn(DENIED_TEMPLATE, [t.name for t in response.templates])

    def test_without_a_level_my_settings_still_open(self):
        self.client.force_login(make_user(None))
        self.assertEqual(self.client.get('/user/settings/').status_code, 200)


# The update check is off here: these tests are about who may call the
# scheduler's routes, and must not reach the network
@override_settings(UPDATE_CHECK=False)
class CronEndpointTests(TestCase):
    """The scheduler's endpoints: no authentication, but never through a proxy."""

    def cron_paths(self):
        return [pattern.pattern._route for pattern in get_resolver().url_patterns
                if str(pattern.pattern).startswith('cron/')]

    def test_all_cron_routes_are_covered(self):
        self.assertEqual(len(self.cron_paths()), 13)   # discovery listener import included

    @mock.patch('routerlib.device_session.connect_to_ssh', side_effect=OSError('no network in tests'))
    def test_direct_call_runs(self, _):
        for route in self.cron_paths():
            with self.subTest(route=route):
                response = self.client.get('/' + route)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response['Content-Type'], 'application/json')

    def test_proxied_call_is_refused(self):
        for route in self.cron_paths():
            with self.subTest(route=route):
                response = self.client.get('/' + route, HTTP_X_REAL_IP='198.51.100.4')
                self.assertEqual(response.status_code, 404)


class DebugEndpointTests(TestCase):
    def test_run_backups_does_nothing_outside_debug(self):
        RouterBackup.objects.create(router=make_router(), schedule_type='instant')
        self.client.force_login(make_user(50))
        with mock.patch('backup.views.perform_backup') as perform:
            response = self.client.get('/debug/run_backups/')
        perform.assert_not_called()
        self.assertEqual(response.status_code, 404)

    @override_settings(DEBUG=True)
    def test_run_backups_in_debug_needs_an_administrator(self):
        RouterBackup.objects.create(router=make_router(), schedule_type='instant')
        with mock.patch('backup.views.perform_backup') as perform:
            # Nobody signed in: this used to run every pending backup
            self.assertEqual(self.client.get('/debug/run_backups/').status_code, 302)
            self.client.force_login(make_user(40))
            self.assertContains(self.client.get('/debug/run_backups/'), 'Access Denied')
            perform.assert_not_called()
            self.client.force_login(make_user(50, username='admin2'))
            self.assertEqual(self.client.get('/debug/run_backups/').json()['backup_count'], 1)
        perform.assert_called_once()

    @override_settings(DEBUG=True)
    def test_test_messages_in_debug_needs_an_administrator(self):
        self.client.force_login(make_user(40))
        self.assertContains(self.client.get('/debug/test_messages/'), 'Access Denied')

    def test_test_messages_is_not_found_outside_debug(self):
        self.client.force_login(make_user(50))
        self.assertEqual(self.client.get('/debug/test_messages/').status_code, 404)

    @override_settings(DEBUG=True)
    def test_test_messages_in_debug(self):
        self.client.force_login(make_user(50))
        response = self.client.get('/debug/test_messages/')
        self.assertEqual(response.json()['message'], 'No router_uuid or backup_id provided.')


class AdminTests(TestCase):
    def test_admin_url_is_present_until_the_container_comments_it_out(self):
        # entrypoint.sh comments the admin route out of urls.py at every start;
        # in a checkout it is still there, which is what this documents
        routes = [str(p.pattern) for p in get_resolver().url_patterns]
        self.assertIn('admin/', routes)


class MalformedIdentifierTests(Fixture):
    def test_every_page_answers_404_for_a_malformed_id(self):
        import re
        self.client.force_login(make_user(50))
        paths = [p for p, _, _ in self.gated()] + self.login_only_with_objects()
        checked = 0
        for path in paths:
            if 'uuid=' not in path:
                continue
            bad = re.sub(r'((?:^|[?&])(?:uuid|compare_uuid|command_uuid)=)[^&]+', r'\1not-a-uuid', path, count=1)
            with self.subTest(path=bad):
                # An endpoint that only answers POST refuses the GET before it
                # looks at the id at all - 405, which is just as safe
                expected = (404, 405) if '/run_import_task/' in bad else (404,)
                self.assertIn(self.client.get(bad).status_code, expected)
                checked += 1
        self.assertGreater(checked, 25)

    def test_other_validation_errors_are_not_hidden(self):
        from django.core.exceptions import ValidationError
        from routerfleet.middleware import is_malformed_uuid
        self.assertFalse(is_malformed_uuid(ValidationError('Enter a valid value.', code='invalid')))
        self.assertFalse(is_malformed_uuid(ValidationError({'name': ['This field is required.']})))
        self.assertTrue(is_malformed_uuid(ValidationError('“x” is not a valid UUID.', code='invalid')))


class NoThirdPartyAssetsTests(TestCase):
    """Pages load nothing from another host: fonts, scripts and styles are
    served by the installation itself."""

    def template_files(self):
        import pathlib
        return sorted(pathlib.Path(__file__).resolve().parent.parent.joinpath('templates').rglob('*.html'))

    def test_templates_reference_no_external_host(self):
        import re
        for path in self.template_files():
            with self.subTest(template=path.name):
                text = path.read_text(encoding='utf-8')
                self.assertEqual(re.findall(r'''(?:src|href)=["']https?://[^"']+''', text), [])
                self.assertNotIn('fonts.googleapis', text)

    def test_every_static_file_a_template_loads_exists(self):
        import pathlib
        import re
        root = pathlib.Path(__file__).resolve().parent.parent / 'static_files'
        for path in self.template_files():
            for ref in re.findall(r'''(?:src|href)=["']/static/([^"'?#]+)''', path.read_text(encoding='utf-8')):
                with self.subTest(template=path.name, ref=ref):
                    self.assertTrue((root / ref).is_file(), ref)

    def test_bundled_font_and_chart_library_carry_their_licenses(self):
        import pathlib
        root = pathlib.Path(__file__).resolve().parent.parent / 'static_files'
        font = root / 'fonts' / 'source-sans-pro'
        self.assertIn('SIL Open Font License', (font / 'LICENSE.md').read_text(encoding='utf-8'))
        css = (font / 'source-sans-pro.css').read_text(encoding='utf-8')
        for face in ('Light', 'Regular', 'It', 'Bold'):
            self.assertIn(f'SourceSansPro-{face}.woff2', css)
            self.assertEqual((font / f'SourceSansPro-{face}.woff2').read_bytes()[:4], b'wOF2')
        chart = root / 'vendor' / 'chart.js-4.6.3'
        self.assertIn('MIT', (chart / 'LICENSE.md').read_text(encoding='utf-8'))
        self.assertIn('Chart.js v4.6.3', (chart / 'chart.umd.min.js').read_text(encoding='utf-8')[:200])


class SecurityHeaderTests(TestCase):
    def test_django_sends_its_security_headers(self):
        response = self.client.get('/accounts/login/')
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response['X-Frame-Options'], 'DENY')
        self.assertEqual(response['Referrer-Policy'], 'same-origin')
        self.assertEqual(response['Cross-Origin-Opener-Policy'], 'same-origin')


class BrowserLibraryManifestTests(TestCase):
    """third_party/browser-libraries lists what static_files really serves, so
    that the vulnerability scan checks the versions that are deployed."""

    HEADERS = {
        # npm name: (file, pattern that reads the version from its header)
        'admin-lte': ('vendor/adminlte-4.10.5/adminlte.min.js', r'AdminLTE v([0-9.]+)'),
        'bootstrap': ('vendor/bootstrap-5.3.9/bootstrap.bundle.min.js', r'Bootstrap v([0-9.]+)'),
        'datatables.net': ('vendor/datatables-3.1.6/dataTables.min.js', r'DataTables ([0-9.]+)'),
        'datatables.net-responsive': ('vendor/datatables-3.1.6/dataTables.responsive.min.js', r'Responsive ([0-9.]+) for'),
        'datatables.net-responsive-bs5': ('vendor/datatables-3.1.6/responsive.bootstrap5.min.js', r'styling ([0-9.]+) for'),
        'tom-select': ('vendor/tom-select-2.7.0/tom-select.complete.min.js', r'Tom Select v([0-9.]+)'),
        'overlayscrollbars': ('vendor/overlayscrollbars-2.17.1/overlayscrollbars.browser.es6.min.js', r'Version: ([0-9.]+)'),
        '@fortawesome/fontawesome-free': ('vendor/fontawesome-7.3.1/css/all.min.css', r'Font Awesome Free ([0-9.]+)'),
        'chart.js': ('vendor/chart.js-4.6.3/chart.umd.min.js', r'Chart\.js v([0-9.]+)'),
    }
    # Files without a version header: the files of the listed release, by digest
    DIGESTS = {
        'datatables.net-bs5': [('vendor/datatables-3.1.6/dataTables.bootstrap5.min.js', 'f21ebd37ba224864'), ('vendor/datatables-3.1.6/dataTables.bootstrap5.min.css', '5ff84d5553f3a60b')],
        'tom-select': [('vendor/tom-select-2.7.0/tom-select.bootstrap5.min.css', '4b819a8a46757f55')],
    }

    def test_files_without_a_header_are_the_listed_release(self):
        import hashlib
        for name, files in self.DIGESTS.items():
            for path, digest in files:
                with self.subTest(file=path):
                    self.assertIn(name, self.locked)
                    self.assertEqual(hashlib.sha256((self.root / 'static_files' / path).read_bytes()).hexdigest()[:16], digest)

    def test_the_pages_load_no_jquery_and_no_library_of_before(self):
        static = self.root / 'static_files'
        self.assertFalse((static / 'AdminLTE-3.2.0').exists())
        self.assertFalse((static / 'plugins/chosen').exists())
        for template in (self.root / 'templates').rglob('*.html'):
            text = template.read_text()
            with self.subTest(template=template.name):
                self.assertNotIn('jquery', text.lower())
                self.assertNotIn('AdminLTE-3', text)

    # diff2html's bundle has no version header; it is identified by its digest
    DIFF2HTML_SHA256 = {'3.8.13': '85eb9acdbb821e3e'}

    def setUp(self):
        import json
        import pathlib
        self.root = pathlib.Path(__file__).resolve().parent.parent
        lock = json.loads((self.root / 'third_party/browser-libraries/package-lock.json').read_text())
        self.locked = {k.removeprefix('node_modules/'): v['version']
                       for k, v in lock['packages'].items() if k}

    def test_versions_in_the_files_match_the_manifest(self):
        import re
        for name, (path, pattern) in self.HEADERS.items():
            with self.subTest(library=name):
                text = (self.root / 'static_files' / path).read_text(encoding='utf-8', errors='replace')
                found = re.search(pattern, text)
                self.assertIsNotNone(found, f'no version header in {path}')
                self.assertEqual(found.group(1), self.locked[name])

    # xterm.js carries no version header either: the files are the ones of the
    # npm tarballs whose published SHA-512 was checked when they were added
    XTERM_SHA256 = {'@xterm/xterm': ('vendor/xterm-6.0.0/xterm.js', '6.0.0', '14903579ff54664c'),
                    '@xterm/addon-fit': ('vendor/xterm-6.0.0/addon-fit.js', '0.11.0', 'ba3ea256ce0620a0')}

    def test_xterm_is_the_listed_release(self):
        import hashlib
        for name, (path, version, digest) in self.XTERM_SHA256.items():
            with self.subTest(library=name):
                self.assertEqual(self.locked[name], version)
                self.assertEqual(hashlib.sha256((self.root / 'static_files' / path).read_bytes()).hexdigest()[:16], digest)
                self.assertTrue((self.root / 'static_files/vendor/xterm-6.0.0/LICENSE').exists())

    def test_diff2html_is_the_listed_release(self):
        import hashlib
        digest = hashlib.sha256((self.root / 'static_files/plugins/diff2html/diff2html.min.js').read_bytes())
        self.assertEqual(digest.hexdigest()[:16], self.DIFF2HTML_SHA256[self.locked['diff2html']])

    def test_package_json_and_lock_agree(self):
        import json
        package = json.loads((self.root / 'third_party/browser-libraries/package.json').read_text())
        self.assertEqual(package['dependencies'], self.locked)

    def test_no_demo_pages_or_unused_bundles_are_served(self):
        static = self.root / 'static_files'
        html = [p for p in static.rglob('*.html') if p.name != 'index.html' or p.parent != static]
        self.assertEqual(html, [], 'demo pages would be served from the installation\'s own origin')
        self.assertEqual(list(static.rglob('*.zip')), [])


class CsrfTests(Fixture):
    """Actions that change something cannot be triggered from a foreign page:
    a GET does nothing, and a POST needs the CSRF token of this installation."""

    def setUp(self):
        from django.test import Client
        self.browser = Client(enforce_csrf_checks=True)
        self.browser.force_login(make_user(50))
        self.browser.get('/status/')  # receives the CSRF cookie, as a real browser would
        self.token = self.browser.cookies['csrftoken'].value

    def actions(self):
        """(url, POST body, check that it happened)"""
        from router_manager.models import Router, RouterGroup, SSHKey
        return [
            (f'/router/manage/?uuid={self.router.uuid}', {'action': 'delete', 'confirmation': 'delete'},
             lambda: not Router.objects.filter(pk=self.router.pk).exists()),
            (f'/router/manage_group/?uuid={self.group.uuid}', {'action': 'delete', 'confirmation': 'delete'},
             lambda: not RouterGroup.objects.filter(pk=self.group.pk).exists()),
            (f'/ssh_keys/manage/?uuid={self.sshkey.uuid}', {'action': 'delete', 'confirmation': 'delete'},
             lambda: not SSHKey.objects.filter(pk=self.sshkey.pk).exists()),
            (f'/backup/delete/?uuid={self.backup.uuid}', {'confirmation': f'delete{self.backup.id}'},
             lambda: not RouterBackup.objects.filter(pk=self.backup.pk).exists()),
            (f'/fleet_commander/task/abort/?uuid={self.task.uuid}', {'confirmation': 'abort'},
             lambda: CommandTask.objects.get(pk=self.task.pk).status == 'aborted'),
            (f'/system/notifications/channel/?uuid={self.channel.uuid}', {'action': 'delete', 'confirmation': 'delete'},
             lambda: not MessageChannel.objects.filter(pk=self.channel.pk).exists()),
            (f'/router/import_tool/details/?uuid={self.csv.uuid}', {'action': 'delete'},
             lambda: not CsvData.objects.filter(pk=self.csv.pk).exists()),
        ]

    def test_a_get_never_changes_anything(self):
        from urllib.parse import urlencode
        for url, body, happened in self.actions():
            with self.subTest(url=url):
                self.browser.get(url + '&' + urlencode(body))
                self.assertFalse(happened(), f'GET {url} changed something')

    def test_a_post_without_the_token_is_refused(self):
        for url, body, happened in self.actions():
            with self.subTest(url=url):
                self.assertEqual(self.browser.post(url, body).status_code, 403)
                self.assertFalse(happened())

    def test_a_post_with_the_token_works(self):
        for url, body, happened in self.actions():
            with self.subTest(url=url):
                self.browser.post(url, {**body, 'csrfmiddlewaretoken': self.token})
                self.assertTrue(happened(), f'POST {url} did not act')

    def test_user_delete_instant_backup_and_sign_out(self):
        from router_manager.models import RouterStatus
        victim = make_user(10, username='victim')
        acl = UserAcl.objects.get(user=victim)
        self.browser.get(f'/user/manage/?uuid={acl.uuid}&action=delete&confirmation=victim')
        self.assertTrue(victim.__class__.objects.filter(pk=victim.pk).exists())

        RouterStatus.objects.filter(router=self.router).update(backup_lock=None)
        count = RouterBackup.objects.count()
        self.browser.get(f'/router/create_instant_backup/?uuid={self.router.uuid}')
        self.assertEqual(RouterBackup.objects.count(), count)

        self.browser.get('/accounts/logout/')
        self.assertEqual(self.browser.get('/user/list/').status_code, 200, 'a GET must not sign out')
        self.assertEqual(self.browser.post('/accounts/logout/').status_code, 403)
        self.browser.post('/accounts/logout/', {'csrfmiddlewaretoken': self.token})
        self.assertEqual(self.browser.get('/user/list/').status_code, 302)

    def test_import_run_needs_post(self):
        self.assertEqual(self.browser.get(
            f'/router/import_tool/run_import_task/?uuid={self.import_task.uuid}').status_code, 405)


class ErrorLoggingTests(TestCase):
    """A server error leaves its traceback in the container log (stderr), also
    with DEBUG off - Django's default would only e-mail it."""

    def test_a_server_error_is_logged_with_its_traceback(self):
        import io
        import logging
        from django.test import Client
        stream = io.StringIO()
        handler = logging.getLogger('django.request').handlers[0]
        self.assertIsInstance(handler, logging.StreamHandler)
        with mock.patch.object(handler, 'stream', stream), \
                mock.patch('dashboard.views.get_directory_statistics', side_effect=RuntimeError('boom')):
            client = Client(raise_request_exception=False)
            client.force_login(make_user(10))
            self.assertEqual(client.get('/status/').status_code, 500)
        logged = stream.getvalue()
        self.assertIn('ERROR django.request: Internal Server Error: /status/', logged)
        self.assertIn('RuntimeError: boom', logged)
        self.assertIn('Traceback', logged)


class FieldFitTests(TestCase):
    """Every default and every choice of a text field fits the field.

    The test databases are SQLite, which ignores max_length; PostgreSQL - what
    installations run - refuses a value that does not fit. A default one
    character too long made the schedule pages fail on every PostgreSQL
    installation while every test passed. This catches that class of mistake
    on any database.
    """

    def test_defaults_and_choices_fit_their_fields(self):
        from django.apps import apps
        from django.db import models
        from django.db.models.fields import NOT_PROVIDED
        problems = []
        for model in apps.get_models():
            for field in model._meta.get_fields():
                if not isinstance(field, models.CharField) or not field.max_length:
                    continue
                default = field.default
                if default is not NOT_PROVIDED and not callable(default) and default is not None \
                        and len(str(default)) > field.max_length:
                    problems.append(f'{model._meta.label}.{field.name} default {default!r}')
                for value, _ in field.flatchoices:
                    if value is not None and len(str(value)) > field.max_length:
                        problems.append(f'{model._meta.label}.{field.name} choice {value!r}')
        self.assertEqual(problems, [])

    def test_schedule_defaults_can_be_stored(self):
        from fleet_commander.models import ScheduleDefaults
        self.assertEqual(ScheduleDefaults.load().name, 'schedule_defaults')


class ComposeVariableTests(TestCase):
    """docker compose warns about every variable it finds unset. A variable a
    compose file reads is either given a value by .env.example or carries a
    default in the compose file - so a first installation starts without
    warnings."""

    def test_every_variable_has_a_value_or_a_default(self):
        import pathlib
        import re
        root = pathlib.Path(__file__).resolve().parent.parent
        example = (root / '.env.example').read_text()
        set_in_example = set(re.findall(r'^([A-Z_]+)=', example, re.MULTILINE))
        for compose in sorted(root.glob('docker-compose*.yml')):
            for name in set(re.findall(r'\$\{([A-Z_]+)\}', compose.read_text())):
                with self.subTest(file=compose.name, variable=name):
                    self.assertIn(name, set_in_example, f'${{{name}}} has no default and .env.example does not set it')


class ContentSecurityPolicyTests(TestCase):
    """Only this installation's own files run or style a page: the policy is
    sent, and nothing in the pages needs more than it allows."""

    def test_every_page_sends_the_policy(self):
        from routerfleet.testing import make_user
        policy_parts = ["default-src 'self'", "script-src 'self';", "style-src 'self';", "object-src 'none'",
                        "frame-ancestors 'none'", "base-uri 'self'", "form-action 'self'"]
        for url in ('/accounts/login/',):
            policy = self.client.get(url)['Content-Security-Policy']
            for part in policy_parts:
                self.assertIn(part, policy, url)
        self.client.force_login(make_user(50))
        for url in ('/status/', '/router/list/', '/system/', '/user/settings/'):
            policy = self.client.get(url)['Content-Security-Policy']
            with self.subTest(url=url):
                self.assertNotIn('unsafe', policy)
                for part in policy_parts:
                    self.assertIn(part, policy)

    def test_no_inline_script_handler_or_style_in_the_markup(self):
        import pathlib
        import re
        root = pathlib.Path(__file__).resolve().parent.parent
        sources = list((root / 'templates').rglob('*.html'))
        # Markup also comes from Python: crispy HTML() snippets and the like
        sources += [p for p in root.glob('*/*.py') if 'test' not in p.name and '/migrations/' not in str(p)]
        patterns = {
            'inline script': re.compile(r'<script(?![^>]*\bsrc=)[^>]*>', re.IGNORECASE),
            'inline handler': re.compile(r'<[^>]+\son[a-z]+\s*=\s*["\']', re.IGNORECASE),
            'style attribute': re.compile(r'<[^>]+\sstyle\s*=\s*["\']', re.IGNORECASE),
            'style element': re.compile(r'<style\b', re.IGNORECASE),
            'javascript: link': re.compile(r'href\s*=\s*["\']javascript:', re.IGNORECASE),
        }
        for source in sources:
            text = source.read_text()
            if source.suffix == '.py':
                # Comments may name what is forbidden; code may not
                text = '\n'.join(line for line in text.split('\n') if not line.lstrip().startswith('#'))
            for name, pattern in patterns.items():
                with self.subTest(file=str(source.relative_to(root)), kind=name):
                    self.assertIsNone(pattern.search(text))


class ProxiedHostTests(TestCase):
    """nginx hands the Host header on as the browser sent it, port included.
    With $host the port is dropped: behind a published port other than 443
    (8443:443) Django then sees 10.0.0.5 while the browser's origin is
    https://10.0.0.5:8443, and every form fails the CSRF origin check - and the
    console's same-origin check with it."""

    def test_nginx_keeps_the_port_of_the_host(self):
        import pathlib
        root = pathlib.Path(__file__).resolve().parent.parent
        script = (root / 'containers/nginx/rf_https.sh').read_text()
        self.assertNotIn('proxy_set_header Host \\$host;', script)
        self.assertIn('proxy_set_header Host \\$http_host;', script)
        for conf in sorted((root / 'containers/nginx').glob('*.conf')):
            text = conf.read_text()
            with self.subTest(file=conf.name):
                self.assertNotIn('proxy_set_header Host $host;', text)
                if 'proxy_pass' in text:
                    self.assertIn('proxy_set_header Host $http_host;', text)

    @override_settings(ALLOWED_HOSTS=['10.0.0.5'], SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'))
    def test_a_form_posted_through_a_published_port_passes_the_origin_check(self):
        from django.test import Client
        from routerfleet.testing import make_user
        make_user(50)   # with no user at all, sign-in sends to creating the first one
        client = Client(enforce_csrf_checks=True)
        headers = {'HTTP_HOST': '10.0.0.5:8443', 'HTTP_X_FORWARDED_PROTO': 'https'}
        page = client.get('/accounts/login/', **headers)
        token = page.cookies['csrftoken'].value
        response = client.post('/accounts/login/', {'csrfmiddlewaretoken': token, 'username': 'x', 'password': 'y'},
                               HTTP_ORIGIN='https://10.0.0.5:8443', **headers)
        self.assertNotEqual(response.status_code, 403)
        # And the port dropped, as $host did: refused
        response = client.post('/accounts/login/', {'csrfmiddlewaretoken': token, 'username': 'x', 'password': 'y'},
                               HTTP_ORIGIN='https://10.0.0.5:8443', HTTP_HOST='10.0.0.5', HTTP_X_FORWARDED_PROTO='https')
        self.assertEqual(response.status_code, 403)



class PublishedPortTests(TestCase):
    """HTTP_PORT / HTTPS_PORT: the ports on the host are settings, and an HTTP
    request is redirected to the HTTPS port actually published - rendered by
    the real rf_https.sh, in the default mode and in a certificate mode."""

    def render(self, mode=None, **env):
        import json
        import os
        import pathlib
        import shutil
        import subprocess
        import tempfile
        root = pathlib.Path(__file__).resolve().parent.parent
        work = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        for name in ('virtualhost.conf', 'virtualhost_noredirect.conf'):
            shutil.copy(root / 'containers/nginx' / name, work / f'{name}.disabled')
        certs = work / 'certificate'
        (certs / 'custom').mkdir(parents=True)
        (certs / 'custom/fullchain.pem').write_text('x')
        (certs / 'custom/privkey.pem').write_text('x')
        if mode:
            (certs / 'routerfleet-https.json').write_text(json.dumps({'mode': mode, 'trusted_proxies': ['192.0.2.10']}))
        environment = {'PATH': os.environ['PATH'], 'RF_TEMPLATES': str(work), 'RF_CERT_DIR': str(certs), **env}
        result = subprocess.run(['sh', str(root / 'containers/nginx/rf_https.sh'), 'render'],
                                capture_output=True, text=True, env=environment, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_the_default_ports_redirect_as_before(self):
        self.assertIn('return 301 https://$host$request_uri;', self.render())
        self.assertIn('return 301 https://$host$request_uri;', self.render(HTTPS_PORT='443'))

    def test_another_https_port_is_where_http_redirects(self):
        self.assertIn('return 301 https://$host:8443$request_uri;', self.render(HTTPS_PORT='8443'))
        self.assertIn('return 301 https://$host:8443$request_uri;', self.render('custom', HTTPS_PORT='8443'))

    def test_a_value_that_is_not_a_port_redirects_to_443(self):
        for value in ('84;43', '0', '70000', 'abc'):
            with self.subTest(value=value):
                self.assertIn('return 301 https://$host$request_uri;', self.render('custom', HTTPS_PORT=value))

    def test_every_mode_passes_the_host_with_its_port(self):
        for page in (self.render(), self.render('custom')):
            self.assertIn('proxy_set_header Host $http_host;', page)
            self.assertNotIn('proxy_set_header Host $host;', page)

    def test_behind_a_proxy_plain_http_with_the_host_and_trusted_proxies_only(self):
        page = self.render('proxy', HTTPS_PORT='8443')
        self.assertIn('proxy_set_header Host $http_host;', page)
        self.assertIn('set_real_ip_from 192.0.2.10;', page)
        self.assertNotIn('return 301', page)       # the proxy does TLS; no redirect here
        self.assertNotIn('listen 443', page)


class EnvFileTests(TestCase):
    """.env.example, the .env table of docs/installation.md and the compose files
    agree: every documented variable is in .env.example, explained, and reaches
    a container in every compose file that runs one - parsed, not searched, so a
    line that lands in the wrong place fails."""

    def setUp(self):
        import pathlib
        import re
        import yaml
        self.root = pathlib.Path(__file__).resolve().parent.parent
        guide = (self.root / 'docs/installation.md').read_text()
        table = guide[guide.index('### `.env` variables'):guide.index('### Set by the compose file')]
        self.documented = set(re.findall(r'^\| `([A-Z_]+)` \|', table, re.M))
        self.example = (self.root / '.env.example').read_text()
        self.compose = {name: yaml.safe_load((self.root / name).read_text())
                        for name in ('docker-compose.yml', 'docker-compose-no-postgres.yml', 'docker-compose-dev.yml')}

    def test_every_documented_variable_is_in_env_example_with_an_explanation(self):
        import re
        self.assertGreater(len(self.documented), 12)
        for name in sorted(self.documented):
            with self.subTest(variable=name):
                line = re.search(rf'^#?{name}=.*$', self.example, re.M)
                self.assertIsNotNone(line, f'{name} is not in .env.example')
                before = self.example[:line.start()].rstrip().split('\n')[-1]
                self.assertTrue(before.startswith('#'), f'{name} has no comment above it')

    def test_every_variable_in_env_example_is_documented(self):
        import re
        for name in set(re.findall(r'^#?([A-Z][A-Z_]+)=', self.example, re.M)):
            with self.subTest(variable=name):
                self.assertIn(name, self.documented)

    def test_every_documented_variable_reaches_a_container(self):
        import re
        for file, compose in self.compose.items():
            passed = set()
            for service in compose['services'].values():
                for entry in service.get('environment', []) + service.get('ports', []):
                    passed.update(re.findall(r'\$\{([A-Z_]+)', str(entry)))
            for name in sorted(self.documented):
                if name.startswith('POSTGRES_') and name not in ('POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD',
                                                                 'POSTGRES_HOST', 'POSTGRES_PORT'):
                    continue
                with self.subTest(file=file, variable=name):
                    self.assertIn(name, passed)

    def test_nginx_gets_its_settings_and_publishes_the_chosen_ports(self):
        for file, compose in self.compose.items():
            nginx = compose['services']['routerfleet-nginx']
            names = {entry.split('=', 1)[0] for entry in nginx['environment']}
            with self.subTest(file=file):
                self.assertTrue({'HTTPS_REDIRECT_POLICY', 'HTTPS_PORT', 'HTTPS_MODE_OVERRIDE', 'LETSENCRYPT_STAGING'} <= names)
                self.assertEqual(nginx['ports'], ['${HTTP_PORT:-80}:80', '${HTTPS_PORT:-443}:443'])
                self.assertTrue(all(value is None for value in compose['volumes'].values()), 'a stray line in volumes')


class HashedStaticFilesTests(TestCase):
    """Static file names carry the hash of their content (kept a year by
    browsers); the vendor files' source-map comments never stop collectstatic,
    and a name not collected falls back to the plain one."""

    def test_source_maps_are_not_followed(self):
        from routerfleet.static_storage import HashedStaticFiles
        for _, patterns in HashedStaticFiles.patterns:
            for pattern in patterns:
                self.assertNotIn('sourceMappingURL', pattern if isinstance(pattern, str) else pattern[0])
        css = dict(HashedStaticFiles.patterns)['*.css']
        self.assertTrue(any('url' in (p if isinstance(p, str) else p[0]) for p in css), 'fonts in CSS still hashed')

    def test_a_name_not_collected_is_served_plain(self):
        import tempfile
        from routerfleet.static_storage import HashedStaticFiles
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(HashedStaticFiles(location=root).stored_name('routerfleet/app.js'), 'routerfleet/app.js')

    def test_templates_name_static_files_through_the_static_tag(self):
        import pathlib
        import re
        root = pathlib.Path(__file__).resolve().parent.parent / 'templates'
        written = [str(p.relative_to(root)) for p in root.rglob('*.html') if re.search(r'"/static/', p.read_text())]
        self.assertEqual(written, [], 'a path written by hand is never hashed')


ROOT_DIR = Path(__file__).resolve().parent.parent


class DataTablesMarkupTests(SimpleTestCase):
    """A table DataTables takes over (datatables-*) never holds a row spanning
    its columns - an empty list once showed "Requested unknown parameter '1'
    for row 0" - it says it is empty with data-empty instead."""

    def test_no_spanning_row_in_a_datatables_table(self):
        import re
        offenders = []
        for path in (ROOT_DIR / 'templates').rglob('*.html'):
            text = path.read_text()
            for table in re.findall(r'<table[^>]*datatables[^>]*>.*?</table>', text, re.S):
                if 'colspan' in table:
                    offenders.append(str(path.relative_to(ROOT_DIR)))
        self.assertEqual(offenders, [])


class TestCacheIsolationTests(SimpleTestCase):
    """Tests never read the limits cache of an installation running on the
    same machine: the runner gives them a folder of their own."""

    def test_the_limits_cache_is_private_to_the_run(self):
        import tempfile
        from django.core.cache import caches
        shared = str(Path(tempfile.gettempdir(), 'routerfleet-limits'))
        self.assertNotEqual(caches['limits']._dir, shared)
        self.assertIn('routerfleet-test-limits-', caches['limits']._dir)


class EveryPageNeedsSignInTests(TestCase):
    """Every address answers a signed-out visitor with the sign-in page, except
    the few that must work without one. A view that forgets @login_required
    fails here (the password change page once did)."""

    PUBLIC = {
        '/accounts/login/', '/accounts/logout/', '/accounts/password_reset/sent/', '/accounts/reset/done/',
        '/accounts/passkey/options/', '/accounts/passkey/login/',
    }

    def routes(self):
        from django.urls import URLPattern, URLResolver, get_resolver

        def walk(patterns, prefix=''):
            for pattern in patterns:
                if isinstance(pattern, URLResolver):
                    yield from walk(pattern.url_patterns, prefix + str(pattern.pattern))
                elif isinstance(pattern, URLPattern):
                    yield prefix + str(pattern.pattern), pattern.callback
        for route, view in walk(get_resolver().url_patterns):
            if '<' not in route and not route.startswith(('static', 'media', 'admin')):
                yield '/' + route.lstrip('^').rstrip('$'), view

    def test_signed_out_visitors_are_sent_to_sign_in(self):
        from django.contrib.auth.models import User
        User.objects.create_user('someone', password='test-only-password-1')
        answered = []
        for url, _view in self.routes():
            # The scheduler's endpoints have their own lock (routerlib/decorators.py)
            if url in self.PUBLIC or url.startswith('/cron/'):
                continue
            for method in ('get', 'post'):
                response = getattr(self.client, method)(url)
                location = response.get('Location', '')
                if response.status_code == 301:
                    continue   # an old address forwarding to a page checked here too
                if response.status_code in (302, 303) and location.startswith('/accounts/login/'):
                    continue
                if response.status_code in (403, 404, 405):
                    continue
                answered.append(f'{method.upper()} {url} -> {response.status_code} {location}')
        self.assertEqual(answered, [])


class DialogClassesTests(SimpleTestCase):
    """A dialog's classes are its own: the global search was once styled with
    the class of the lists' search boxes, and the rule that hides a closed
    dialog hid the Devices and Backup searches."""

    def test_no_dialog_shares_a_class_with_another_element(self):
        import re
        tags = {}   # class -> set of tag names it is used on
        for path in (ROOT_DIR / 'templates').rglob('*.html'):
            for tag, classes in re.findall(r'<([a-z0-9]+)\b[^>]*?\bclass="([^"{]*)"', path.read_text()):
                for name in classes.split():
                    tags.setdefault(name, set()).add(tag)
        shared = {name: sorted(used) for name, used in tags.items() if 'dialog' in used and len(used) > 1}
        self.assertEqual(shared, {})

    def test_the_list_searches_are_not_styled_as_the_dialog(self):
        css = (ROOT_DIR / 'static_files/routerfleet/app.css').read_text()
        self.assertNotIn('.rf-search:not([open])', css)
        self.assertIn('.rf-gsearch:not([open])', css)


class NginxStaticRootTests(SimpleTestCase):
    """nginx serves the static files from a real folder: "root /" is an empty
    root once nginx drops its trailing slash, and nginx 1.31.11 stopped
    resolving it to the files (every static file answered 404)."""

    def test_no_empty_root(self):
        nginx = ROOT_DIR / 'containers/nginx'
        for name in ('virtualhost.conf', 'virtualhost_noredirect.conf', 'rf_https.sh'):
            text = (nginx / name).read_text()
            with self.subTest(file=name):
                self.assertNotIn('root /;', text)
                self.assertIn('root /var/www;', text)
        self.assertIn('ln -s /static /var/www/static', (nginx / 'Dockerfile-nginx').read_text())
