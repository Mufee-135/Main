from __future__ import annotations
import re
import datetime
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime

from CaterSmart.models import Report, Profile


class Command(BaseCommand):
    help = "Reconstruct Report entries from a log file by finding report generation requests."

    def add_arguments(self, parser):
        parser.add_argument('--logfile', '-f', type=str, default='access.log', help='Path to log file')
        parser.add_argument('--admin', '-a', type=str, default=None, help='Admin username to attribute reports to')
        parser.add_argument('--report-type', '-t', type=str, default='Event', help='Report type to assign')
        parser.add_argument('--dry-run', action='store_true', help="Show what would be created without saving")

    def handle(self, *args, **options):
        logfile = options['logfile']
        admin_username = options['admin']
        report_type = options['report_type']
        dry_run = options['dry_run']

        # resolve admin profile
        admin_profile = None
        if admin_username:
            try:
                admin_profile = Profile.objects.get(user__username=admin_username, role='admin')
            except Profile.DoesNotExist:
                self.stderr.write(f"No admin Profile found for username '{admin_username}'")
                return
        else:
            admin_profile = Profile.objects.filter(role='admin').first()
            if not admin_profile:
                self.stderr.write('No admin Profile exists in the DB; create one or pass --admin')
                return

        try:
            with open(logfile, 'r', encoding='utf-8', errors='ignore') as fh:
                lines = fh.readlines()
        except FileNotFoundError:
            self.stderr.write(f"Log file not found: {logfile}")
            return

        # try common timestamp patterns (ISO-like)
        ts_re = re.compile(r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+\-]\d{2}:?\d{2})?)")

        matches = []
        for line in lines:
            if 'report_generation' in line or 'cater_smart_report.pdf' in line or '/report_generation' in line:
                m = ts_re.search(line)
                ts = None
                if m:
                    try:
                        ts = parse_datetime(m.group(1))
                    except Exception:
                        ts = None
                matches.append((line.strip(), ts))

        if not matches:
            self.stdout.write('No report-generation entries found in the provided log.')
            return

        created = 0
        for raw_line, ts in matches:
            details = (
                f"Reconstructed from log line: {raw_line}\n"
                f"Original timestamp parsed: {ts.isoformat() if ts else 'unknown'}"
            )

            if dry_run:
                self.stdout.write(f"DRY RUN: would create Report (type={report_type}) for admin={admin_profile.user.username} ts={ts}")
                continue

            r = Report.objects.create(admin=admin_profile, report_type=report_type, details=details)
            if ts:
                try:
                    Report.objects.filter(pk=r.pk).update(generated_on=ts)
                except Exception:
                    # ignore if DB doesn't allow setting auto_now_add
                    pass
            created += 1

        self.stdout.write(f"Created {created} Report(s) from log '{logfile}'")
