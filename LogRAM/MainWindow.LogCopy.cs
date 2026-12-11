using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;

namespace LogRAM;

public sealed partial class MainWindow
{
    private int _logCopyRequest;

    private void InitializeLogCopy()
    {
        var copy = new CommandBinding(ApplicationCommands.Copy);
        copy.PreviewCanExecute += (sender, e) =>
        {
            if (((PagedLogTextBox)sender).SelectionOutsidePage is null) return;
            e.CanExecute = true;
            e.Handled = true;
        };
        copy.PreviewExecuted += CopyLogSelection;
        foreach (var (box, item) in new[]
        {
            (LogContentBox, LogCopyMenuItem),
            (SearchContentBox, SearchCopyMenuItem),
            (SideContentBox, SideCopyMenuItem)
        })
        {
            box.CommandBindings.Add(copy);
            item.CommandTarget = box;
        }
    }

    private async void CopyLogSelection(object sender, ExecutedRoutedEventArgs e)
    {
        var request = ++_logCopyRequest;
        var box = (PagedLogTextBox)sender;
        if (box.SelectionOutsidePage is not { } range || _document is not { } document) return;
        e.Handled = true;

        try
        {
            var text = await ReadLogSelectionAsync(box, range, document, request);
            if (text is not null && request == _logCopyRequest && ReferenceEquals(document, _document))
                Clipboard.SetText(text);
        }
        catch (Exception ex)
        {
            if (request == _logCopyRequest && ReferenceEquals(document, _document))
                await ShowErrorAsync(Loc.S.CopyFailedTitle, DescribeException(ex));
        }
    }

    private async Task<string?> ReadLogSelectionAsync(PagedLogTextBox box, LogTextRange range, ILogDocument document, int request)
    {
        var text = new StringBuilder();
        if (box == LogContentBox)
        {
            for (var row = range.Start.Row; row <= range.End.Row;)
            {
                var page = await document.ReadPageAsync(row, (int)Math.Min(_pageLineCount, range.End.Row - row + 1), default);
                if (request != _logCopyRequest || !ReferenceEquals(document, _document)) return null;
                if (page.Lines.Count == 0 || page.Lines[0].LineNumber != row)
                    throw new IOException(Loc.S.CopyLogChanged);

                foreach (var line in page.Lines)
                    AppendSelectedLine(text, range, line.LineNumber, line.Text);
                row += page.Lines.Count;
            }
        }
        else
        {
            IReadOnlyList<LogSearchResult> results = box == SearchContentBox ? _searchResults : GetActiveSideResults();
            for (var row = range.Start.Row; row <= range.End.Row; row++)
                AppendSelectedLine(text, range, row, results[(int)row].Text);
        }

        return text.ToString();
    }

    private static void AppendSelectedLine(StringBuilder text, LogTextRange range, long row, string line)
    {
        if (row != range.Start.Row) text.Append('\n');
        var start = row == range.Start.Row ? Math.Min(range.Start.Column, line.Length) : 0;
        var end = row == range.End.Row ? Math.Min(range.End.Column, line.Length) : line.Length;
        text.Append(line, start, end - start);
    }
}
