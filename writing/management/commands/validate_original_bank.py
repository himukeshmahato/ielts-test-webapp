"""Validate the release and optionally its persisted database copy."""
import json
from django.core.management.base import BaseCommand, CommandError
from writing import original_bank
from writing.models import OriginalPracticeTest


class Command(BaseCommand):
    help = 'Validate all 80 original tests and optionally compare the stored bank.'

    def add_arguments(self, parser):
        parser.add_argument('--database', action='store_true')

    def handle(self, *args, **options):
        hashes, totals = set(), {'reading_questions': 0, 'listening_questions': 0, 'writing_tasks': 0, 'speaking_tests': 0}
        stored = {}
        if options['database']:
            stored = {row.test_id: row for row in OriginalPracticeTest.objects.all()}
            if len(stored) != 80:
                raise CommandError(f'Expected 80 persisted tests, found {len(stored)}')
        for test_id in original_bank.TEST_IDS:
            book, number = original_bank.coordinates(test_id)
            payload = original_bank.build_test(book, number)
            try:
                original_bank.validate_payload(payload)
            except (ValueError, KeyError, TypeError) as exc:
                raise CommandError(f'Test {test_id}: {exc}') from exc
            digest = original_bank.content_hash(payload)
            if digest in hashes:
                raise CommandError(f'Duplicate payload: {test_id}')
            hashes.add(digest)
            if options['database']:
                row = stored[test_id]
                if row.content_hash != digest or original_bank.content_hash(row.payload) != digest:
                    raise CommandError(f'Stored content differs for {test_id}')
            totals['reading_questions'] += sum(len(g['questions']) for g in payload['reading']['passages'])
            totals['listening_questions'] += sum(len(g['questions']) for g in payload['listening']['parts'])
            totals['writing_tasks'] += 2
            totals['speaking_tests'] += 1
        self.stdout.write(self.style.SUCCESS(json.dumps({'books': 20, 'tests': len(hashes), **totals, 'database_verified': options['database']})))
