import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from reconcile import main, read_ledger, reconcile


class ReconciliationTests(unittest.TestCase):
    def test_sample(self):
        folder = Path(__file__).parent
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([str(folder / 'crossings.csv'), str(folder / 'receipts.csv'), '--json'])
        report = json.loads(out.getvalue())
        self.assertEqual(code, 1)
        self.assertEqual((report['tickets'], report['matches'], report['review']), (7, 2, 5))
        self.assertEqual(report['paired_gap'], 500)
        self.assertEqual([r['status'] for r in report['issues']],
                         ['amount_mismatch', 'missing_receipt', 'duplicate',
                          'missing_receipt', 'receipt_only'])

    def test_zero_is_a_real_payment(self):
        self.assertEqual(reconcile({'01': [0]}, {'01': [0]})['matches'], 1)
        self.assertEqual(reconcile({'01': [0]}, {})['review'], 1)

    def test_duplicate_precedes_missing(self):
        r = reconcile({'a': [5, 5]}, {})
        self.assertEqual(r['issues'][0]['status'], 'duplicate')
        self.assertEqual(r['paired_gap'], 0)

    def test_overpayment_is_negative(self):
        self.assertEqual(reconcile({'X': [10]}, {'X': [15]})['paired_gap'], -5)

    def test_equal_totals_can_hide_errors(self):
        r = reconcile({'x': [3], 'y': [7]}, {'y': [3], 'x': [7]})
        self.assertEqual((r['paired_gap'], r['review']), (0, 2))

    def test_bom_whitespace_and_repeated_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'input.csv'
            path.write_text('ticket_id,paid\n 001 ,15\n001,25\n1,40\n', encoding='utf-8-sig')
            self.assertEqual(read_ledger(path, 'paid'), {'001': [15, 25], '1': [40]})

    def test_invalid_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.csv'
            for row in [',10', 'a,1,2', 'a,-5', 'a,0.2', 'a,NaN', 'a,', 'a']:
                with self.subTest(row=row), self.assertRaises(ValueError):
                    path.write_text('ticket_id,paid\n' + row, encoding='utf-8')
                    read_ledger(path, 'paid')

    def test_invalid_file_returns_two(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main([__file__, __file__]), 2)


if __name__ == '__main__':
    unittest.main()
