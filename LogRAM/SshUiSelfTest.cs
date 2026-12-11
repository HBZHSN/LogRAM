using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Input;
using System.Windows.Media.Imaging;
using System.Windows.Threading;

namespace LogRAM;

internal static class SshUiSelfTest
{
    internal static async Task<int> RunAsync(string outputPath)
    {
        Directory.CreateDirectory(outputPath);
        var path = Path.Combine(outputPath, "sample.log");
        var padding = new string('p', 9500);
        await File.WriteAllTextAsync(path, "INFO first\nERROR first\nINFO middle\n中文错误\nERROR last\n"
            + string.Concat(Enumerable.Range(1, 2300).Select(index =>
                $"PAGE {index:D4}{(index is 10 or 1500 or 2299 ? " ALPHA" : "")}{(index == 2299 ? " TAIL_ONLY" : "")} {padding}\n")));
        await File.WriteAllTextAsync(Path.Combine(outputPath, "sample-other.log"), "INFO other\n");
        MainWindow? window = null;
        SshOpenDialog? dialog = null;
        try
        {
            window = new MainWindow(persistSettings: false) { Left = -20000, Top = -20000, ShowInTaskbar = false, ShowActivated = false, Width = 1100, Height = 700 };
            window.Show();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBlock>(window, "MemoryStatusTextBlock").ToolTip?.ToString() == Loc.S.LocalMemoryTip, "local process memory is shown before opening a file");
            var memoryLabel = Get<TextBlock>(window, "MemoryStatusTextBlock");
            var root = (FrameworkElement)window.Content;
            Check(Math.Abs(memoryLabel.TranslatePoint(new Point(memoryLabel.ActualWidth / 2, 0), root).X - root.ActualWidth / 2) <= 1, "local memory display is centered in the window");
            using var session = await StartWorkerAsync();
            var remote = new SshLogDocument(new SshTarget(SshConfig.DefaultPath, "test", path), session);
            await remote.OpenAsync(LogTextEncoding.Utf8, default);
            await (Task)Call(window, "OpenOrSelectTabAsync", remote.FilePath, remote)!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "LogContentBox").Text.Contains("INFO first"), "remote page rendered");
            await CheckScrollCopyAsync(window, remote);
            await (Task)Call(window, "RefreshRemoteMemoryStatusAsync")!;
            Call(window, "UpdateMemoryStatus");
            Check(remote.MemoryStatus is { ProcessBytes: > 0, AvailableBytes: >= 0 }, "remote memory values are measured");
            var expectedMemory = Loc.S.MemoryActive((string)Call(window, "FormatBytes", remote.MemoryStatus!.AvailableBytes)!, (string)Call(window, "FormatBytes", remote.MemoryUsage)!);
            Check(Get<TextBlock>(window, "MemoryStatusTextBlock").Text == expectedMemory, "footer uses the selected remote host and worker rather than local memory");
            // 本机 Python 工作进程冒充 Native 回退后的文档（请求 Native，实际 Python）。
            Check(Get<TextBlock>(window, "SshBackendStatusTextBlock").Text == Loc.S.SshBackendStatus(SshBackend.Python, fellBack: true, remote.WorkerVersion) &&
                remote.WorkerVersion == SshSession.ExpectedWorkerVersion,
                "footer shows the actual SSH backend, Native fallback and remote worker version");
            Get<TextBox>(window, "SearchTextBox").Text = "error";
            await (Task)Call(window, "StartSearchAsync")!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "SearchContentBox").Text.Contains("ERROR last"), "remote search results rendered");
            Check(Get<TextBlock>(window, "SearchResultStatusTextBlock").ToolTip?.ToString()?.Contains("10 MiB") == true, "remote result limit is visible");
            var firstPage = (Task)Call(window, "LoadPageByLineNumberAsync", 1L, true, false)!;
            var lastPage = (Task)Call(window, "LoadPageByLineNumberAsync", 4L, true, false)!;
            await Task.WhenAll(firstPage, lastPage);
            Check(Get<TextBox>(window, "LogContentBox").Text.StartsWith("中文错误"), "rapid paging discards stale replies");
            Snapshot(window, Path.Combine(outputPath, "ssh-client.png"));

            window.Width = 820;
            window.UpdateLayout();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<Button>(window, "SshButton").IsEnabled, "SSH control remains enabled at minimum width");
            Check(Math.Abs(memoryLabel.TranslatePoint(new Point(memoryLabel.ActualWidth / 2, 0), root).X - root.ActualWidth / 2) <= 1, "remote memory uses the same centered display at minimum width");
            Snapshot(window, Path.Combine(outputPath, "ssh-client-narrow.png"));

            Call(window, "SettingsButton_Click", Get<Button>(window, "SettingsButton"), new RoutedEventArgs());
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            var settingsPopup = Get<Popup>(window, "SettingsPopup");
            var backend = Get<ComboBox>(window, "SshBackendComboBox");
            Check(backend.IsVisible && backend.Items.Count == 2 && backend.SelectedItem is SshBackend.Native,
                "SSH settings expose Native and Python with Native selected by default");
            backend.SelectedItem = SshBackend.Python;
            Check(Get<AppSettings>(window, "_settings").SshBackend == SshBackend.Python, "SSH backend selection updates settings");
            SnapshotElement((FrameworkElement)settingsPopup.Child, Path.Combine(outputPath, "ssh-settings.png"));
            settingsPopup.IsOpen = false;

            var sshResults = Get<RangeObservableCollection<LogSearchResult>>(window, "_searchResults");
            Get<TextBox>(window, "SearchTextBox").Text = "in(page);notin(skip)";
            await (Task)Call(window, "StartSearchAsync")!;
            var firstBatch = sshResults.Count;
            Check(firstBatch > 1000 && firstBatch < 2300 && remote.MatchCount == 2300 && remote.HasMoreSearchResults,
                "SSH search initially renders one 10 MiB batch");
            Get<TextBox>(window, "SearchTextBox").Text = "different unsubmitted query";
            var searchTrackHeight = Get<FrameworkElement>(window, "SearchScrollTrack").ActualHeight;
            Call(window, "SetSearchScrollFromThumbTop", searchTrackHeight);
            // 拖到底部后滑块应按总数停在底部，而不是停在首批末尾待续传后回弹。
            var thumbAtDrag = Get<FrameworkElement>(window, "SearchScrollThumb");
            var thumbTransformAtDrag = Get<System.Windows.Media.TranslateTransform>(window, "SearchScrollThumbTransform");
            Check(Get<long?>(window, "_pendingSearchTopIndex") == 2300L - Get<int>(window, "_searchPageLineCount") &&
                  Math.Abs(thumbTransformAtDrag.Y + thumbAtDrag.Height - searchTrackHeight) <= 1,
                "search scrollbar spans all remote matches and stays at the bottom while loading");
            await WaitUntilAsync(() => sshResults.Count == 2300 && !Get<bool>(window, "_isSearching"));
            var thumbAtEnd = Get<FrameworkElement>(window, "SearchScrollThumb");
            var thumbTransformAtEnd = Get<System.Windows.Media.TranslateTransform>(window, "SearchScrollThumbTransform");
            Check(sshResults.Select(item => item.LineNumber).SequenceEqual(Enumerable.Range(6, 2300).Select(line => (long)line)) &&
                  Get<TextBox>(window, "SearchContentBox").Text.Contains("PAGE 2300") && !remote.HasMoreSearchResults &&
                  Get<int>(window, "_searchTopIndex") == 2300 - Get<int>(window, "_searchPageLineCount") &&
                  Math.Abs(thumbTransformAtEnd.Y + thumbAtEnd.Height - searchTrackHeight) <= 1,
                  "dragging the search scrollbar to the bottom loads successive batches and shows the last results");

            // 滚轮一次滚动 1500 行：只续传到该目标可达为止，第二次滚轮再到最后一页。
            Get<TextBox>(window, "SearchTextBox").Text = "in(page);notin(skip)";
            await (Task)Call(window, "StartSearchAsync")!;
            Check(sshResults.Count == firstBatch && remote.HasMoreSearchResults,
                "fresh SSH search for wheel scrolling starts at the first batch");
            var wheel = new MouseWheelEventArgs(Mouse.PrimaryDevice, Environment.TickCount, -60000) { RoutedEvent = Mouse.PreviewMouseWheelEvent };
            Get<Grid>(window, "SearchGrid").RaiseEvent(wheel);
            await WaitUntilAsync(() => Get<int>(window, "_searchTopIndex") == 1500 && !Get<bool>(window, "_isSearching"));
            Check(sshResults.Count > firstBatch && sshResults.Count < 2300 && remote.HasMoreSearchResults &&
                  Get<TextBox>(window, "SearchContentBox").Text.StartsWith("PAGE 1501"),
                  "wheel scrolling loads batches only until the requested position is reachable");
            Get<Grid>(window, "SearchGrid").RaiseEvent(new MouseWheelEventArgs(Mouse.PrimaryDevice, Environment.TickCount, -60000) { RoutedEvent = Mouse.PreviewMouseWheelEvent });
            await WaitUntilAsync(() => sshResults.Count == 2300 && !Get<bool>(window, "_isSearching"));
            Check(Get<TextBox>(window, "SearchContentBox").Text.Contains("PAGE 2300") && !remote.HasMoreSearchResults,
                  "a second wheel scroll reaches the last search page");

            // Secondary search "All" on partially loaded SSH results: must load all remaining batches before filtering.
            Get<TextBox>(window, "SearchTextBox").Text = "in(page);notin(skip)";
            await (Task)Call(window, "StartSearchAsync")!;
            Check(sshResults.Count == firstBatch && remote.HasMoreSearchResults, "fresh SSH search starts at first 10 MiB batch");
            window.OpenResultFindBar();
            Get<TextBox>(window, "ResultFindTextBox").Text = "TAIL_ONLY";
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBlock>(window, "ResultFindCountTextBlock").Text == Loc.S.ResultFindNoMatches &&
                  Get<Button>(window, "ResultFindAllButton").IsEnabled,
                  "All button stays enabled on partially loaded SSH results even with 0 matches in loaded batch");
            await window.CommitSecondarySearchAllAsync();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(sshResults.Count == 2300 && !remote.HasMoreSearchResults &&
                  Get<TextBlock>(window, "ResultFindCountTextBlock").Text == "1/1" &&
                  Get<TextBox>(window, "SideLineNumberBox").Text == "2304",
                  "clicking All with 0 loaded matches fetches all remote batches and finds match in last batch");

            // Also verify secondary search "All" merges matches across batch 1, batch 2, and batch 3.
            Get<TextBox>(window, "SearchTextBox").Text = "in(page);notin(skip)";
            await (Task)Call(window, "StartSearchAsync")!;
            Check(sshResults.Count == firstBatch && remote.HasMoreSearchResults, "second SSH search resets to first batch");
            Get<TextBox>(window, "ResultFindTextBox").Text = "ALPHA";
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBlock>(window, "ResultFindCountTextBlock").Text == "1/1", "only batch-1 ALPHA is initially visible");
            await window.CommitSecondarySearchAllAsync();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(sshResults.Count == 2300 && !remote.HasMoreSearchResults &&
                  Get<TextBlock>(window, "ResultFindCountTextBlock").Text == "1/3" &&
                  Get<TextBox>(window, "SideLineNumberBox").Text == "15\n1505\n2304",
                  "clicking All fetches all remote batches and includes matches from every batch");
            Call(window, "SetSearchTopIndex", 0L, false);
            await CheckResultCopyAsync(window, remote, "SearchContentBox", "SearchGrid", "PAGE 0001");
            Get<TextBox>(window, "ResultFindTextBox").Text = "PAGE 1";
            await window.CommitSecondarySearchAllAsync();
            await CheckResultCopyAsync(window, remote, "SideContentBox", "SideResultsGrid", "PAGE 1000");
            window.CloseResultFindBar();

            // Verify Requirement 1 (TextBox leading whitespace fix), Requirement 2 (case-insensitive advanced search),
            // Requirement 3 (line-number pinning to right pane), and Requirement 4 (Ctrl+F in-results find + All + tab switching).
            window.Width = 1100;
            window.UpdateLayout();
            var localLogPath = Path.Combine(outputPath, "advanced-pin-find.log");
            await File.WriteAllTextAsync(localLogPath,
                "INFO 100 service started\n" +
                "ERROR 404 resource missing\n" +
                "WARN 200 ok retry\n" +
                "error 404 gateway timeout\n" +
                "INFO 500 downstream failed\n" +
                "中文错误 404 委托失败\n");
            await (Task)Call(window, "OpenOrSelectTabAsync", localLogPath, null!)!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);

            // Req 1: check TextBox character 0 X offset inside AdvancedSearchPopup & SearchTextBox (no doubled padding)
            var themeEnum = typeof(MainWindow).GetNestedType("AppTheme", BindingFlags.NonPublic)!;
            var originalTheme = Get<object>(window, "_currentTheme");
            Call(window, "ApplyTheme", Enum.Parse(themeEnum, "Dark"));
            var searchBox = Get<TextBox>(window, "SearchTextBox");
            searchBox.Text = "in(error,500);notin(200)";
            window.UpdateLayout();
            var searchChar0 = searchBox.GetRectFromCharacterIndex(0);
            Check(!searchChar0.IsEmpty && searchChar0.Left <= 8.5, $"SearchTextBox leading inset too large: {searchChar0.Left:F1}");

            var advPopup = Get<Popup>(window, "AdvancedSearchPopup");
            advPopup.IsOpen = true;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            var includePanel = Get<StackPanel>(window, "AdvancedIncludePanel");
            var firstAdvBox = includePanel.Children.OfType<Grid>().First().Children.OfType<TextBox>().First();
            firstAdvBox.UpdateLayout();
            var advChar0 = firstAdvBox.GetRectFromCharacterIndex(0);
            Check(!advChar0.IsEmpty && advChar0.Left <= 8.5, $"Advanced TextBox leading inset too large: {advChar0.Left:F1}");
            if (advPopup.Child is FrameworkElement popupChild)
            {
                SnapshotElement(popupChild, Path.Combine(outputPath, "advanced-popup-dark.png"));
            }
            advPopup.IsOpen = false;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);

            // Req 2: case-insensitive advanced search with mixed letter + pure numeric keywords
            Get<ToggleButton>(window, "CaseSensitiveButton").IsChecked = false;
            Get<ToggleButton>(window, "RegexButton").IsChecked = false;
            await (Task)Call(window, "StartSearchAsync")!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            var searchResults = Get<RangeObservableCollection<LogSearchResult>>(window, "_searchResults");
            Check(searchResults.Count == 3 && searchResults[0].LineNumber == 2 && searchResults[1].LineNumber == 4 && searchResults[2].LineNumber == 5,
                $"Case-insensitive advanced search expected 3 matches (2,4,5), got {searchResults.Count}");

            // Req 2b: advanced search accepts non-ASCII keywords, directly and through the popup dialog
            searchBox.Text = AdvancedSearchQuery.Format(new[] { "中文错误", "委托失败" }, new[] { "排除" });
            await (Task)Call(window, "StartSearchAsync")!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(searchResults.Count == 1 && searchResults[0].LineNumber == 6,
                $"advanced search with Chinese keywords expected line 6, got {searchResults.Count}");
            searchBox.Text = AdvancedSearchQuery.Format(new[] { "中文错误" }, new[] { "支付" });
            advPopup.IsOpen = true;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            var dialogIncludeBox = Get<StackPanel>(window, "AdvancedIncludePanel").Children.OfType<Grid>().First().Children.OfType<TextBox>().First();
            dialogIncludeBox.Text = "委托失败";
            Call(window, "AdvancedSearchRun_Click", dialogIncludeBox, new RoutedEventArgs());
            await WaitUntilAsync(() => searchResults.Count == 1 && searchResults[0].LineNumber == 6 && !Get<bool>(window, "_isSearching"));
            Check(searchBox.Text == "in(委托失败);notin(支付)",
                $"advanced popup submits Chinese keywords without ASCII rejection, got {searchBox.Text}");
            searchBox.Text = "in(error,500);notin(200)";
            await (Task)Call(window, "StartSearchAsync")!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(searchResults.Count == 3 && searchResults[2].LineNumber == 5, "restored mixed advanced search for pinning checks");

            // Req 3: pin lines out of order -> sorted ascending in right pane
            window.TogglePinResult(searchResults[2], switchToPinnedTab: true); // line 5
            window.TogglePinResult(searchResults[0], switchToPinnedTab: true); // line 2
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<Border>(window, "SearchRightPane").Visibility == Visibility.Visible, "right pane opens when pinning");
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n5", "pinned lines sorted ascending chronologically");

            // Req 4: Ctrl+F secondary search, ↑/↓ navigation, All button, and dual-tab switching
            window.OpenResultFindBar();
            Get<TextBox>(window, "ResultFindTextBox").Text = "404";
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<Border>(window, "ResultFindBar").Visibility == Visibility.Visible, "floating result find bar opens");
            Check(Get<TextBlock>(window, "ResultFindCountTextBlock").Text == "1/2", "result find counts matches");
            window.NavigateResultFindMatch(1);
            Check(Get<TextBlock>(window, "ResultFindCountTextBlock").Text == "2/2", "result find next match");
            window.NavigateResultFindMatch(1);
            Check(Get<TextBlock>(window, "ResultFindCountTextBlock").Text == "1/2", "result find wraps around");
            await window.CommitSecondarySearchAllAsync();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            var pinnedTab = Get<ToggleButton>(window, "PinnedTabButton");
            var secondaryTab = Get<ToggleButton>(window, "SecondarySearchTabButton");
            Check(pinnedTab.Visibility == Visibility.Visible && secondaryTab.Visibility == Visibility.Visible &&
                secondaryTab.IsChecked == true, "both pinned and secondary tabs visible with secondary active");
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n4", "secondary tab displays all matched lines");
            Snapshot(window, Path.Combine(outputPath, "search-pane-dark.png"));

            // Narrow width check with both panes & floating find bar visible
            window.Width = 820;
            window.UpdateLayout();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Snapshot(window, Path.Combine(outputPath, "search-pane-narrow.png"));

            // Light theme visual check (without writing user settings)
            window.Width = 1100;
            Call(window, "ApplyTheme", Enum.Parse(themeEnum, "Light"));
            window.UpdateLayout();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Snapshot(window, Path.Combine(outputPath, "search-pane-light.png"));
            Call(window, "ApplyTheme", originalTheme);
            window.UpdateLayout();
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);

            // Switch back to Pinned tab and verify pins persist after a brand new primary search
            Call(window, "PinnedTabButton_Click", pinnedTab, new RoutedEventArgs());
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n5", "switching back to pinned tab shows pinned lines");
            searchBox.Text = "in(404)";
            await (Task)Call(window, "StartSearchAsync")!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(searchResults.Count == 3 && Get<TextBox>(window, "SideLineNumberBox").Text == "2\n5" &&
                secondaryTab.Visibility == Visibility.Collapsed, "new pure-numeric case-insensitive search keeps pinned lines and clears secondary tab");

            // Req 3b: pinning from the source (top) pane, not only from search results.
            await (Task)Call(window, "LoadPageByLineNumberAsync", 1L, true, false)!;
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            var logLineNumberBorder = Get<Border>(window, "LogLineNumberBorder");
            Check(logLineNumberBorder.Cursor == Cursors.Hand &&
                  logLineNumberBorder.ToolTip?.ToString() == Loc.S.PinLineNumberTip,
                "source line numbers advertise pinning like result line numbers");
            Check(window.TogglePinLogLine(2), "clicking a source line number pins that line"); // line 3, not a 404 result
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n3\n5",
                "source-pane pin joins the same ascending timeline as result pins");
            await WaitUntilAsync(() => Get<Canvas>(window, "LogPinMarkersCanvas").Children.Count > 0);
            Check(Get<Canvas>(window, "LogPinMarkersCanvas").Children.Count >= 6,
                "source pane shows pin markers for pinned lines 2, 3 and 5");
            Snapshot(window, Path.Combine(outputPath, "source-pin-dark.png"));
            Check(!window.TogglePinLogLine(2), "clicking a pinned source line number unpins it");
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n5", "source-pane unpin restores the result pins");
            Check(!window.TogglePinLogLine(999), "source line number handler ignores out-of-range lines");
            var logPinMenuItem = Get<MenuItem>(window, "LogPinMenuItem");
            logPinMenuItem.Tag = new LogSearchResult(6, 0, "中文错误 404 委托失败");
            Call(window, "LogPinMenuItem_Click", logPinMenuItem, new RoutedEventArgs());
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n5\n6",
                "source context menu pins a line outside the current results");
            Call(window, "LogPinMenuItem_Click", logPinMenuItem, new RoutedEventArgs());
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<TextBox>(window, "SideLineNumberBox").Text == "2\n5", "source context menu unpins the line again");
            window.CloseResultFindBar();
            Check(Get<Border>(window, "ResultFindBar").Visibility == Visibility.Collapsed, "closing find bar hides it");
            Call(window, "ClearRightPaneButton_Click", Get<Button>(window, "ClearRightPaneButton"), new RoutedEventArgs());
            await Dispatcher.Yield(DispatcherPriority.ContextIdle);
            Check(Get<Border>(window, "SearchRightPane").Visibility == Visibility.Collapsed, "clearing all pinned lines collapses right pane");

            dialog = new SshOpenDialog(window) { Left = -20000, Top = -20000, WindowStartupLocation = WindowStartupLocation.Manual, ShowActivated = false, ShowInTaskbar = false };
            dialog.Show();
            var hosts = Get<ComboBox>(dialog, "_hosts");
            hosts.ApplyTemplate();
            Check(hosts.Template.FindName("PART_EditableTextBox", hosts) is TextBox { IsVisible: true }, "SSH host selection supports visible text input");
            hosts.Text = "test-host";
            Check(((TextBox)hosts.Template.FindName("PART_EditableTextBox", hosts)).Text == "test-host", "typed SSH host is displayed");
            using var browser = await StartWorkerAsync();
            Set(dialog, "_session", browser);
            Set(dialog, "_connectedHost", Get<ComboBox>(dialog, "_hosts").Text);
            await (Task)Call(dialog, "BrowseAsync", outputPath, false)!;
            Check(Get<ListBox>(dialog, "_files").Items.Count >= 1, "remote directory browser populated");
            var pathInput = Get<TextBox>(dialog, "_path");
            pathInput.Text = Path.Combine(outputPath, "missing");
            pathInput.Text = Path.Combine(outputPath, "sam");
            Check(pathInput.IsEnabled, "path remains editable during live filtering");
            await WaitUntilAsync(() => Get<object?>(dialog, "_browseCts") is null);
            var files = Get<ListBox>(dialog, "_files");
            Check(files.Items.Count == 2 && files.Items[0] is SshDirectoryEntry { Name: "sample-other.log" }
                && files.Items[1] is SshDirectoryEntry { Name: "sample.log" }, "typing a path prefix automatically refreshes matching files");
            Check(pathInput.Text == Path.Combine(outputPath, "sam"), "autocomplete keeps the typed text and ignores stale replies");
            files.SelectedIndex = 1;
            await Task.Delay(350);
            Check(files.Items.Count == 2 && pathInput.Text == path, "selecting a file preserves the list for double-click/open");
            Snapshot(dialog, Path.Combine(outputPath, "ssh-browser.png"));
            dialog.Close();
            dialog = null;
            window.Close();
            window = null;
            Check(!session.IsConnected && !browser.IsConnected, "closing windows releases workers");
            File.WriteAllText(Path.Combine(outputPath, "result.txt"), "PASS: live path-prefix filtering/cancellation, file selection, local/remote measured memory, remote tabs, selection and copy across scroll pages, scroll-triggered search pages, minimum-width toolbar and worker cleanup.");
            return 0;
        }
        catch (Exception ex)
        {
            File.WriteAllText(Path.Combine(outputPath, "result.txt"), ex.ToString());
            return 1;
        }
        finally
        {
            dialog?.Close();
            window?.Close();
        }
    }

    private static async Task CheckScrollCopyAsync(MainWindow window, SshLogDocument document)
    {
        var box = Get<PagedLogTextBox>(window, "LogContentBox");
        var grid = Get<Grid>(window, "MainLogGrid");
        var expected = "first\nERROR first\nINFO middle\n中文错误\nERROR";
        box.Select(5, 5);
        var end = box.GetRectFromCharacterIndex(box.Text.IndexOf("ERROR first", StringComparison.Ordinal) + 5);
        Set(box, "_dragAnchor", (1L, 5));
        Set(box, "_dragPosition", new Point(end.X + 0.25, end.Y + end.Height / 2));
        grid.RaiseEvent(new MouseWheelEventArgs(Mouse.PrimaryDevice, Environment.TickCount, -120) { RoutedEvent = Mouse.PreviewMouseWheelEvent });
        await WaitUntilAsync(() => box.Text.StartsWith("中文错误"));
        Check(box.SelectedText == "中文错误\nERROR", "the visible part of a drag keeps its original anchor after scrolling");
        box.RaiseEvent(new MouseButtonEventArgs(Mouse.PrimaryDevice, Environment.TickCount, MouseButton.Left)
            { RoutedEvent = UIElement.PreviewMouseLeftButtonUpEvent });

        grid.RaiseEvent(new MouseWheelEventArgs(Mouse.PrimaryDevice, Environment.TickCount, -120) { RoutedEvent = Mouse.PreviewMouseWheelEvent });
        await WaitUntilAsync(() => box.Text.StartsWith("PAGE 0002"));
        await CheckOffscreenCopyAsync(window, document, box, expected);

        await (Task)Call(window, "LoadPageByLineNumberAsync", 4L, true, false)!;
        var firstLine = box.GetRectFromCharacterIndex(0);
        Set(box, "_dragAnchor", (5L, 5));
        Set(box, "_dragPosition", new Point(end.X + 0.25, firstLine.Y + firstLine.Height / 2));
        grid.RaiseEvent(new MouseWheelEventArgs(Mouse.PrimaryDevice, Environment.TickCount, 120) { RoutedEvent = Mouse.PreviewMouseWheelEvent });
        await WaitUntilAsync(() => box.Text.StartsWith("INFO first"));
        Check(box.SelectedText == expected, "scrolling up while dragging preserves the original end of the selection");
        await (Task)Call(window, "LoadPageByLineNumberAsync", 1L, true, false)!;
    }

    private static async Task CheckResultCopyAsync(MainWindow window, SshLogDocument document, string boxName, string gridName, string expected)
    {
        await Dispatcher.Yield(DispatcherPriority.ContextIdle);
        var box = Get<PagedLogTextBox>(window, boxName);
        var grid = Get<Grid>(window, gridName);
        Check(box.Text.StartsWith(expected), $"{boxName} shows the first result");
        box.Select(0, expected.Length);
        grid.RaiseEvent(new MouseWheelEventArgs(Mouse.PrimaryDevice, Environment.TickCount, -1200) { RoutedEvent = Mouse.PreviewMouseWheelEvent });
        await CheckOffscreenCopyAsync(window, document, box, expected);
    }

    private static async Task CheckOffscreenCopyAsync(MainWindow window, SshLogDocument document, PagedLogTextBox box, string expected)
    {
        Check(box.SelectionLength == 0 && box.SelectionOutsidePage is not null && ApplicationCommands.Copy.CanExecute(null, box),
            "the Copy command stays available with the entire range scrolled out of view");
        var copy = box.ContextMenu.Items.OfType<MenuItem>().Single(item => item.Command == ApplicationCommands.Copy);
        Check(copy.CommandTarget == box, "the context menu targets the log view with the offscreen selection");
        var copiedText = await (Task<string?>)Call(window, "ReadLogSelectionAsync", box, box.SelectionOutsidePage!.Value, document, 0)!;
        Check(copiedText == expected, "copy reads the exact original range, including lines outside the viewport");
    }

    private static Task<SshSession> StartWorkerAsync()
    {
        var start = new ProcessStartInfo("python");
        foreach (var argument in new[] { "-u", "-c", SshSession.Bootstrap }) start.ArgumentList.Add(argument);
        return SshSession.StartAsync(start, default);
    }

    private static T Get<T>(object instance, string field) => (T)instance.GetType().GetField(field, BindingFlags.Instance | BindingFlags.NonPublic)!.GetValue(instance)!;
    private static void Set(object instance, string field, object value) => instance.GetType().GetField(field, BindingFlags.Instance | BindingFlags.NonPublic)!.SetValue(instance, value);
    private static object? Call(object instance, string method, params object[] arguments) => instance.GetType().GetMethod(method, BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic)!.Invoke(instance, arguments);

    private static async Task WaitUntilAsync(Func<bool> condition)
    {
        var timeout = Stopwatch.StartNew();
        while (!condition())
        {
            if (timeout.Elapsed > TimeSpan.FromSeconds(8)) throw new TimeoutException("UI refresh did not finish.");
            await Task.Delay(20);
        }
    }

    private static void Check(bool condition, string name)
    {
        if (!condition) throw new InvalidOperationException(name);
    }

    private static void Snapshot(Window window, string path)
    {
        window.UpdateLayout();
        var bitmap = new RenderTargetBitmap((int)window.ActualWidth, (int)window.ActualHeight, 96, 96, System.Windows.Media.PixelFormats.Pbgra32);
        bitmap.Render(window);
        var encoder = new PngBitmapEncoder();
        encoder.Frames.Add(BitmapFrame.Create(bitmap));
        using var stream = File.Create(path);
        encoder.Save(stream);
    }

    private static void SnapshotElement(FrameworkElement element, string path)
    {
        element.UpdateLayout();
        var width = Math.Max(1, (int)Math.Ceiling(element.ActualWidth));
        var height = Math.Max(1, (int)Math.Ceiling(element.ActualHeight));
        var bitmap = new RenderTargetBitmap(width, height, 96, 96, System.Windows.Media.PixelFormats.Pbgra32);
        bitmap.Render(element);
        var encoder = new PngBitmapEncoder();
        encoder.Frames.Add(BitmapFrame.Create(bitmap));
        using var stream = File.Create(path);
        encoder.Save(stream);
    }
}
