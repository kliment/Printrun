"""Settings must keep their command values when wx displays translations."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch


class LocalizedChoicesTest(unittest.TestCase):
    def setUp(self):
        # The unit test job has no wxPython or display.
        wx = Mock(NOT_FOUND=-1)
        widgets = SimpleNamespace(get_space=lambda key: 16)
        with patch.dict(sys.modules, {"wx": wx, "printrun.gui.widgets": widgets}):
            from printrun.settings import ComboSetting, Settings

        self.settings = Settings.__new__(Settings)
        self.settings._settings = []
        self.setting = ComboSetting("mainviz", "3D",
                                    {"2D": "2D", "3D": "3D", "None": "Keine"})
        self.settings._add(self.setting)
        self.choice = wx.Choice.return_value
        self.choice.GetBestSize.return_value.width = 100
        self.choice.SetSelection.side_effect = lambda i: setattr(self.choice, "Selection", i)
        self.setting.get_specific_widget(None)
        self.labels = wx.Choice.call_args.kwargs["choices"]

    def test_select_translated_label(self):
        self.assertEqual(self.labels[self.choice.Selection], "3D")
        self.choice.SetSelection(self.labels.index("Keine"))
        self.setting.update()
        self.assertEqual(self.settings.mainviz, "None")

    def test_load_canonical_or_legacy_value(self):
        for value in ("None", "Keine"):
            with self.subTest(value=value):
                self.settings._set("mainviz", "2D")
                self.assertEqual(self.settings._set("mainviz", value), "None")
                self.assertEqual(self.settings.mainviz, "None")
                self.assertEqual(self.labels[self.choice.Selection], "Keine")

    def test_unknown_legacy_label_is_not_overwritten_on_open(self):
        self.settings._set("mainviz", "Aucune")
        self.assertEqual(self.choice.Selection, -1)
        self.setting.update()
        self.assertEqual(self.settings.mainviz, "Aucune")
