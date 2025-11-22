# Enhanced Response Format Support

The chat interface now supports rich content formatting. Here are the supported formats:

## Markdown Features

### Text Formatting
- **Bold text** using `**text**`
- *Italic text* using `*text*`
- ***Bold italic*** using `***text***`
- `Inline code` using backticks

### Code Blocks

With syntax highlighting for popular languages:

\`\`\`python
def hello_world():
    print("Hello, World!")
\`\`\`

\`\`\`javascript
const greeting = "Hello, World!";
console.log(greeting);
\`\`\`

### Tables

| Feature | Support | Example |
|---------|---------|---------|
| Markdown | ✅ | Full markdown support |
| Tables | ✅ | Data display in tables |
| Code Syntax | ✅ | Language-specific highlighting |
| Lists | ✅ | Ordered and unordered |

### Lists

**Unordered List:**
- Item 1
- Item 2
- Item 3

**Ordered List:**
1. First step
2. Second step
3. Third step

### Links and Quotes

> This is a blockquote. Perfect for highlighting important information or citations.

[Visit OpenAI](https://openai.com)

### Horizontal Rule

---

## API Response Format Guide

To get the best display results, format your API responses using markdown:

**Example API Response:**
\`\`\`json
{
  "response": "# Analysis Results\\n\\n## Summary\\n\\nHere's a table:\\n\\n| Column 1 | Column 2 |\\n|----------|----------|\\n| Value 1  | Value 2  |"
}
\`\`\`

This will render beautifully in the chat interface!
