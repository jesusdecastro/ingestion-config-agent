import { useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { useAgentWebSocket } from '../hooks/useAgentWebSocket';
import { useChatStore, type SourceDocument } from '../stores/chat';
import { DocumentViewer } from './DocumentViewer';

export function ChatPanel() {
  const [input, setInput] = useState('');
  const [expandedThoughts, setExpandedThoughts] = useState<Set<string>>(new Set());
  const [expandedSources, setExpandedSources] = useState<Set<string>>(new Set());
  const [viewingDocument, setViewingDocument] = useState<SourceDocument | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const {
    messages,
    isStreaming,
    currentStreamContent,
    currentThoughtProcess,
    isThinking,
    addMessage,
  } = useChatStore();
  const { sendMessage, isConnected } = useAgentWebSocket();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [scrollToBottom]);

  // Auto-resize textarea
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto';
      inputRef.current.style.height = `${Math.min(inputRef.current.scrollHeight, 120)}px`;
    }
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isStreaming) return;

    addMessage({ role: 'user', content: input });
    sendMessage(input);
    setInput('');
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const toggleThought = (messageId: string) => {
    const newExpanded = new Set(expandedThoughts);
    if (newExpanded.has(messageId)) {
      newExpanded.delete(messageId);
    } else {
      newExpanded.add(messageId);
    }
    setExpandedThoughts(newExpanded);
  };

  const toggleSource = (messageId: string) => {
    const newExpanded = new Set(expandedSources);
    if (newExpanded.has(messageId)) {
      newExpanded.delete(messageId);
    } else {
      newExpanded.add(messageId);
    }
    setExpandedSources(newExpanded);
  };

  return (
    <>
      <div className="flex flex-col h-full bg-white">
        {/* Header - Reduced padding */}
        <div className="flex items-center justify-between px-4 py-2 border-b border-gray-200 bg-gradient-to-r from-red-50 to-white">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-red-600 flex items-center justify-center">
              <svg
                className="w-5 h-5 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
                />
              </svg>
            </div>
            <div>
              <h2 className="text-base font-semibold text-gray-900">ODCS AI Assistant</h2>
              <p className="text-xs text-gray-500">Powered by Claude 4.5</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div
              className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}
            />
            <span className="text-xs font-medium text-gray-600">
              {isConnected ? 'Online' : 'Offline'}
            </span>
          </div>
        </div>

        {/* Messages Container with Fixed Height and Scroll */}
        <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3 min-h-0">
          {messages.length === 0 && !currentStreamContent && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="w-16 h-16 rounded-full bg-red-100 flex items-center justify-center mb-4">
                <svg
                  className="w-8 h-8 text-red-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M13 10V3L4 14h7v7l9-11h-7z"
                  />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Welcome to ODCS AI Assistant
              </h3>
              <p className="text-sm text-gray-600 mb-4 max-w-md">
                I can help you create and validate ODCS DataContracts. Ask me anything!
              </p>
              <div className="flex flex-wrap gap-2 justify-center">
                <button
                  type="button"
                  onClick={() => setInput('Help me create a DataContract for customer data')}
                  className="px-3 py-1.5 text-xs bg-gray-100 hover:bg-gray-200 rounded-full transition-colors"
                >
                  Create a contract
                </button>
                <button
                  type="button"
                  onClick={() => setInput('What fields are required in metadata?')}
                  className="px-3 py-1.5 text-xs bg-gray-100 hover:bg-gray-200 rounded-full transition-colors"
                >
                  Required fields
                </button>
                <button
                  type="button"
                  onClick={() => setInput('Validate my current contract')}
                  className="px-3 py-1.5 text-xs bg-gray-100 hover:bg-gray-200 rounded-full transition-colors"
                >
                  Validate contract
                </button>
              </div>
            </div>
          )}

          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-fadeIn`}
            >
              <div
                className={`flex gap-3 max-w-[80%] ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
              >
                {/* Avatar */}
                <div
                  className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.role === 'user' ? 'bg-gray-700' : 'bg-red-600'
                  }`}
                >
                  {message.role === 'user' ? (
                    <svg
                      className="w-5 h-5 text-white"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                      />
                    </svg>
                  ) : (
                    <svg
                      className="w-5 h-5 text-white"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
                      />
                    </svg>
                  )}
                </div>

                {/* Message Content */}
                <div
                  className={`flex flex-col min-w-0 ${message.role === 'user' ? 'items-end' : 'items-start'}`}
                >
                  <div
                    className={`rounded-2xl px-4 py-3 break-words ${
                      message.role === 'user'
                        ? 'bg-red-600 text-white rounded-tr-sm'
                        : 'bg-gray-100 text-gray-900 rounded-tl-sm'
                    }`}
                  >
                    <div
                      className={`markdown-content ${message.role === 'user' ? 'text-white' : 'text-gray-900'}`}
                    >
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={{
                          p: ({ children }) => (
                            <p className="mb-2 last:mb-0 leading-relaxed whitespace-pre-wrap">
                              {children}
                            </p>
                          ),
                          h1: ({ children }) => (
                            <h1 className="text-xl font-bold mb-3 mt-4 first:mt-0 border-b pb-2 border-current/20">
                              {children}
                            </h1>
                          ),
                          h2: ({ children }) => (
                            <h2 className="text-lg font-bold mb-2 mt-4 first:mt-0">{children}</h2>
                          ),
                          h3: ({ children }) => (
                            <h3 className="text-base font-semibold mb-2 mt-3 first:mt-0">
                              {children}
                            </h3>
                          ),
                          h4: ({ children }) => (
                            <h4 className="text-sm font-semibold mb-1 mt-2 first:mt-0">
                              {children}
                            </h4>
                          ),
                          code: ({ inline, children, ...props }: any) =>
                            inline ? (
                              <code
                                className={`px-1.5 py-0.5 rounded text-xs font-mono whitespace-nowrap ${
                                  message.role === 'user'
                                    ? 'bg-white/20 text-white'
                                    : 'bg-gray-200 text-gray-800'
                                }`}
                                {...props}
                              >
                                {children}
                              </code>
                            ) : (
                              <code
                                className={`block p-3 rounded-lg text-xs font-mono overflow-x-auto my-2 leading-relaxed ${
                                  message.role === 'user'
                                    ? 'bg-white/20 text-white'
                                    : 'bg-gray-900 text-gray-100'
                                }`}
                                {...props}
                              >
                                {children}
                              </code>
                            ),
                          pre: ({ children }) => (
                            <pre className="my-2 overflow-hidden rounded-lg">{children}</pre>
                          ),
                          ul: ({ children }) => (
                            <ul className="list-disc list-outside ml-5 space-y-1.5 my-2">
                              {children}
                            </ul>
                          ),
                          ol: ({ children }) => (
                            <ol className="list-decimal list-outside ml-5 space-y-1.5 my-2">
                              {children}
                            </ol>
                          ),
                          li: ({ children }) => (
                            <li className="leading-relaxed pl-1">{children}</li>
                          ),
                          strong: ({ children }) => (
                            <strong className="font-semibold">{children}</strong>
                          ),
                          em: ({ children }) => <em className="italic">{children}</em>,
                          blockquote: ({ children }) => (
                            <blockquote
                              className={`border-l-4 pl-4 py-2 my-3 italic ${
                                message.role === 'user'
                                  ? 'border-white/40 bg-white/10'
                                  : 'border-gray-400 bg-gray-50'
                              }`}
                            >
                              {children}
                            </blockquote>
                          ),
                          a: ({ children, href }) => (
                            <a
                              href={href}
                              target="_blank"
                              rel="noopener noreferrer"
                              className={`underline hover:no-underline font-medium ${
                                message.role === 'user'
                                  ? 'text-white'
                                  : 'text-red-600 hover:text-red-700'
                              }`}
                            >
                              {children}
                            </a>
                          ),
                          hr: () => (
                            <hr
                              className={`my-4 ${message.role === 'user' ? 'border-white/30' : 'border-gray-300'}`}
                            />
                          ),
                          table: ({ children }) => (
                            <div className="overflow-x-auto my-3">
                              <table
                                className={`min-w-full border ${message.role === 'user' ? 'border-white/30' : 'border-gray-300'}`}
                              >
                                {children}
                              </table>
                            </div>
                          ),
                          thead: ({ children }) => (
                            <thead
                              className={message.role === 'user' ? 'bg-white/10' : 'bg-gray-100'}
                            >
                              {children}
                            </thead>
                          ),
                          tbody: ({ children }) => <tbody>{children}</tbody>,
                          tr: ({ children }) => (
                            <tr
                              className={`border-b ${message.role === 'user' ? 'border-white/20' : 'border-gray-200'}`}
                            >
                              {children}
                            </tr>
                          ),
                          th: ({ children }) => (
                            <th className="px-3 py-2 text-left text-xs font-semibold">
                              {children}
                            </th>
                          ),
                          td: ({ children }) => <td className="px-3 py-2 text-xs">{children}</td>,
                        }}
                      >
                        {message.content}
                      </ReactMarkdown>
                    </div>

                    {/* Thought Process - Collapsible */}
                    {message.thoughtProcess && (
                      <div className="mt-2 border-t border-gray-300 pt-2">
                        <button
                          type="button"
                          onClick={() => {
                            const newExpanded = new Set(expandedThoughts);
                            if (newExpanded.has(message.id)) {
                              newExpanded.delete(message.id);
                            } else {
                              newExpanded.add(message.id);
                            }
                            setExpandedThoughts(newExpanded);
                          }}
                          className="flex items-center gap-1 text-xs text-gray-600 hover:text-gray-900 transition-colors"
                        >
                          <svg
                            className={`w-3 h-3 transition-transform ${expandedThoughts.has(message.id) ? 'rotate-90' : ''}`}
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={2}
                              d="M9 5l7 7-7 7"
                            />
                          </svg>
                          Chain of thought
                        </button>
                        {expandedThoughts.has(message.id) && (
                          <div className="mt-2 p-2 bg-gray-50 rounded text-xs font-mono text-gray-700 whitespace-pre-wrap">
                            {message.thoughtProcess}
                          </div>
                        )}
                      </div>
                    )}

                    {/* Source Documents - Collapsible */}
                    {message.sourceDocuments && message.sourceDocuments.length > 0 && (
                      <div className="mt-2 border-t border-gray-300 pt-2">
                        <button
                          type="button"
                          onClick={() => {
                            const newExpanded = new Set(expandedSources);
                            if (newExpanded.has(message.id)) {
                              newExpanded.delete(message.id);
                            } else {
                              newExpanded.add(message.id);
                            }
                            setExpandedSources(newExpanded);
                          }}
                          className="flex items-center gap-1 text-xs text-gray-600 hover:text-gray-900 transition-colors"
                        >
                          <svg
                            className={`w-3 h-3 transition-transform ${expandedSources.has(message.id) ? 'rotate-90' : ''}`}
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={2}
                              d="M9 5l7 7-7 7"
                            />
                          </svg>
                          {message.sourceDocuments.length} source{message.sourceDocuments.length > 1 ? 's' : ''}
                        </button>
                        {expandedSources.has(message.id) && (
                          <div className="mt-2 space-y-1">
                            {message.sourceDocuments.map((doc) => (
                              <button
                                key={doc.id}
                                type="button"
                                onClick={() => setViewingDocument(doc)}
                                className="w-full flex items-center gap-2 p-2 bg-gray-50 hover:bg-gray-100 rounded text-xs transition-colors text-left"
                              >
                                <svg
                                  className="w-4 h-4 text-blue-600 flex-shrink-0"
                                  fill="none"
                                  stroke="currentColor"
                                  viewBox="0 0 24 24"
                                >
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                                  />
                                </svg>
                                <div className="flex-1 min-w-0">
                                  <div className="font-medium text-gray-900 truncate">{doc.title}</div>
                                  <div className="text-gray-500 truncate">{doc.category}</div>
                                </div>
                                <svg
                                  className="w-4 h-4 text-gray-400 flex-shrink-0"
                                  fill="none"
                                  stroke="currentColor"
                                  viewBox="0 0 24 24"
                                >
                                  <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M9 5l7 7-7 7"
                                  />
                                </svg>
                              </button>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                  <span className="text-xs text-gray-500 mt-1 px-1">
                    {new Date(message.timestamp).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </span>
                </div>
              </div>
            </div>
          ))}

          {/* Streaming Message */}
          {(isStreaming || isThinking) && (
            <div className="flex justify-start animate-fadeIn">
              <div className="flex gap-3 max-w-[80%]">
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-red-600 flex items-center justify-center">
                  <svg
                    className="w-5 h-5 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
                    />
                  </svg>
                </div>
                <div className="flex flex-col min-w-0">
                  <div className="rounded-2xl rounded-tl-sm px-4 py-3 bg-gray-100 text-gray-900 break-words">
                    {/* Thought Process */}
                    {isThinking && currentThoughtProcess && (
                      <div className="mb-3 pb-3 border-b border-gray-300">
                        <div className="flex items-center gap-2 text-xs text-gray-600 mb-2">
                          <svg
                            className="w-4 h-4 text-red-600 animate-spin"
                            fill="none"
                            viewBox="0 0 24 24"
                          >
                            <circle
                              className="opacity-25"
                              cx="12"
                              cy="12"
                              r="10"
                              stroke="currentColor"
                              strokeWidth="4"
                            ></circle>
                            <path
                              className="opacity-75"
                              fill="currentColor"
                              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                            ></path>
                          </svg>
                          <span className="font-medium">Processing request...</span>
                        </div>
                        <div className="text-xs font-mono text-gray-700 whitespace-pre-wrap bg-gray-50 p-2 rounded">
                          {currentThoughtProcess}
                        </div>
                      </div>
                    )}

                    {/* Response Content */}
                    {currentStreamContent && (
                      <div className="markdown-content text-gray-900">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={{
                            p: ({ children }) => (
                              <p className="mb-2 last:mb-0 leading-relaxed whitespace-pre-wrap">
                                {children}
                              </p>
                            ),
                            h1: ({ children }) => (
                              <h1 className="text-xl font-bold mb-3 mt-4 first:mt-0 border-b pb-2 border-gray-300">
                                {children}
                              </h1>
                            ),
                            h2: ({ children }) => (
                              <h2 className="text-lg font-bold mb-2 mt-4 first:mt-0">{children}</h2>
                            ),
                            h3: ({ children }) => (
                              <h3 className="text-base font-semibold mb-2 mt-3 first:mt-0">
                                {children}
                              </h3>
                            ),
                            h4: ({ children }) => (
                              <h4 className="text-sm font-semibold mb-1 mt-2 first:mt-0">
                                {children}
                              </h4>
                            ),
                            code: ({ inline, children, ...props }: any) =>
                              inline ? (
                                <code
                                  className="px-1.5 py-0.5 bg-gray-200 text-gray-800 rounded text-xs font-mono whitespace-nowrap"
                                  {...props}
                                >
                                  {children}
                                </code>
                              ) : (
                                <code
                                  className="block p-3 bg-gray-900 text-gray-100 rounded-lg text-xs font-mono overflow-x-auto my-2 leading-relaxed"
                                  {...props}
                                >
                                  {children}
                                </code>
                              ),
                            pre: ({ children }) => (
                              <pre className="my-2 overflow-hidden rounded-lg">{children}</pre>
                            ),
                            ul: ({ children }) => (
                              <ul className="list-disc list-outside ml-5 space-y-1.5 my-2">
                                {children}
                              </ul>
                            ),
                            ol: ({ children }) => (
                              <ol className="list-decimal list-outside ml-5 space-y-1.5 my-2">
                                {children}
                              </ol>
                            ),
                            li: ({ children }) => (
                              <li className="leading-relaxed pl-1">{children}</li>
                            ),
                            strong: ({ children }) => (
                              <strong className="font-semibold">{children}</strong>
                            ),
                            em: ({ children }) => <em className="italic">{children}</em>,
                            blockquote: ({ children }) => (
                              <blockquote className="border-l-4 border-gray-400 pl-4 py-2 my-3 italic bg-gray-50">
                                {children}
                              </blockquote>
                            ),
                            a: ({ children, href }) => (
                              <a
                                href={href}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-red-600 underline hover:no-underline hover:text-red-700 font-medium"
                              >
                                {children}
                              </a>
                            ),
                            hr: () => <hr className="my-4 border-gray-300" />,
                            table: ({ children }) => (
                              <div className="overflow-x-auto my-3">
                                <table className="min-w-full border border-gray-300">
                                  {children}
                                </table>
                              </div>
                            ),
                            thead: ({ children }) => (
                              <thead className="bg-gray-100">{children}</thead>
                            ),
                            tbody: ({ children }) => <tbody>{children}</tbody>,
                            tr: ({ children }) => (
                              <tr className="border-b border-gray-200">{children}</tr>
                            ),
                            th: ({ children }) => (
                              <th className="px-3 py-2 text-left text-xs font-semibold">
                                {children}
                              </th>
                            ),
                            td: ({ children }) => <td className="px-3 py-2 text-xs">{children}</td>,
                          }}
                        >
                          {currentStreamContent}
                        </ReactMarkdown>
                      </div>
                    )}

                    {isStreaming && (
                      <span className="inline-block w-2 h-4 bg-red-600 animate-pulse ml-1 rounded" />
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area - Fixed height elements */}
        <div className="border-t border-gray-200 bg-gray-50 px-4 py-3">
          <form onSubmit={handleSubmit} className="flex gap-2 items-center">
            <div className="flex-1 relative">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type your message... (Shift+Enter for new line)"
                disabled={isStreaming}
                rows={1}
                className="w-full px-3 py-2.5 pr-12 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent disabled:bg-gray-100 disabled:text-gray-500 resize-none transition-all text-sm"
                style={{ minHeight: '42px', maxHeight: '100px' }}
              />
              <div className="absolute right-3 bottom-2.5 text-xs text-gray-400">
                {input.length > 0 && `${input.length} chars`}
              </div>
            </div>
            <button
              type="submit"
              disabled={!input.trim() || isStreaming}
              className="h-[42px] px-4 bg-red-600 text-white rounded-xl hover:bg-red-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all flex items-center gap-2 font-medium shadow-sm hover:shadow-md text-sm flex-shrink-0"
            >
              {isStreaming ? (
                <>
                  <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                  </svg>
                  Processing...
                </>
              ) : (
                <>
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
                    />
                  </svg>
                  Send
                </>
              )}
            </button>
          </form>
          <p className="text-xs text-gray-500 mt-1.5 text-center">
            Press Enter to send • Shift+Enter for new line
          </p>
        </div>
      </div>

      {viewingDocument && (
        <DocumentViewer
          document={viewingDocument}
          onClose={() => setViewingDocument(null)}
        />
      )}
    </>
  );
}
