export type MarkdownInlineRun =
  | { type: 'text'; text: string }
  | { type: 'bold'; text: string }
  | { type: 'italic'; text: string }
  | { type: 'code'; text: string };

export type MarkdownBlock =
  | { type: 'heading'; level: 1 | 2 | 3; runs: MarkdownInlineRun[] }
  | { type: 'paragraph'; runs: MarkdownInlineRun[] }
  | { type: 'list'; items: MarkdownInlineRun[][] };

const INLINE_TOKEN_RE = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*\n]+\*)/g;

export function parseInlineMarkdown(text: string): MarkdownInlineRun[] {
  const runs: MarkdownInlineRun[] = [];
  let lastIndex = 0;

  for (const match of text.matchAll(INLINE_TOKEN_RE)) {
    const idx = match.index ?? 0;
    if (idx > lastIndex) {
      runs.push({ type: 'text', text: text.slice(lastIndex, idx) });
    }
    const token = match[0];
    if (token.startsWith('**') && token.endsWith('**')) {
      runs.push({ type: 'bold', text: token.slice(2, -2) });
    } else if (token.startsWith('`') && token.endsWith('`')) {
      runs.push({ type: 'code', text: token.slice(1, -1) });
    } else if (token.startsWith('*') && token.endsWith('*')) {
      runs.push({ type: 'italic', text: token.slice(1, -1) });
    }
    lastIndex = idx + token.length;
  }

  if (lastIndex < text.length) {
    runs.push({ type: 'text', text: text.slice(lastIndex) });
  }

  return runs.length > 0 ? runs : [{ type: 'text', text }];
}

export function parseLessonMarkdown(markdown: string): MarkdownBlock[] {
  const blocks: MarkdownBlock[] = [];
  const rawParagraphs = markdown
    .replace(/\r\n/g, '\n')
    .split(/\n{2,}/)
    .map((chunk) => chunk.trim())
    .filter(Boolean);

  for (const chunk of rawParagraphs) {
    const lines = chunk
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean);
    if (lines.length === 0) {
      continue;
    }

    if (lines.every((line) => /^[-*]\s+/.test(line))) {
      blocks.push({
        type: 'list',
        items: lines.map((line) => parseInlineMarkdown(line.replace(/^[-*]\s+/, ''))),
      });
      continue;
    }

    const firstHeading = /^(#{1,3})\s+(.+)$/.exec(lines[0]);
    if (firstHeading && lines.length === 1) {
      const level = Math.min(3, firstHeading[1].length) as 1 | 2 | 3;
      blocks.push({
        type: 'heading',
        level,
        runs: parseInlineMarkdown(firstHeading[2]),
      });
      continue;
    }

    blocks.push({
      type: 'paragraph',
      runs: parseInlineMarkdown(lines.join(' ')),
    });
  }

  return blocks;
}
