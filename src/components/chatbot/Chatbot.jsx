import { useRef, useState } from "react";
import "./Chatbot.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function Chatbot() {
  const [isOpen, setIsOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hi! I'm your portfolio assistant. Ask me about my skills, projects, or experience.",
      sources: [],
    },
  ]);

  const conversationId = useRef(crypto.randomUUID());
  const messagesEndRef = useRef(null);

  async function sendMessage(text = message) {
    const question = text.trim();

    if (!question || loading) return;

    setMessage("");
    setLoading(true);

    setMessages((previous) => [
      ...previous,
      { role: "user", content: question },
      { role: "assistant", content: "", sources: [] },
    ]);

    try {
      const response = await fetch(`${API_URL}/api/chat/stream`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: question,
          conversation_id: conversationId.current,
        }),
      });

      if (!response.ok || !response.body) {
        throw new Error("Unable to connect to chatbot.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      let buffer = "";

      function handleEvent(frame) {
        const dataLine = frame
          .split("\n")
          .find((line) => line.startsWith("data: "));

        if (!dataLine) return;

        const data = JSON.parse(dataLine.slice(6));

        if (data.type === "token") {
          setMessages((previous) => {
            const updated = [...previous];
            const lastMessage = updated[updated.length - 1];

            updated[updated.length - 1] = {
              ...lastMessage,
              content: lastMessage.content + data.content,
            };

            return updated;
          });
        }

        if (data.type === "sources") {
          setMessages((previous) => {
            const updated = [...previous];
            const lastMessage = updated[updated.length - 1];

            updated[updated.length - 1] = {
              ...lastMessage,
              sources: data.sources,
            };

            return updated;
          });
        }

        if (data.type === "error") {
          throw new Error(data.message);
        }
      }

      while (true) {
        const { value, done } = await reader.read();

        buffer += decoder.decode(value || new Uint8Array(), {
          stream: !done,
        });

        const frames = buffer.split(/\r?\n\r?\n/);
        buffer = frames.pop() || "";

        for (const frame of frames) {
          handleEvent(frame);
        }

        if (done) break;
      }

      if (buffer.trim()) {
        handleEvent(buffer);
      }
    } catch (error) {
      setMessages((previous) => {
        const updated = [...previous];
        const lastMessage = updated[updated.length - 1];

        updated[updated.length - 1] = {
          ...lastMessage,
          content: error.message || "Something went wrong. Please try again.",
        };

        return updated;
      });
    } finally {
      setLoading(false);
    }
  }

  function clearChat() {
    conversationId.current = crypto.randomUUID();

    setMessages([
      {
        role: "assistant",
        content: "Chat cleared. What would you like to know about my portfolio?",
        sources: [],
      },
    ]);
  }

  return (
    <div className="chatbot-container">
      {isOpen && (
        <div className="chatbot-window">
          <div className="chatbot-header">
            <div>
              <h3>Portfolio Assistant</h3>
              <span>Ask me anything about my work</span>
            </div>

            <div className="chatbot-header-actions">
              <button onClick={clearChat} title="Clear chat">
                ↻
              </button>

              <button onClick={() => setIsOpen(false)}>
                ×
              </button>
            </div>
          </div>

          <div className="chatbot-messages">
            {messages.map((item, index) => (
              <div
                key={index}
                className={`chat-message ${item.role}`}
              >
                <p>{item.content || (loading && index === messages.length - 1 ? "Thinking..." : "")}</p>

                {item.sources?.length > 0 && (
                  <div className="chatbot-sources">
                    <small>Sources: {item.sources.join(", ")}</small>
                  </div>
                )}
              </div>
            ))}

            <div ref={messagesEndRef} />
          </div>

          <div className="chatbot-input">
            <input
              type="text"
              value={message}
              placeholder="Ask a question..."
              onChange={(event) => setMessage(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter") sendMessage();
              }}
              disabled={loading}
            />

            <button
              onClick={() => sendMessage()}
              disabled={loading || !message.trim()}
            >
              {loading ? "..." : "Send"}
            </button>
          </div>
        </div>
      )}

      <button
        className="chatbot-toggle"
        onClick={() => setIsOpen(!isOpen)}
      >
        {isOpen ? "×" : "💬"}
      </button>
    </div>
  );
}