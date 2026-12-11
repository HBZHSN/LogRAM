using System;
using System.Collections.Generic;
using System.Globalization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;

namespace LogRAM;

internal readonly record struct LogTextRange((long Row, int Column) Start, (long Row, int Column) End);

public sealed class PagedLogTextBox : TextBox
{
    private readonly List<int> _lineStarts = [0];
    private long _firstRow;
    private (long Row, int Column)? _dragAnchor;
    private Point _dragPosition;
    private LogTextRange? _selection;
    private bool _restoringSelection;

    public PagedLogTextBox()
    {
        // Record the anchor after the native TextBox handler has placed the caret.
        AddHandler(MouseDownEvent, new MouseButtonEventHandler(RememberDragAnchor), handledEventsToo: true);
        var selectAll = new CommandBinding(ApplicationCommands.SelectAll);
        selectAll.PreviewExecuted += (_, _) => _selection = null;
        CommandBindings.Add(selectAll);
    }

    internal bool HasSelectedText => SelectionLength > 0 || _selection is { } range && range.Start != range.End;

    internal LogTextRange? SelectionOutsidePage => HasSelectedText && _selection is { } range &&
        (range.Start.Row < _firstRow || range.End.Row >= _firstRow + _lineStarts.Count) ? range : null;

    internal void ShowPage(long firstRow, string text, bool preserveSelection = false)
    {
        if (preserveSelection && _firstRow == firstRow && Text == text) return;

        var selection = preserveSelection ? _selection ?? GetVisibleSelection() : null;
        if (!preserveSelection) _dragAnchor = null;

        _firstRow = firstRow;
        _lineStarts.Clear();
        _lineStarts.Add(0);
        for (var newline = text.IndexOf('\n'); newline >= 0; newline = text.IndexOf('\n', newline + 1))
            _lineStarts.Add(newline + 1);

        Text = text;
        _selection = selection;

        if (_dragAnchor is not null)
            ExtendSelection();
        else if (_selection is not null)
            ShowSelection();
        else if (SelectionLength > 0)
            Select(0, 0);
    }

    protected override void OnPreviewMouseLeftButtonDown(MouseButtonEventArgs e)
    {
        _selection = null;
        _dragAnchor = null;
        base.OnPreviewMouseLeftButtonDown(e);
    }

    private void RememberDragAnchor(object sender, MouseButtonEventArgs e)
    {
        if (e.ChangedButton == MouseButton.Left && IsMouseCaptured && e.ClickCount == 1 &&
            Keyboard.Modifiers == ModifierKeys.None && SelectionLength == 0)
        {
            _dragAnchor = PositionFromIndex(SelectionStart);
            _dragPosition = e.GetPosition(this);
        }
    }

    protected override void OnPreviewMouseLeftButtonUp(MouseButtonEventArgs e)
    {
        _dragAnchor = null;
        base.OnPreviewMouseLeftButtonUp(e);
    }

    protected override void OnPreviewMouseRightButtonDown(MouseButtonEventArgs e)
    {
        if (SelectionOutsidePage is not null) e.Handled = true;
        base.OnPreviewMouseRightButtonDown(e);
    }

    protected override void OnPreviewMouseMove(MouseEventArgs e)
    {
        if (_dragAnchor is not null)
        {
            _dragPosition = e.GetPosition(this);
            if (_selection is not null)
            {
                ExtendSelection();
                e.Handled = true;
            }
        }

        base.OnPreviewMouseMove(e);
    }

    protected override void OnLostMouseCapture(MouseEventArgs e)
    {
        _dragAnchor = null;
        base.OnLostMouseCapture(e);
    }

    protected override void OnSelectionChanged(RoutedEventArgs e)
    {
        if (!_restoringSelection) _selection = null;
        base.OnSelectionChanged(e);
    }

    private LogTextRange? GetVisibleSelection() => SelectionLength == 0 ? null :
        new LogTextRange(PositionFromIndex(SelectionStart), PositionFromIndex(SelectionStart + SelectionLength));

    private void ExtendSelection()
    {
        if (_dragAnchor is not { } anchor) return;
        var point = _dragPosition;
        var index = GetCharacterIndexFromPoint(point, snapToText: true);
        if (index < 0) return;

        var leading = GetRectFromCharacterIndex(index);
        var trailing = GetRectFromCharacterIndex(index, trailingEdge: true);
        if (index < Text.Length && Text[index] != '\n' && !leading.IsEmpty && !trailing.IsEmpty &&
            Math.Abs(point.X - trailing.X) < Math.Abs(point.X - leading.X))
            index += StringInfo.GetNextTextElementLength(Text.AsSpan(index));

        var end = PositionFromIndex(index);
        _selection = anchor.CompareTo(end) <= 0 ? new(anchor, end) : new(end, anchor);
        ShowSelection();
    }

    private (long Row, int Column) PositionFromIndex(int index)
    {
        var row = _lineStarts.BinarySearch(index);
        if (row < 0) row = ~row - 1;
        return (_firstRow + row, index - _lineStarts[row]);
    }

    private int VisibleIndex((long Row, int Column) position)
    {
        var row = position.Row - _firstRow;
        if (row < 0) return 0;
        if (row >= _lineStarts.Count) return Text.Length;
        var start = _lineStarts[(int)row];
        var end = row + 1 < _lineStarts.Count ? _lineStarts[(int)row + 1] - 1 : Text.Length;
        return start + Math.Min(position.Column, end - start);
    }

    private void ShowSelection()
    {
        if (_selection is not { } range) return;
        var start = VisibleIndex(range.Start);
        _restoringSelection = true;
        try { Select(start, VisibleIndex(range.End) - start); }
        finally { _restoringSelection = false; }
    }
}
