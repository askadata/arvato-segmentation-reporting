"""Exercise the report update without access to proprietary inputs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import nbformat
from finalize_discussion import finalize


class DiscussionTest(unittest.TestCase):
    def test_rerun_preserves_code_and_replaces_summary(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "results").mkdir()
            path = root / "Identify_Customer_Segments.ipynb"
            code = nbformat.v4.new_code_cell("print(42)")
            nbformat.write(nbformat.v4.new_notebook(cells=[code]), path)
            summary = dict(population_total=100, customers_total=50,
                           population_retained=100, customers_retained=50,
                           pca_components=4, explained_variance=0.92, clusters=2,
                           over_cluster=1, under_cluster=0, comparison=[
                               dict(cluster=1, customer_share=.6, population_share=.4,
                                    representation_ratio=1.5),
                               dict(cluster=0, customer_share=.4, population_share=.6,
                                    representation_ratio=2/3)])
            (root / "results/summary.json").write_text(json.dumps(summary))
            finalize(root)
            finalize(root)
            book = nbformat.read(path, as_version=4)
            self.assertEqual(len(book.cells), 2)
            self.assertEqual(book.cells[0], code)
            self.assertIn("60.00%", book.cells[1].source)
            self.assertIn("below", book.cells[1].source)
