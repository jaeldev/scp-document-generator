# Copyright (C) 2027 jaeldev
# SPDX-License-Identifier: GPL-3.0-only

# AI DISCLAIMER:
# I used AI for gui.py

import os
import subprocess
import sys
import threading
from pathlib import Path

import wx
import wx.adv

CLI_SCRIPT = Path(__file__).resolve().parent / "main.py"


class MainFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="SCP Document Generator", size=(600, 620))
        panel = wx.Panel(self)

        grid = wx.FlexGridSizer(cols=2, vgap=8, hgap=8)
        grid.AddGrowableCol(1)

        self.item = wx.TextCtrl(panel)
        self.objectClass = wx.ComboBox(panel, choices=["Safe", "Euclid", "Keter"])
        self.clearance = wx.SpinCtrl(panel, min=0, max=6, initial=1)
        self.containment = wx.TextCtrl(panel, style=wx.TE_MULTILINE)
        self.description = wx.TextCtrl(panel, style=wx.TE_MULTILINE)
        self.photo = wx.FilePickerCtrl(
            panel,
            wildcard="Images|*.png;*.jpg;*.jpeg;*.bmp|All files|*",
            style=wx.FLP_OPEN | wx.FLP_FILE_MUST_EXIST | wx.FLP_USE_TEXTCTRL,
        )
        self.output = wx.FilePickerCtrl(
            panel,
            wildcard="Word document (*.docx)|*.docx",
            style=wx.FLP_SAVE | wx.FLP_OVERWRITE_PROMPT | wx.FLP_USE_TEXTCTRL,
        )
        self.output.SetPath(str(Path.cwd() / "output.docx"))

        rows = [
            ("Item", self.item, False),
            ("Object class", self.objectClass, False),
            ("Clearance level", self.clearance, False),
            ("Containment procedures", self.containment, True),
            ("Description", self.description, True),
            ("Photo (optional)", self.photo, False),
            ("Output file", self.output, False),
        ]
        for index, (text, widget, grows) in enumerate(rows):
            grid.Add(wx.StaticText(panel, label=text), 0, wx.ALIGN_CENTER_VERTICAL)
            grid.Add(widget, 1, wx.EXPAND)
            if grows:
                grid.AddGrowableRow(index)

        self.button = wx.Button(panel, label="Generate")
        self.button.Bind(wx.EVT_BUTTON, self.onGenerate)

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(grid, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(self.button, 0, wx.ALIGN_RIGHT | wx.RIGHT | wx.BOTTOM, 10)
        panel.SetSizer(sizer)

        self.CreateStatusBar()

    def onGenerate(self, event):
        required = [
            self.item.GetValue(),
            self.objectClass.GetValue(),
            self.containment.GetValue(),
            self.description.GetValue(),
            self.output.GetPath(),
        ]
        if not all(value.strip() for value in required):
            wx.MessageBox("Fill in all required fields.", "Missing input",
                          wx.OK | wx.ICON_WARNING)
            return

        output = Path(self.output.GetPath()).resolve()
        if output.suffix.lower() != ".docx":
            output = output.with_name(output.name + ".docx")

        command = [
            sys.executable, str(CLI_SCRIPT),
            f"--item={self.item.GetValue()}",
            f"--object-class={self.objectClass.GetValue()}",
            f"--clearance={self.clearance.GetValue()}",
            f"--containment={self.containment.GetValue()}",
            f"--description={self.description.GetValue()}",
            f"--output={output}",
        ]
        if self.photo.GetPath():
            command.append(f"--photo={Path(self.photo.GetPath()).resolve()}")

        self.button.Disable()
        self.SetStatusText("Generating...")
        threading.Thread(target=self.runCli, args=(command, output),
                         daemon=True).start()

    def runCli(self, command, output):
        # Runs in background thread so do not touch widgets here
        try:
            result = subprocess.run(
                command,
                cwd=CLI_SCRIPT.parent,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
            error = None
            if result.returncode != 0:
                error = result.stderr or f"Exit code {result.returncode}"
        except OSError as e:
            error = str(e)

        wx.CallAfter(self.onFinished, error, output)

    def onFinished(self, error, output):
        self.button.Enable()
        if error:
            self.SetStatusText("Failed")
            wx.MessageBox(error, "Error", wx.OK | wx.ICON_ERROR)
        else:
            self.SetStatusText(f"Saved {output}")


if __name__ == "__main__":
    app = wx.App()
    MainFrame().Show()
    app.MainLoop()
