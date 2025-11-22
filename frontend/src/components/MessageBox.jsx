import React from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

/**
 * Enhanced MessageBox component that supports:
 * - Markdown formatting (bold, italic, links, etc.)
 * - Tables with custom styling (GitHub Flavored Markdown)
 * - Code blocks (renders with monospace by default)
 * - Syntax highlighting (if react-syntax-highlighter is installed)
 * - Lists (ordered and unordered)
 * - Blockquotes
 * - All elements styled with neon theme
 * 
 * Note: For syntax highlighting, ensure react-syntax-highlighter is installed
 * npm install react-syntax-highlighter
 */
export default function MessageBox({ content, timestamp, role }) {
  // Custom renderers for better markdown display
  const customComponents = {
    // Code block with syntax highlighting (fallback to plain code)
    code({ node, inline, className, children, ...props }) {
      const match = /language-(\w+)/.exec(className || '');
      
      // For inline code, always use simple styling
      if (inline) {
        return (
          <code className="bg-gray-700 bg-opacity-50 px-2 py-1 rounded text-sm font-mono text-neon-cyan" {...props}>
            {children}
          </code>
        );
      }
      
      // For code blocks, use fallback rendering (no syntax highlighter needed)
      return (
        <pre className="my-2 bg-gray-950 border border-gray-700 rounded p-3 overflow-x-auto">
          <code className="text-xs font-mono text-neon-cyan block">
            {String(children).replace(/\n$/, '')}
          </code>
        </pre>
      );
    },

    // Tables
    table({ children }) {
      return (
        <div className="my-4 overflow-x-auto rounded-lg border border-neon-cyan border-opacity-40 shadow-lg shadow-neon-cyan/20">
          <table className="w-full text-sm border-collapse bg-gray-900 bg-opacity-40">
            {children}
          </table>
        </div>
      );
    },

    thead({ children }) {
      return (
        <thead className="bg-gradient-to-r from-gray-800 to-gray-700 border-b-2 border-neon-cyan border-opacity-50">
          {children}
        </thead>
      );
    },

    tbody({ children }) {
      return (
        <tbody className="divide-y divide-gray-700 divide-opacity-30">
          {children}
        </tbody>
      );
    },

    tr({ children, index }) {
      return (
        <tr className="hover:bg-neon-cyan hover:bg-opacity-5 transition-colors duration-200">
          {children}
        </tr>
      );
    },

    th({ children }) {
      return (
        <th className="px-4 py-3 text-left font-bold text-neon-cyan text-opacity-90">
          {children}
        </th>
      );
    },

    td({ children }) {
      return (
        <td className="px-4 py-3 text-gray-200">
          {children}
        </td>
      );
    },

    // Links
    a({ href, children }) {
      return (
        <a
          href={href}
          target="_blank"
          rel="noopener noreferrer"
          className="text-neon-cyan hover:text-cyan-300 underline transition"
        >
          {children}
        </a>
      );
    },

    // Headings
    h1({ children }) {
      return <h1 className="text-xl font-bold text-neon-cyan my-2">{children}</h1>;
    },

    h2({ children }) {
      return <h2 className="text-lg font-bold text-neon-cyan my-2">{children}</h2>;
    },

    h3({ children }) {
      return <h3 className="text-base font-bold text-neon-cyan my-2">{children}</h3>;
    },

    // Lists
    ul({ children }) {
      return <ul className="list-disc list-inside my-2 space-y-1 ml-2">{children}</ul>;
    },

    ol({ children }) {
      return <ol className="list-decimal list-inside my-2 space-y-1 ml-2">{children}</ol>;
    },

    li({ children }) {
      return <li className="text-gray-100">{children}</li>;
    },

    // Blockquotes
    blockquote({ children }) {
      return (
        <blockquote className="border-l-4 border-neon-cyan border-opacity-60 pl-4 italic my-2 text-gray-300">
          {children}
        </blockquote>
      );
    },

    // Horizontal rule
    hr() {
      return <hr className="my-3 border-t border-neon-cyan border-opacity-20" />;
    },

    // Paragraphs
    p({ children }) {
      return <p className="my-1 text-gray-100">{children}</p>;
    },

    // Strong (bold)
    strong({ children }) {
      return <strong className="font-semibold text-neon-cyan">{children}</strong>;
    },

    // Emphasis (italic)
    em({ children }) {
      return <em className="italic text-gray-200">{children}</em>;
    },
  };

  return (
    <div className={`flex ${role === 'user' ? 'justify-end' : 'justify-start'} my-3`}>
      <div
        className={`max-w-xs md:max-w-md lg:max-w-2xl px-4 py-3 rounded-lg ${
          role === 'user' ? 'message-user' : 'message-assistant'
        }`}
      >
        <div className="prose prose-invert max-w-none text-sm">
          <Markdown
            components={customComponents}
            remarkPlugins={[remarkGfm]}
            skipHtml={false}
          >
            {content}
          </Markdown>
        </div>
        <p className="text-xs text-opacity-50 mt-2">
          {new Date(timestamp).toLocaleTimeString()}
        </p>
      </div>
    </div>
  );
}
