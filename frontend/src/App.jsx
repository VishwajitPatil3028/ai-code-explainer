
import { useEffect, useState } from "react";
import {
  checkBackendHealth,
  explainCode,
  getAllConversations,
  getConversation,
  createConversation,
  deleteConversation,
} from "./services/api";

import EditorModule from "react-simple-code-editor";
const Editor = EditorModule.default;

import Prism from "prismjs";
import "prismjs/components/prism-python";
import "prismjs/components/prism-javascript";
import "prismjs/themes/prism-tomorrow.css";

import "./App.css";

function detectCodeLanguage(code) {
  const pythonPatterns = [
    /^\s*def\s+\w+\s*\(/m,
    /^\s*class\s+\w+.*:/m,
    /^\s*(if|elif|else|for|while|try|except|with)\b.*:/m,
    /^\s*print\s*\(/m,
    /^\s*import\s+\w+/m,
    /^\s*from\s+\w+\s+import\s+/m,
  ];

  const javascriptPatterns = [
    /\bfunction\s+\w+\s*\(/,
    /\b(const|let|var)\s+\w+\s*=/,
    /\bconsole\.log\s*\(/,
    /=>/,
    /\breturn\b.*;/,
  ];

  const hasPythonSyntax = pythonPatterns.some((pattern) =>
    pattern.test(code)
  );

  const hasJavaScriptSyntax = javascriptPatterns.some((pattern) =>
    pattern.test(code)
  );

  if (hasPythonSyntax && !hasJavaScriptSyntax) {
    return "python";
  }

  if (hasJavaScriptSyntax && !hasPythonSyntax) {
    return "javascript";
  }

  return "unknown";
}

function App() {
  const [backendStatus, setBackendStatus] = useState("checking");

  const [language, setLanguage] = useState("python");
  const [code, setCode] = useState("");

  const [sessionId, setSessionId] = useState(null);

  const [selectedCode, setSelectedCode] = useState("");

  const [history, setHistory] = useState([]);

  const [result, setResult] = useState(null);
  const [activeResultTab, setActiveResultTab] = useState("explanation");
  const [isLoading, setIsLoading] = useState(false);
  const [loadingType, setLoadingType] = useState("");
  const [error, setError] = useState("");

  // Persistent conversations
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [isLoadingConversations, setIsLoadingConversations] = useState(false);

  // Check backend health
  useEffect(() => {
    async function fetchBackendStatus() {
      try {
        const data = await checkBackendHealth();
        setBackendStatus(data.status);
      } catch {
        setBackendStatus("unavailable");
      }
    }

    fetchBackendStatus();
  }, []);

  // Load conversations when the application starts
  useEffect(() => {
    async function fetchConversations() {
      setIsLoadingConversations(true);

      try {
        const data = await getAllConversations();
        setConversations(data);
      } catch (error) {
        console.error("Failed to load conversations:", error);
      } finally {
        setIsLoadingConversations(false);
      }
    }

    fetchConversations();
  }, []);

  // Clear editor without deleting persistent conversation history
  function handleClearCode() {
    setCode("");
    setSelectedCode("");
    setResult(null);
    setError("");
    setSessionId(null);
  }

  function handleNewChat() {
    setActiveConversationId(null);
    setSessionId(null);
    setCode("");
    setSelectedCode("");
    setResult(null);
    setHistory([]);
    setError("");
    setLanguage("python");
  }

  async function handleDeleteConversation(conversationId) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation? This action cannot be undone."
    );

    if (!confirmed) {
      return;
    }

    try {
      await deleteConversation(conversationId);

      // Remove the deleted conversation from the sidebar
      setConversations((prev) =>
        prev.filter((conversation) => conversation.id !== conversationId)
      );

      // Reset workspace if the deleted conversation was active
      if (activeConversationId === conversationId) {
        handleNewChat();
      }
    } catch (err) {
      setError(err.message || "Failed to delete conversation.");
    }
  }


  async function handleCopyOptimizedCode() {
    if (!result?.optimized_code) {
      return;
    }

    try {
      await navigator.clipboard.writeText(result.optimized_code);
    } catch (err) {
      setError("Unable to copy optimized code.");
    }
  }

  // Explain code
  async function handleExplainCode(
    codeToExplain = code,
    type = "full"
  ) {
    if (!codeToExplain.trim()) {
      setError("Please enter some code first.");
      setResult(null);
      return;
    }

    const detectedLanguage = detectCodeLanguage(codeToExplain);

    if (
      detectedLanguage !== "unknown" &&
      detectedLanguage !== language
    ) {
      setError(
        `The code appears to be ${detectedLanguage}, but ${language} is selected. Please select the correct language.`
      );
      setResult(null);
      return;
    }

    setIsLoading(true);
    setLoadingType(type);
    setError("");
    setResult(null);

    try {
      // Use the currently active conversation
      let conversationId = activeConversationId;

      // Create a conversation if one doesn't exist
      if (!conversationId) {
        const newConversation = await createConversation();

        conversationId = newConversation.id;

        setActiveConversationId(conversationId);

        setConversations((prev) => [
          newConversation,
          ...prev,
        ]);
      }

      // Call the explain API
      const data = await explainCode(
        codeToExplain,
        language,
        sessionId,
        conversationId
      );


      const updatedConversations = await getAllConversations();
      setConversations(updatedConversations);

      // Save the LangGraph session ID
      if (data.session_id) {
        setSessionId(data.session_id);
      }

      // Update LangGraph history
      const conversationData = await getConversation(conversationId);
      setHistory(conversationData.messages || []);

      // Display explanation
      setResult(data);

    } catch (err) {
      setError(err.message || "Failed to generate explanation.");
    } finally {
      setIsLoading(false);
      setLoadingType("");
    }
  }


  const handleSelectHistoryItem = (item) => {

    let explanation = item.explanation;

    // Saved explanations may be stored as JSON strings
    if (typeof explanation === "string") {
      try {
        explanation = JSON.parse(explanation);
      } catch {
        console.error("Failed to parse saved explanation:", explanation);
        setError("Unable to load this explanation.");
        return;
      }
    }

    // Normalize the complete result
    const normalizedExplanation = {
      language: explanation?.language || item.language,
      summary: explanation?.summary || "",
      explanation: explanation?.explanation || "",

      key_points: Array.isArray(explanation?.key_points)
        ? explanation.key_points
        : [],

      execution_flow: Array.isArray(explanation?.execution_flow)
        ? explanation.execution_flow
        : [],

      complexity: {
        time: explanation?.complexity?.time || "N/A",
        space: explanation?.complexity?.space || "N/A",
        reasoning: explanation?.complexity?.reasoning || "",
      },

      // Restore optimization results
      optimized_code:
        explanation?.optimized_code || item.optimized_code || "",

      optimization_notes:
        explanation?.optimization_notes ||
        item.optimization_notes ||
        [],
    };

    setCode(item.code);
    setLanguage(item.language);
    setResult(normalizedExplanation);
    setActiveResultTab("explanation");
    setSelectedCode("");
    setError(null);
  };



  async function handleLoadConversation(conversationId) {
    try {
      setError("");
      setIsLoading(true);

      const conversation = await getConversation(conversationId);

      setActiveConversationId(conversationId);
      setSessionId(conversation.session_id || null);
      setCode("");
      setSelectedCode("");
      setLanguage("python");
      setResult(null);

      const messages = conversation.messages || [];

      setHistory(messages);
    } catch (err) {
      setError(err.message || "Failed to load conversation.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>Conversations</h2>
        </div>

        <button className="new-chat-button" onClick={handleNewChat}>
          + New Chat
        </button>

        <div className="conversation-list">
          {isLoadingConversations ? (
            <p>Loading conversations...</p>
          ) : conversations.length === 0 ? (
            <p className="empty-conversations">No conversations yet.</p>
          ) : (
            conversations.map((conversation) => (
              <div
                className={`conversation-item ${activeConversationId === conversation.id ? "active" : ""
                  }`}
                key={conversation.id}
                onClick={() => handleLoadConversation(conversation.id)}
              >
                <span className="conversation-title">
                  {conversation.title}
                </span>

                <button
                  className="delete-conversation-button"
                  onClick={(event) => {
                    event.stopPropagation();
                    handleDeleteConversation(conversation.id);
                  }}
                  title="Delete conversation"
                >
                  ×
                </button>
              </div>
            ))
          )}
        </div>
      </aside>

      <div className="main-content">
        <header className="app-header">
          <div>
            <h1>AI Code Explainer</h1>
            <p>Understand code with the help of AI</p>
          </div>

          <div className={`backend-status ${backendStatus}`}>
            <span className="status-dot"></span>

            {backendStatus === "checking" && "Checking backend"}
            {backendStatus === "healthy" && "Backend connected"}
            {backendStatus === "unavailable" && "Backend unavailable"}
          </div>
        </header>

        <main className="workspace">
          {/* Code Editor */}
          <section className="code-card">
            <div className="code-card-header">
              <div>
                <h2>Your Code</h2>
                <p>Paste or write the code you want to understand.</p>
              </div>

              <select
                value={language}
                onChange={(event) => {
                  setLanguage(event.target.value);
                  setResult(null);
                  setError("");
                }}
                aria-label="Programming language"
              >
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
              </select>
            </div>

            {/* Code editor and selection handling */}
            <div
              onMouseUp={(event) => {
                const textarea = event.target.closest("textarea");

                if (!textarea) return;

                const start = textarea.selectionStart;
                const end = textarea.selectionEnd;

                setSelectedCode(code.substring(start, end));
              }}
              onKeyUp={(event) => {
                const textarea = event.target.closest("textarea");

                if (!textarea) return;

                const start = textarea.selectionStart;
                const end = textarea.selectionEnd;

                setSelectedCode(code.substring(start, end));
              }}
            >
              <Editor
                value={code}
                onValueChange={(newCode) => {
                  setCode(newCode);
                  setError("");
                  setResult(null);
                }}
                highlight={(code) =>
                  Prism.highlight(
                    code,
                    Prism.languages[language],
                    language
                  )
                }
                padding={16}
                style={{
                  fontFamily: '"Fira Code", "Consolas", monospace',
                  fontSize: 14,
                  minHeight: "350px",
                }}
              />
            </div>

            <div className="code-card-footer">
              <span>{code.length} characters</span>

              <div className="editor-actions">
                <button
                  className="clear-button"
                  onClick={handleClearCode}
                  disabled={!code || isLoading}
                >
                  Clear
                </button>

                <button
                  className="explain-button"
                  onClick={() => handleExplainCode(code, "full")}
                  disabled={isLoading}
                >
                  {loadingType === "full"
                    ? "Analyzing..."
                    : "Explain Code"}
                </button>

                <button
                  onClick={() =>
                    handleExplainCode(selectedCode, "selected")
                  }
                  disabled={!selectedCode.trim() || isLoading}
                >
                  {loadingType === "selected"
                    ? "Analyzing..."
                    : selectedCode.trim()
                      ? `Explain Selection (${selectedCode.trim().length} chars)`
                      : "Select Code to Explain"}
                </button>
              </div>
            </div>

            {error && (
              <p className="feedback-message error-message">{error}</p>
            )}
          </section>

          {/* Result Panel */}
          <section className="result-placeholder">
            {isLoading && (
              <div className="loading-state">
                <div className="loading-spinner"></div>
                <h2>Analyzing your code...</h2>
                <p>
                  AI is reading your code and preparing an explanation.
                </p>
              </div>
            )}

            {!isLoading && error && (
              <div className="error-state">
                <div className="placeholder-icon error-icon">!</div>
                <h2>Unable to explain code</h2>
                <p>{error}</p>
              </div>
            )}

            {!isLoading && !error && !result && (
              <div className="empty-state">
                <div className="placeholder-icon">AI</div>
                <h2>Your explanation will appear here</h2>
                <p>
                  Enter your code and click{" "}
                  <strong>Explain Code</strong> to understand how it works.
                </p>
              </div>
            )}

            {!isLoading && result && (
              <div className="result-content">
                {/* Result Header */}
                <div className="result-heading">
                  <div>
                    <span className="result-label">AI ANALYSIS</span>
                    <h2>Code Analysis</h2>
                  </div>

                  <span className="language-badge">
                    {result.language}
                  </span>
                </div>

                {/* Result Tabs */}
                <div className="result-tabs">
                  {/* Explanation Tab Button */}
                  <button
                    className={`result-tab ${activeResultTab === "explanation" ? "active" : ""
                      }`}
                    onClick={() => setActiveResultTab("explanation")}
                  >
                    Explanation
                  </button>

                  {/* Optimized Code Tab Button */}
                  <button
                    className={`result-tab ${activeResultTab === "optimized-code" ? "active" : ""
                      }`}
                    onClick={() => setActiveResultTab("optimized-code")}
                  >
                    Optimized Code
                  </button>

                  {/* Optimization Notes Tab Button */}
                  <button
                    className={`result-tab ${activeResultTab === "optimization-notes" ? "active" : ""
                      }`}
                    onClick={() => setActiveResultTab("optimization-notes")}
                  >
                    Optimization Notes
                  </button>
                </div>

                {/* Explanation Tab */}
                {activeResultTab === "explanation" && (
                  <>
                    <section className="result-section">
                      <h3>Summary</h3>
                      <p>{result.summary}</p>
                    </section>

                    <section className="result-section">
                      <h3>Explanation</h3>
                      <p>{result.explanation}</p>
                    </section>

                    <section className="result-section">
                      <h3>Key Points</h3>
                      <ul>
                        {result.key_points.map((point, index) => (
                          <li key={index}>{point}</li>
                        ))}
                      </ul>
                    </section>

                    <section className="result-section">
                      <h3>Execution Flow</h3>
                      <ol>
                        {result.execution_flow.map((step, index) => (
                          <li key={index}>{step}</li>
                        ))}
                      </ol>
                    </section>

                    <section className="result-section complexity-section">
                      <h3>Complexity Analysis</h3>

                      <div className="complexity-grid">
                        <div className="complexity-card">
                          <span>Time Complexity</span>
                          <strong>{result.complexity.time}</strong>
                        </div>

                        <div className="complexity-card">
                          <span>Space Complexity</span>
                          <strong>{result.complexity.space}</strong>
                        </div>
                      </div>

                      <p className="complexity-reasoning">
                        {result.complexity.reasoning}
                      </p>
                    </section>
                  </>
                )}

                {/* Optimized Code Tab - Content will be added next */}
                {/* Optimized Code Tab Content */}
                {activeResultTab === "optimized-code" && (
                  <section className="result-section optimized-code-section">
                    <div className="optimized-code-header">
                      <h3>Optimized Code</h3>

                      <button
                        className="copy-code-button"
                        onClick={handleCopyOptimizedCode}
                        disabled={!result.optimized_code}
                      >
                        Copy Code
                      </button>
                    </div>

                    {result.optimized_code ? (
                      <pre className="optimized-code-block">
                        <code
                          className={`language-${result.language}`}
                          dangerouslySetInnerHTML={{
                            __html: Prism.highlight(
                              result.optimized_code,
                              Prism.languages[result.language] || Prism.languages.plain,
                              result.language
                            ),
                          }}
                        />
                      </pre>
                    ) : (
                      <p className="empty-optimization">
                        Optimized code is not available for this result.
                      </p>
                    )}
                  </section>
                )}

                {/* Optimization Notes Tab - Content will be added next */}
                {activeResultTab === "optimization-notes" && (
                  <section className="result-section optimization-notes-section">
                    <h3>Optimization Notes</h3>

                    {result.optimization_notes &&
                      result.optimization_notes.length > 0 ? (
                      <div className="optimization-notes-list">
                        {result.optimization_notes.map((note, index) => (
                          <div className="optimization-note-card" key={index}>
                            <div className="optimization-note-number">
                              {index + 1}
                            </div>

                            <div className="optimization-note-content">
                              <p>{note}</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p className="empty-optimization">
                        No optimization notes are available for this result.
                      </p>
                    )}
                  </section>
                )}
              </div>
            )}
          </section>
        </main>

        {/* LangGraph Session History */}
        {history.length > 0 && (
          <section className="history-section">
            <h2>Explanation History</h2>
            <p>Previous explanations from this session.</p>

            <div className="history-list">
              {history.map((item, index) => (
                <div
                  className="history-item"
                  key={index}
                  onClick={() => handleSelectHistoryItem(item)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" || event.key === " ") {
                      handleSelectHistoryItem(item);
                    }
                  }}
                >
                  <div className="history-item-header">
                    <span className="history-language">
                      {item.language}
                    </span>

                    <span className="history-timestamp">
                      {item.timestamp || item.created_at
                        ? new Date(
                          item.timestamp || item.created_at
                        ).toLocaleString()
                        : "Date unavailable"}
                    </span>
                  </div>

                  <pre className="history-code-preview">
                    {item.code.length > 150
                      ? `${item.code.substring(0, 150)}...`
                      : item.code}
                  </pre>
                </div>
              ))}
            </div>
          </section>
        )}
      </div>
    </div>
  );
}

export default App;
