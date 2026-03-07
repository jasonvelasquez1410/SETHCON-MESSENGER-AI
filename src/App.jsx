import React, { useState, useEffect, useRef } from 'react';

const App = () => {
    const [messages, setMessages] = useState([
        { role: 'model', content: "Hello! I'm your digital assistant for Disciple Brew. How can I help you today?" }
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const sendMessage = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMessage = { role: 'user', content: input };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: input,
                    history: messages.map(m => ({ role: m.role, parts: [{ text: m.content }] }))
                })
            });
            const data = await response.json();
            setMessages(prev => [...prev, { role: 'model', content: data.reply }]);
        } catch (error) {
            setMessages(prev => [...prev, { role: 'model', content: "Sorry, I encountered an error. Please make sure the backend is running and your API key is set." }]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-screen bg-gray-100 font-sans">
            <div className="bg-white border-b p-4 shadow-sm font-bold text-lg flex items-center">
                <div className="w-8 h-8 bg-blue-600 rounded-full mr-3 flex items-center justify-center text-white text-xs">DB</div>
                Disciple Brew AI Assistant
            </div>
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.map((m, i) => (
                    <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                        <div className={`max-w-[75%] px-4 py-2 rounded-2xl shadow-sm ${m.role === 'user' ? 'bg-blue-600 text-white rounded-tr-none' : 'bg-white text-gray-800 rounded-tl-none border border-gray-200'}`}>
                            {m.content}
                        </div>
                    </div>
                ))}
                {isLoading && (
                    <div className="flex justify-start">
                        <div className="bg-white text-gray-500 px-4 py-2 rounded-2xl border border-gray-200 italic text-sm">
                            Assistant is typing...
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>
            <form onSubmit={sendMessage} className="p-4 bg-white border-t flex space-x-2">
                <input
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    className="flex-1 bg-gray-100 rounded-full px-5 py-2 outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="Type a message..."
                />
                <button
                    type="submit"
                    disabled={isLoading || !input.trim()}
                    className="bg-blue-600 hover:bg-blue-700 text-white rounded-full px-6 py-2 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    Send
                </button>
            </form>
            <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        body { font-family: 'Inter', sans-serif; }
        .flex { display: flex; }
        .flex-col { flex-direction: column; }
        .h-screen { height: 100vh; }
        .bg-gray-100 { background-color: #f3f4f6; }
        .bg-white { background-color: #ffffff; }
        .border-b { border-bottom-width: 1px; }
        .p-4 { padding: 1rem; }
        .shadow-sm { box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05); }
        .font-bold { font-weight: 700; }
        .text-lg { font-size: 1.125rem; }
        .flex-1 { flex: 1 1 0%; }
        .overflow-y-auto { overflow-y: auto; }
        .space-y-4 > * + * { margin-top: 1rem; }
        .justify-end { justify-content: flex-end; }
        .justify-start { justify-content: flex-start; }
        .max-w-\\[75\\%\\] { max-width: 75%; }
        .px-4 { padding-left: 1rem; padding-right: 1rem; }
        .py-2 { padding-top: 0.5rem; padding-bottom: 0.5rem; }
        .rounded-2xl { border-radius: 1rem; }
        .bg-blue-600 { background-color: #2563eb; }
        .text-white { color: #ffffff; }
        .rounded-tr-none { border-top-right-radius: 0px; }
        .rounded-tl-none { border-top-left-radius: 0px; }
        .text-gray-800 { color: #1f2937; }
        .border { border-width: 1px; }
        .border-gray-200 { border-color: #e5e7eb; }
        .border-t { border-top-width: 1px; }
        .space-x-2 > * + * { margin-left: 0.5rem; }
        .bg-gray-100 { background-color: #f3f4f6; }
        .rounded-full { border-radius: 9999px; }
        .px-5 { padding-left: 1.25rem; padding-right: 1.25rem; }
        .outline-none { outline: 2px solid transparent; outline-offset: 2px; }
        .py-2 { padding-top: 0.5rem; padding-bottom: 0.5rem; }
        .bg-blue-600 { background-color: #2563eb; }
        .text-white { color: #ffffff; }
        .rounded-full { border-radius: 9999px; }
        .px-6 { padding-left: 1.5rem; padding-right: 1.5rem; }
        .transition-colors { transition-property: background-color, border-color, color, fill, stroke; transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1); transition-duration: 150ms; }
        .mr-3 { margin-right: 0.75rem; }
        .w-8 { width: 2rem; }
        .h-8 { height: 2rem; }
        .text-xs { font-size: 0.75rem; }
        .items-center { align-items: center; }
        .justify-center { justify-content: center; }
        .italic { font-style: italic; }
        .text-sm { font-size: 0.875rem; }
        .text-gray-500 { color: #6b7280; }
        .hover\\:bg-blue-700:hover { background-color: #1d4ed8; }
        .disabled\\:opacity-50:disabled { opacity: 0.5; }
        .disabled\\:cursor-not-allowed:disabled { cursor: not-allowed; }
      `}</style>
        </div>
    );
};

export default App;
