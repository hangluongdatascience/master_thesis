"""Checks for the self-contained, individually editable EDA notebook."""

import ast
import unittest
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]


class InlineNotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = nbformat.read(ROOT / "notebooks/full_eda_analysis.ipynb", as_version=4)
        cls.code = [c for c in cls.notebook.cells if c.cell_type == "code"]
        cls.trees = [ast.parse(c.source.replace("%matplotlib inline", "")) for c in cls.code]

    def test_valid_notebook_and_cell_syntax(self):
        nbformat.validate(self.notebook)
        for cell in self.code:
            compile(cell.source.replace("%matplotlib inline", ""), "cell", "exec")

    def test_no_project_or_dynamic_code_loading(self):
        for tree in self.trees:
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    self.assertFalse((node.module or "").startswith("src"))
                if isinstance(node, ast.Import):
                    self.assertFalse(any(alias.name.startswith(("src", "runpy")) for alias in node.names))
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotIn(node.func.id, ("exec", "eval", "__import__", "FullEDA"))
        self.assertNotIn("sys.path", "\n".join(c.source for c in self.code))

    def test_each_figure_has_one_editable_cell(self):
        plots = [c for c in self.code if "editable_figure" in c.metadata]
        self.assertEqual(len(plots), 23)
        self.assertEqual(len({c.metadata.editable_figure for c in plots}), 23)
        for cell in plots:
            calls = [n for n in ast.walk(ast.parse(cell.source)) if isinstance(n, ast.Call)
                     and isinstance(n.func, ast.Name) and n.func.id == "export_figure"]
            self.assertEqual(len(calls), 1)
            stem = calls[0].args[1]
            if isinstance(stem, ast.BinOp) and isinstance(stem.op, ast.Add):
                stem_value = stem.left.value + stem.right.value
            else:
                stem_value = stem.value
            self.assertEqual(stem_value, cell.metadata.editable_figure)
            self.assertIn("figsize=", cell.source)

    def test_helpers_are_embedded(self):
        functions = {n.name for tree in self.trees for n in tree.body if isinstance(n, ast.FunctionDef)}
        self.assertTrue({"parse_latlong", "parse_route", "load_locations", "haversine", "route_distance",
                         "apply_chart_style", "figure", "bars", "save_and_show", "export_table",
                         "export_figure", "waiting_column", "sum_observed"}.issubset(functions))

    def test_region_palette_is_distinct_and_fixed(self):
        assignment = next(n for tree in self.trees for n in tree.body
                          if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == "REGION_COLORS"
                                  for t in n.targets))
        palette = ast.literal_eval(assignment.value)
        self.assertEqual(palette, {"north": "#DCEAF7", "middle": "#F7E5D6", "south": "#E3F0E8"})
        self.assertEqual(len(set(palette.values())), 3)

    def test_user_pastel_palette_and_font_settings(self):
        assignments = {n.targets[0].id: n.value for tree in self.trees for n in tree.body
                       if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
        expected = {"TEXT": "#2F3A45", "BLUE_FILL": "#DCEAF7", "BLUE_STROKE": "#7AA6C2",
                    "GREEN_FILL": "#E3F0E8", "GREEN_STROKE": "#78A88A",
                    "ORANGE_FILL": "#F7E5D6", "ORANGE_STROKE": "#C6946F",
                    "PURPLE_FILL": "#ECE5F6", "PURPLE_STROKE": "#9A83B8",
                    "GRAY_FILL": "#F4F6F8", "WHITE": "#FFFFFF"}
        for key, value in expected.items():
            self.assertEqual(ast.literal_eval(assignments[key]), value)
        function = next(n for tree in self.trees for n in tree.body
                        if isinstance(n, ast.FunctionDef) and n.name == "apply_chart_style")
        settings = function.body[0].value.args[0]
        values = {k.value: v for k, v in zip(settings.keys, settings.values)}
        for key, value in {"font.family": "sans-serif", "font.size": 14,
                           "axes.titlesize": 20, "axes.labelsize": 15,
                           "font.sans-serif": ["Helvetica", "Arial", "Aptos", "DejaVu Sans"]}.items():
            self.assertEqual(ast.literal_eval(values[key]), value)

    def test_histograms_and_scatter_have_stroke(self):
        for cell in self.code:
            if "editable_figure" not in cell.metadata:
                continue
            for call in ast.walk(ast.parse(cell.source)):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute):
                    if call.func.attr in ("hist", "scatter"):
                        self.assertIn("edgecolor", {k.arg for k in call.keywords}, cell.metadata.editable_figure)

    def test_questions_cover_every_figure_and_have_answers(self):
        questions = self.notebook.metadata.eda_questions
        self.assertEqual(set(questions), {f"Q{i}" for i in range(1, 9)})
        for cell in self.code:
            if "editable_figure" in cell.metadata:
                self.assertIn(cell.metadata.eda_question, questions)
                self.assertIn(f"[{cell.metadata.eda_question}]", cell.source)
        answers = [c.metadata.eda_answer for c in self.code if "eda_answer" in c.metadata]
        self.assertEqual(set(answers), set(questions))
        self.assertEqual(len(answers), 8)

    def test_multifield_figures_have_explicit_grids(self):
        plots = {c.metadata.editable_figure: c.source for c in self.code
                 if "editable_figure" in c.metadata}
        for name in ("time_fields_grid", "key_distributions_grid"):
            self.assertIn("ncols=3", plots[name])
        for name in ("distance_time_by_route_len", "distance_time_by_soc_count",
                     "distance_time_by_route_scope", "distance_orders_time_relationships"):
            self.assertIn("ncols=2", plots[name])

    def test_region_figures_use_semantic_palette(self):
        plots = {c.metadata.editable_figure: c.source for c in self.code
                 if "editable_figure" in c.metadata}
        for name in ("scope_and_region_nodes", "encoded_coordinate_layout", "top_20_nodes",
                     "bottleneck_screening", "distance_orders_time_relationships", "region_od_matrix"):
            self.assertTrue("REGION_COLORS" in plots[name] or "REGION_STROKES" in plots[name], name)
        self.assertIn("SCOPE_COLORS", plots["distance_time_by_route_scope"])
        self.assertIn("start_region", plots["distance_orders_time_relationships"])

    def test_pastel_text_uses_contrasting_colors(self):
        heatmap = next(c for c in self.code if c.metadata.get("editable_figure") == "region_od_matrix")
        self.assertIn("REGION_STROKES[r]", heatmap.source)
        exporter = next(c for c in self.code if c.source.startswith("def export_table"))
        self.assertIn("('background-color', BLUE_FILL), ('color', TEXT)", exporter.source)
        style = next(c for c in self.code if c.source.startswith("TEXT ="))
        self.assertIn("ax.get_title(loc='left')", style.source)

    def test_reediting_a_figure_does_not_inflate_count(self):
        function = next(n for tree in self.trees for n in tree.body
                        if isinstance(n, ast.FunctionDef) and n.name == "export_figure")
        namespace = {"FIGURES_DIR": "unused", "FIGURE_ASSETS": {}, "save_and_show": lambda *args: None}
        exec(compile(ast.Module(body=[function], type_ignores=[]), "export-helper", "exec"), namespace)
        namespace["export_figure"](None, "my_chart")
        namespace["export_figure"](None, "my_chart", "revised")
        self.assertEqual(len(namespace["FIGURE_ASSETS"]), 1)
        self.assertEqual(namespace["FIGURE_ASSETS"]["my_chart"]["note"], "revised")

    def test_distribution_plot_inputs_are_rebound_in_their_own_cells(self):
        for name, column in [("geo_distance_distribution", "geo_distance_km"),
                             ("order_amount_distribution", "order_amount"),
                             ("total_time_distribution", "total_time_day")]:
            cell = next(c for c in self.code if c.metadata.get("editable_figure") == name)
            tree = ast.parse(cell.source)
            self.assertIsInstance(tree.body[0], ast.Assign)
            self.assertEqual(tree.body[0].targets[0].id, "values")
            self.assertIn(column, ast.unparse(tree.body[0]))


if __name__ == "__main__":
    unittest.main()
