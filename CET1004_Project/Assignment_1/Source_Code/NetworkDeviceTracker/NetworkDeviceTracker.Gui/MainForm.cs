using NetworkDeviceTracker.Models;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Services;
using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.Gui;

/// <summary>
/// The main window: a table of all devices (with search and a status summary), a panel to add a
/// device, a panel to change the selected device's status, and the recent activity log.
/// All rules are applied by the same DeviceManager the console program uses.
/// </summary>
public sealed class MainForm : Form
{
    private const int LogEntriesToShow = 15;

    private static readonly Color OnlineColour = Color.FromArgb(0x1E, 0x7B, 0x34);
    private static readonly Color OfflineColour = Color.FromArgb(0xB0, 0x1E, 0x1E);
    private static readonly Color MaintenanceColour = Color.FromArgb(0xB3, 0x6B, 0x00);

    private readonly DeviceManager _manager;
    private readonly string? _screenshotPath;

    private readonly TextBox _searchBox = new TextBox { Dock = DockStyle.Fill, PlaceholderText = "Part of a name or IP address" };
    private readonly DataGridView _deviceGrid = new DataGridView();
    private readonly Label _summaryLabel = new Label { AutoSize = true, Margin = new Padding(3, 8, 3, 3) };
    private readonly Label _newIdLabel = new Label { AutoSize = true, Font = new Font("Consolas", 11F, FontStyle.Bold) };
    private readonly TextBox _nameBox = new TextBox { Dock = DockStyle.Fill, PlaceholderText = "e.g. Router-01" };
    private readonly TextBox _ipBox = new TextBox { Dock = DockStyle.Fill, PlaceholderText = "e.g. 192.168.1.10" };
    private readonly Button _addButton = new Button { Text = "Add device", AutoSize = true };
    private readonly Label _selectedLabel = new Label { AutoSize = true, Text = "Select a device in the table." };
    private readonly ComboBox _statusBox = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Dock = DockStyle.Fill };
    private readonly Button _updateButton = new Button { Text = "Update status", AutoSize = true };
    private readonly ListBox _logList = new ListBox
    {
        Dock = DockStyle.Fill,
        Font = new Font("Consolas", 8.5F),
        IntegralHeight = false,
        HorizontalScrollbar = true,
    };
    private readonly Label _messageLabel = new Label { AutoSize = true, Margin = new Padding(3, 6, 3, 3) };
    private readonly ToolStripStatusLabel _folderLabel = new ToolStripStatusLabel();

    // The ID shown in the Add panel. As in the console program, it is generated before the user
    // types the name and IP address, and a new one is generated after each successful add.
    private string _pendingId = string.Empty;

    /// <summary>
    /// Creates the window.
    /// </summary>
    /// <param name="manager">The business logic shared with the console program.</param>
    /// <param name="dataDirectory">The folder holding devices.txt (shown in the status bar).</param>
    /// <param name="screenshotPath">If given, a picture of the window is saved here and the window closes.</param>
    public MainForm(DeviceManager manager, string dataDirectory, string? screenshotPath = null)
    {
        _manager = manager ?? throw new ArgumentNullException(nameof(manager));
        _screenshotPath = screenshotPath;

        Text = "Network Device Tracker";
        Font = new Font("Segoe UI", 9.75F);
        ClientSize = new Size(1180, 700);
        MinimumSize = new Size(980, 600);
        StartPosition = FormStartPosition.CenterScreen;

        _folderLabel.Text = "Data folder: " + dataDirectory;
        BuildLayout();

        _statusBox.Items.AddRange(new object[]
        {
            DeviceStatus.Online.ToDisplayText(),
            DeviceStatus.Offline.ToDisplayText(),
            DeviceStatus.Maintenance.ToDisplayText(),
        });
        _statusBox.SelectedIndex = 0;

        _searchBox.TextChanged += (_, _) => RunSafely(LoadDevices);
        _addButton.Click += (_, _) => RunSafely(AddDevice);
        _updateButton.Click += (_, _) => RunSafely(UpdateSelectedDevice);
        _deviceGrid.SelectionChanged += (_, _) => ShowSelectedDevice();
        _deviceGrid.CellFormatting += ColourStatusCell;
        AcceptButton = _addButton;
    }

    /// <inheritdoc />
    protected override void OnLoad(EventArgs e)
    {
        base.OnLoad(e);
        RunSafely(() =>
        {
            NewPendingId();
            RefreshAll();
        });
    }

    /// <inheritdoc />
    protected override void OnShown(EventArgs e)
    {
        base.OnShown(e);
        if (_screenshotPath is not null)
        {
            SaveScreenshotAndClose(_screenshotPath);
        }
    }

    // ------------------------------------------------------------------ layout

    private void BuildLayout()
    {
        var root = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 2, Padding = new Padding(10) };
        root.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 62F));
        root.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 38F));
        root.RowStyles.Add(new RowStyle(SizeType.Percent, 100F));
        root.RowStyles.Add(new RowStyle(SizeType.AutoSize));

        root.Controls.Add(BuildDevicesPanel(), 0, 0);
        root.Controls.Add(BuildSidePanel(), 1, 0);
        root.Controls.Add(_messageLabel, 0, 1);
        root.SetColumnSpan(_messageLabel, 2);

        var statusStrip = new StatusStrip();
        statusStrip.Items.Add(_folderLabel);

        Controls.Add(root);
        Controls.Add(statusStrip);
    }

    private Control BuildDevicesPanel()
    {
        var group = new GroupBox { Text = "Devices (sorted by IP address)", Dock = DockStyle.Fill, Padding = new Padding(8) };
        var layout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 3, RowCount = 3 };
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100F));
        layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));

        var clearButton = new Button { Text = "Clear", AutoSize = true };
        clearButton.Click += (_, _) => _searchBox.Clear();

        layout.Controls.Add(new Label { Text = "Search:", AutoSize = true, Anchor = AnchorStyles.Left }, 0, 0);
        layout.Controls.Add(_searchBox, 1, 0);
        layout.Controls.Add(clearButton, 2, 0);

        ConfigureGrid();
        layout.Controls.Add(_deviceGrid, 0, 1);
        layout.SetColumnSpan(_deviceGrid, 3);
        layout.Controls.Add(_summaryLabel, 0, 2);
        layout.SetColumnSpan(_summaryLabel, 3);

        group.Controls.Add(layout);
        return group;
    }

    private void ConfigureGrid()
    {
        _deviceGrid.Dock = DockStyle.Fill;
        _deviceGrid.ReadOnly = true;
        _deviceGrid.AllowUserToAddRows = false;
        _deviceGrid.AllowUserToDeleteRows = false;
        _deviceGrid.AllowUserToResizeRows = false;
        _deviceGrid.RowHeadersVisible = false;
        _deviceGrid.MultiSelect = false;
        _deviceGrid.SelectionMode = DataGridViewSelectionMode.FullRowSelect;
        _deviceGrid.AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill;
        _deviceGrid.BackgroundColor = SystemColors.Window;
        _deviceGrid.Columns.Add("Id", "ID");
        _deviceGrid.Columns.Add("Name", "Name");
        _deviceGrid.Columns.Add("Ip", "IP Address");
        _deviceGrid.Columns.Add("Status", "Status");
        _deviceGrid.Columns["Id"]!.FillWeight = 22;
        _deviceGrid.Columns["Name"]!.FillWeight = 40;
        _deviceGrid.Columns["Ip"]!.FillWeight = 24;
        _deviceGrid.Columns["Status"]!.FillWeight = 22;
        foreach (DataGridViewColumn column in _deviceGrid.Columns)
        {
            // The order is fixed by the program (numeric IP order), so column-header sorting is off.
            column.SortMode = DataGridViewColumnSortMode.NotSortable;
        }
    }

    private Control BuildSidePanel()
    {
        var side = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, RowCount = 3 };
        // Fixed heights keep the two panels inside the column; the log takes the remaining space.
        side.RowStyles.Add(new RowStyle(SizeType.Absolute, 205F));
        side.RowStyles.Add(new RowStyle(SizeType.Absolute, 150F));
        side.RowStyles.Add(new RowStyle(SizeType.Percent, 100F));

        // Add a new device
        var addGroup = new GroupBox { Text = "1  Add a new device", Dock = DockStyle.Fill, Padding = new Padding(8) };
        var addLayout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2 };
        addLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        addLayout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
        addLayout.Controls.Add(new Label { Text = "New device ID:", AutoSize = true, Anchor = AnchorStyles.Left }, 0, 0);
        addLayout.Controls.Add(_newIdLabel, 1, 0);
        addLayout.Controls.Add(new Label { Text = "Device name:", AutoSize = true, Anchor = AnchorStyles.Left }, 0, 1);
        addLayout.Controls.Add(_nameBox, 1, 1);
        addLayout.Controls.Add(new Label { Text = "IP address:", AutoSize = true, Anchor = AnchorStyles.Left }, 0, 2);
        addLayout.Controls.Add(_ipBox, 1, 2);
        addLayout.Controls.Add(new Label
        {
            Text = "New devices start as online.",
            AutoSize = true,
            ForeColor = SystemColors.GrayText,
        }, 1, 3);
        addLayout.Controls.Add(_addButton, 1, 4);
        addGroup.Controls.Add(addLayout);

        // Update the selected device's status
        var updateGroup = new GroupBox { Text = "2  Update the selected device's status", Dock = DockStyle.Fill, Padding = new Padding(8) };
        var updateLayout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2 };
        updateLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        updateLayout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
        updateLayout.Controls.Add(_selectedLabel, 0, 0);
        updateLayout.SetColumnSpan(_selectedLabel, 2);
        updateLayout.Controls.Add(new Label { Text = "New status:", AutoSize = true, Anchor = AnchorStyles.Left }, 0, 1);
        updateLayout.Controls.Add(_statusBox, 1, 1);
        updateLayout.Controls.Add(_updateButton, 1, 2);
        updateGroup.Controls.Add(updateLayout);

        // Activity log
        var logGroup = new GroupBox { Text = $"Activity log (last {LogEntriesToShow} changes)", Dock = DockStyle.Fill, Padding = new Padding(8) };
        logGroup.Controls.Add(_logList);

        side.Controls.Add(addGroup, 0, 0);
        side.Controls.Add(updateGroup, 0, 1);
        side.Controls.Add(logGroup, 0, 2);
        return side;
    }

    // ------------------------------------------------------------------ data

    private void RefreshAll()
    {
        LoadDevices();
        LoadActivityLog();
    }

    /// <summary>Fills the table from devices.txt (all devices, or only those matching the search text).</summary>
    private void LoadDevices()
    {
        string? selectedId = SelectedDeviceId();
        string search = _searchBox.Text.Trim();
        IReadOnlyList<Device> allDevices = _manager.GetAllDevices();
        IReadOnlyList<Device> shown = search.Length == 0 ? allDevices : _manager.SearchDevices(search);

        _deviceGrid.Rows.Clear();
        foreach (Device device in shown)
        {
            _deviceGrid.Rows.Add(device.Id, device.Name, device.IpAddress.ToString(), device.Status.ToDisplayText());
        }

        string summary = new StatusSummary(allDevices).ToDisplayText();
        _summaryLabel.Text = search.Length == 0 ? summary : $"Showing {shown.Count} of {allDevices.Count} devices.   {summary}";

        if (_manager.LastSkippedRecordCount > 0)
        {
            ShowMessage($"{_manager.LastSkippedRecordCount} line(s) in devices.txt could not be read and were ignored. " +
                "They will be moved to devices_rejected.txt the next time the file is saved.", MessageKind.Warning);
        }

        SelectDevice(selectedId);
    }

    private void LoadActivityLog()
    {
        _logList.Items.Clear();
        foreach (string entry in _manager.GetRecentActivity(LogEntriesToShow))
        {
            _logList.Items.Add(entry);
        }

        if (_logList.Items.Count == 0)
        {
            _logList.Items.Add("The activity log is empty.");
        }
    }

    private void NewPendingId()
    {
        _pendingId = _manager.GenerateNewDeviceId();
        _newIdLabel.Text = _pendingId;
    }

    // ------------------------------------------------------------------ actions

    /// <summary>
    /// Validates the name and IP address (the same rules as the console program) and adds the device.
    /// </summary>
    private void AddDevice()
    {
        string name = _nameBox.Text.Trim();
        if (!InputValidator.IsValidDeviceName(name, out string nameError))
        {
            ShowMessage(nameError, MessageKind.Error);
            _nameBox.Focus();
            return;
        }

        if (!Ipv4Address.TryParse(_ipBox.Text, out Ipv4Address? address, out string ipError) || address is null)
        {
            ShowMessage(ipError, MessageKind.Error);
            _ipBox.Focus();
            return;
        }

        if (_manager.IsIpAddressInUse(address, out Device? owner) && owner is not null)
        {
            ShowMessage(DeviceManager.DescribeIpConflict(address, owner) + " Please enter a different address.", MessageKind.Error);
            _ipBox.Focus();
            return;
        }

        OperationResult result = _manager.AddDevice(_pendingId, name, address.ToString());
        if (!result.Success)
        {
            ShowMessage(result.Message, MessageKind.Error);
            return;
        }

        ShowMessage(result.Message, MessageKind.Success);
        string addedId = _pendingId;
        _nameBox.Clear();
        _ipBox.Clear();
        _searchBox.Clear();
        NewPendingId();
        RefreshAll();
        SelectDevice(addedId);
        _nameBox.Focus();
    }

    /// <summary>Changes the status of the device selected in the table and writes it back to devices.txt.</summary>
    private void UpdateSelectedDevice()
    {
        string? id = SelectedDeviceId();
        if (id is null)
        {
            ShowMessage("Select a device in the table first.", MessageKind.Warning);
            return;
        }

        if (!InputValidator.TryParseStatusChoice((_statusBox.SelectedIndex + 1).ToString(), out DeviceStatus status))
        {
            ShowMessage("Choose a status.", MessageKind.Warning);
            return;
        }

        OperationResult result = _manager.UpdateDeviceStatus(id, status);
        ShowMessage(result.Message, result.Success ? MessageKind.Success : MessageKind.Warning);
        RefreshAll();
        SelectDevice(id);
    }

    // ------------------------------------------------------------------ helpers

    private string? SelectedDeviceId()
    {
        return _deviceGrid.SelectedRows.Count == 0 ? null : _deviceGrid.SelectedRows[0].Cells["Id"].Value as string;
    }

    private void SelectDevice(string? id)
    {
        _deviceGrid.ClearSelection();
        if (id is null)
        {
            ShowSelectedDevice();
            return;
        }

        foreach (DataGridViewRow row in _deviceGrid.Rows)
        {
            if (row.Cells["Id"].Value as string == id)
            {
                // Moving the current cell selects the row as a mouse click does. If the current cell was
                // already on this row, that alone changes nothing after ClearSelection, so the row is
                // also marked as selected explicitly.
                _deviceGrid.CurrentCell = row.Cells[0];
                row.Selected = true;
                break;
            }
        }

        ShowSelectedDevice();
    }

    private void ShowSelectedDevice()
    {
        if (_deviceGrid.SelectedRows.Count == 0)
        {
            _selectedLabel.Text = "Select a device in the table.";
            _updateButton.Enabled = false;
            return;
        }

        DataGridViewRow row = _deviceGrid.SelectedRows[0];
        string statusText = row.Cells["Status"].Value as string ?? string.Empty;
        _selectedLabel.Text = $"Selected: {row.Cells["Id"].Value} {row.Cells["Name"].Value} ({row.Cells["Ip"].Value}) - {statusText}";
        _updateButton.Enabled = true;
        if (DeviceStatusExtensions.TryParseStoredText(statusText, out DeviceStatus current))
        {
            _statusBox.SelectedIndex = (int)current;
        }
    }

    private void ColourStatusCell(object? sender, DataGridViewCellFormattingEventArgs e)
    {
        if (e.ColumnIndex != _deviceGrid.Columns["Status"]!.Index || e.Value is not string text || e.CellStyle is null)
        {
            return;
        }

        if (DeviceStatusExtensions.TryParseStoredText(text, out DeviceStatus status))
        {
            e.CellStyle.ForeColor = status switch
            {
                DeviceStatus.Online => OnlineColour,
                DeviceStatus.Offline => OfflineColour,
                _ => MaintenanceColour,
            };
            e.CellStyle.Font = new Font(_deviceGrid.Font, FontStyle.Bold);
        }
    }

    private enum MessageKind
    {
        Success,
        Warning,
        Error,
    }

    /// <summary>Shows a message under the panels, marked [OK], [!] or [X] like the console program.</summary>
    private void ShowMessage(string message, MessageKind kind)
    {
        (string prefix, Color colour) = kind switch
        {
            MessageKind.Success => ("[OK] ", OnlineColour),
            MessageKind.Warning => ("[!] ", MaintenanceColour),
            _ => ("[X] ", OfflineColour),
        };
        _messageLabel.Text = prefix + message;
        _messageLabel.ForeColor = colour;
    }

    /// <summary>
    /// Runs an action and reports file errors in a message box instead of closing the window.
    /// </summary>
    private void RunSafely(Action action)
    {
        try
        {
            action();
        }
        catch (DataStoreException ex)
        {
            ShowMessage(ex.Message, MessageKind.Error);
            MessageBox.Show(this, ex.Message + "\n\nThe operation was not completed. Please check the data file and try again.",
                "File error", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        catch (Exception ex)
        {
            ShowMessage("An unexpected error occurred: " + ex.Message, MessageKind.Error);
        }
    }

    private void SaveScreenshotAndClose(string path)
    {
        string? folder = Path.GetDirectoryName(path);
        if (!string.IsNullOrEmpty(folder))
        {
            Directory.CreateDirectory(folder);
        }

        using var bitmap = new Bitmap(Width, Height);
        DrawToBitmap(bitmap, new Rectangle(0, 0, Width, Height));
        bitmap.Save(path, System.Drawing.Imaging.ImageFormat.Png);
        Close();
    }
}
