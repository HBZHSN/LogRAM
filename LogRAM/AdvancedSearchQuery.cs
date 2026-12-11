using System;
using System.Collections.Generic;
using System.Text;

namespace LogRAM;

public sealed class AdvancedSearchQuery
{
    private AdvancedSearchQuery(IReadOnlyList<string> includes, IReadOnlyList<string> excludes)
    {
        Includes = includes;
        Excludes = excludes;
    }

    public IReadOnlyList<string> Includes { get; }

    public IReadOnlyList<string> Excludes { get; }

    public static bool TryParse(string? text, out AdvancedSearchQuery query)
    {
        query = new AdvancedSearchQuery(Array.Empty<string>(), Array.Empty<string>());

        if (string.IsNullOrWhiteSpace(text))
        {
            return false;
        }

        var includes = new List<string>();
        var excludes = new List<string>();
        var matchedAny = false;

        foreach (var segment in SplitUnescaped(text, ';'))
        {
            var trimmed = segment.Trim();
            if (trimmed.Length == 0)
            {
                continue;
            }

            if (!TryParseSegment(trimmed, out var exclude, out var inside))
            {
                return false;
            }

            AddTerms(exclude ? excludes : includes, inside);
            matchedAny = true;
        }

        if (!matchedAny || (includes.Count == 0 && excludes.Count == 0))
        {
            return false;
        }

        query = new AdvancedSearchQuery(includes, excludes);
        return true;
    }

    public static string Format(IReadOnlyList<string> includes, IReadOnlyList<string> excludes)
    {
        var parts = new List<string>(2);
        if (includes.Count > 0)
        {
            parts.Add($"in({FormatTerms(includes)})");
        }

        if (excludes.Count > 0)
        {
            parts.Add($"notin({FormatTerms(excludes)})");
        }

        return string.Join(";", parts);
    }

    private static string FormatTerms(IReadOnlyList<string> terms)
    {
        var builder = new StringBuilder();
        for (var i = 0; i < terms.Count; i++)
        {
            if (i > 0)
            {
                builder.Append(',');
            }

            builder.Append(EscapeTerm(terms[i]));
        }

        return builder.ToString();
    }

    // 关键词可包含任意字符（中文、Emoji、标点等）：语法分隔符 \, ; ( ) 与 \ 本身
    // 在 Format 时转义、TryParse 时还原，使弹窗收集的关键词经搜索框往返不被拆错。
    // 无特殊字符的旧查询（in(error,404);notin(200)）格式与解析行为不变。
    private static string EscapeTerm(string term)
    {
        var builder = new StringBuilder(term.Length);
        foreach (var ch in term)
        {
            if (ch is '\\' or ',' or ';' or '(' or ')')
            {
                builder.Append('\\');
            }

            builder.Append(ch);
        }

        return builder.ToString();
    }

    private static bool TryParseSegment(string segment, out bool exclude, out string inside)
    {
        exclude = false;
        inside = string.Empty;

        var index = 0;
        if (HasKeywordAt(segment, index, "not"))
        {
            exclude = true;
            index += 3;
            SkipSpaces(segment, ref index);
        }

        if (!HasKeywordAt(segment, index, "in"))
        {
            return false;
        }

        index += 2;
        SkipSpaces(segment, ref index);
        if (index >= segment.Length || segment[index] != '(' || segment[^1] != ')')
        {
            return false;
        }

        // 内容取首个 '(' 与最后一个 ')' 之间，与原正则 ^in\s*\((.*)\)$ 的贪婪匹配一致，
        // 因此手写在括号内的未转义 '(' / ')' 仍按旧语义保留在关键词中。
        inside = segment.Substring(index + 1, segment.Length - index - 2);
        return true;
    }

    private static bool HasKeywordAt(string segment, int index, string keyword) =>
        index + keyword.Length <= segment.Length &&
        string.Compare(segment, index, keyword, 0, keyword.Length, StringComparison.OrdinalIgnoreCase) == 0;

    private static void SkipSpaces(string segment, ref int index)
    {
        while (index < segment.Length && char.IsWhiteSpace(segment[index]))
        {
            index++;
        }
    }

    private static void AddTerms(List<string> target, string inside)
    {
        foreach (var part in SplitUnescaped(inside, ','))
        {
            var term = UnescapeTerm(part.Trim());
            if (term.Length > 0)
            {
                target.Add(term);
            }
        }
    }

    private static IEnumerable<string> SplitUnescaped(string text, char delimiter)
    {
        var start = 0;
        for (var i = 0; i < text.Length; i++)
        {
            if (text[i] == '\\' && i + 1 < text.Length)
            {
                i++;
                continue;
            }

            if (text[i] != delimiter)
            {
                continue;
            }

            yield return text.Substring(start, i - start);
            start = i + 1;
        }

        yield return text.Substring(start);
    }

    private static string UnescapeTerm(string term)
    {
        if (!term.Contains('\\'))
        {
            return term;
        }

        var builder = new StringBuilder(term.Length);
        for (var i = 0; i < term.Length; i++)
        {
            if (term[i] == '\\' && i + 1 < term.Length && term[i + 1] is '\\' or ',' or ';' or '(' or ')')
            {
                builder.Append(term[++i]);
            }
            else
            {
                builder.Append(term[i]);
            }
        }

        return builder.ToString();
    }
}
