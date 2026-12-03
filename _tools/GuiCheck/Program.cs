// Throwaway check (not part of the project): drives the real MainForm with simulated typing and clicks.
using System.Reflection;
using NetworkDeviceTracker.Gui;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Services;

internal static class Check
{
    static int failures;

    static T Field<T>(Form form, string name) =>
        (T)typeof(MainForm).GetField(name, BindingFlags.NonPublic | BindingFlags.Instance)!.GetValue(form)!;

    static void Expect(bool ok, string what, string detail)
    {
        if (!ok) failures++;
        Console.WriteLine($"{(ok ? "PASS" : "FAIL")}  {what}  ->  {detail}");
    }

    [STAThread]
    static int Main(string[] args)
    {
        string data = Path.Combine(Path.GetTempPath(), "gui_check_" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(data);
        File.Copy(args[0], Path.Combine(data, "devices.txt"));
        var manager = new DeviceManager(new TextFileDeviceRepository(Path.Combine(data, "devices.txt")),
            new DeviceIdGenerator(new Random()), new ActivityLog(Path.Combine(data, "activity_log.txt")));
        var form = new MainForm(manager, data) { StartPosition = FormStartPosition.Manual, Location = new Point(-3000, -3000) };
        form.Show();
        Application.DoEvents();

        var grid = Field<DataGridView>(form, "_deviceGrid");
        var name = Field<TextBox>(form, "_nameBox");
        var ip = Field<TextBox>(form, "_ipBox");
        var add = Field<Button>(form, "_addButton");
        var status = Field<ComboBox>(form, "_statusBox");
        var update = Field<Button>(form, "_updateButton");
        var message = Field<Label>(form, "_messageLabel");
        var search = Field<TextBox>(form, "_searchBox");
        var log = Field<ListBox>(form, "_logList");
        var newId = Field<Label>(form, "_newIdLabel");
        var summary = Field<Label>(form, "_summaryLabel");

        Expect(grid.Rows.Count == 5, "Load: 5 devices shown", $"{grid.Rows.Count} rows");
        Expect(newId.Text.Length == 8 && newId.Text.All(char.IsAsciiDigit), "Load: 8-digit ID generated", newId.Text);

        name.Text = "Bad|Name"; ip.Text = "192.168.1.60"; add.PerformClick();
        Expect(message.Text.Contains("contains '|'"), "Add: invalid name rejected", message.Text);
        name.Text = "Lab-PC-01"; ip.Text = "192.168.1.300"; add.PerformClick();
        Expect(message.Text.Contains("larger than 255"), "Add: invalid IP rejected", message.Text);
        ip.Text = "192.168.1.1"; add.PerformClick();
        Expect(message.Text.Contains("already used by device 48213907 (Router-01)"), "Add: duplicate IP rejected", message.Text);
        string pending = newId.Text;
        ip.Text = "192.168.1.60"; add.PerformClick();
        string file = File.ReadAllText(Path.Combine(data, "devices.txt"));
        Expect(message.Text.StartsWith("[OK]") && file.Contains($"{pending}|Lab-PC-01|192.168.1.60|online"),
            "Add: valid device saved as online", message.Text);
        Expect(grid.Rows.Count == 6 && newId.Text != pending, "Add: table refreshed, new ID generated", $"{grid.Rows.Count} rows, next ID {newId.Text}");

        Expect(grid.SelectedRows.Count == 1 && (string)grid.SelectedRows[0].Cells["Id"].Value! == pending,
            "Add: new device is selected in the table", grid.SelectedRows.Count == 1 ? (string)grid.SelectedRows[0].Cells["Id"].Value! : "none");
        // Simulate the user clicking the Core-Switch-01 row.
        foreach (DataGridViewRow row in grid.Rows) { if ((string)row.Cells["Id"].Value! == "73950264") grid.CurrentCell = row.Cells[1]; }
        Application.DoEvents();
        status.SelectedIndex = 2; update.PerformClick();
        string[] lines = File.ReadAllLines(Path.Combine(data, "devices.txt"));
        Expect(message.Text.Contains("status changed: online -> maintenance") && lines[2] == "73950264|Core-Switch-01|192.168.1.2|maintenance",
            "Update: status written back in place (line 3)", message.Text);
        Application.DoEvents();
        update.PerformClick();
        Expect(message.Text.Contains("No change was made"), "Update: same status reports no change", message.Text);

        Expect(log.Items.Count == 2 && log.Items[0]!.ToString()!.Contains("| ADD") && log.Items[1]!.ToString()!.Contains("| UPDATE"),
            "Activity log: ADD and UPDATE shown", $"{log.Items.Count} entries");
        Expect(summary.Text.Contains("Total: 6"), "Summary updated", summary.Text);

        search.Text = "router";
        Application.DoEvents();
        Expect(grid.Rows.Count == 1 && summary.Text.StartsWith("Showing 1 of 6"), "Search: filters the table", summary.Text);
        search.Text = "";

        // Cross-check with the console program's data layer: a fresh manager sees the same data.
        var fresh = new DeviceManager(new TextFileDeviceRepository(Path.Combine(data, "devices.txt")), new DeviceIdGenerator(new Random()));
        Expect(fresh.FindById(pending)?.Name == "Lab-PC-01", "Data shared with console program", "re-read from devices.txt");

        using (var bmp = new Bitmap(form.Width, form.Height)) { form.DrawToBitmap(bmp, new Rectangle(0, 0, form.Width, form.Height)); bmp.Save(args[1]); }
        form.Close();
        Console.WriteLine(failures == 0 ? "ALL GUI CHECKS PASSED" : $"{failures} GUI CHECK(S) FAILED");
        return failures;
    }
}
