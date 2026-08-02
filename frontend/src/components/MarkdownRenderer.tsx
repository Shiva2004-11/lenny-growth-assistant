import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

interface MarkdownRendererProps {
  content: string;
}

const plugins = [remarkGfm];

const components = {
  code({ node, inline, className, children, ...props }: any) {
    const match = /language-(\w+)/.exec(className || '');
    return !inline && match ? (
      <SyntaxHighlighter
        {...props}
        children={String(children).replace(/\n$/, '')}
        style={vscDarkPlus as any}
        language={match[1]}
        PreTag="div"
        className="rounded-md !my-4"
      />
    ) : (
      <code {...props} className={`${className} bg-slate-800 text-slate-200 px-1.5 py-0.5 rounded-md text-sm font-mono`}>
        {children}
      </code>
    );
  },
  a({ node, className, children, ...props }: any) {
    return (
      <a {...props} className="text-blue-400 hover:text-blue-300 underline underline-offset-4" target="_blank" rel="noopener noreferrer">
        {children}
      </a>
    );
  },
  p({ children }: any) {
    return <p className="mb-4 last:mb-0 leading-7 text-slate-300">{children}</p>;
  },
  ul({ children }: any) {
    return <ul className="list-disc pl-6 mb-4 space-y-2 text-slate-300">{children}</ul>;
  },
  ol({ children }: any) {
    return <ol className="list-decimal pl-6 mb-4 space-y-2 text-slate-300">{children}</ol>;
  },
  h1({ children }: any) {
    return <h1 className="text-2xl font-bold mb-4 mt-6 text-slate-100">{children}</h1>;
  },
  h2({ children }: any) {
    return <h2 className="text-xl font-bold mb-3 mt-5 text-slate-100">{children}</h2>;
  },
  h3({ children }: any) {
    return <h3 className="text-lg font-semibold mb-3 mt-4 text-slate-100">{children}</h3>;
  },
  blockquote({ children }: any) {
    return <blockquote className="border-l-4 border-slate-600 pl-4 py-1 my-4 text-slate-400 italic bg-slate-800/20 rounded-r-lg">{children}</blockquote>;
  },
  table({ children }: any) {
    return <div className="overflow-x-auto my-6 rounded-lg border border-slate-700/50"><table className="w-full border-collapse text-sm text-left">{children}</table></div>;
  },
  thead({ children }: any) {
    return <thead className="bg-slate-800 text-slate-200">{children}</thead>;
  },
  th({ children }: any) {
    return <th className="px-4 py-3 font-semibold border-b border-slate-700">{children}</th>;
  },
  td({ children }: any) {
    return <td className="px-4 py-3 border-b border-slate-800/50 text-slate-300">{children}</td>;
  },
  hr() {
    return <hr className="my-6 border-t border-slate-700/50" />;
  }
};

export default function MarkdownRenderer({ content }: MarkdownRendererProps) {
  return (
    <ReactMarkdown
      className="prose prose-invert max-w-none break-words"
      remarkPlugins={plugins}
      components={components}
    >
      {content}
    </ReactMarkdown>
  );
}
