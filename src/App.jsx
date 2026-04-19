import React, { useState, useEffect, useRef } from 'react';
import Vapi from '@vapi-ai/web';

const vapi = new Vapi('012fbe2f-192f-44f3-a1b3-76db83ce299c');

const App = () => {
    const [view, setView] = useState('demo'); // 'demo' or 'builder'
    const [clientConfig, setClientConfig] = useState(null);
    const [lastEvent, setLastEvent] = useState(0); // FB Webhook activity
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [isCalling, setIsCalling] = useState(false);
    const [vapiStatus, setVapiStatus] = useState('idle');
    const [isThinking, setIsThinking] = useState(false);
    const [vapiError, setVapiError] = useState(null);

    // Admin State
    const [draftContent, setDraftContent] = useState(null);
    const [imageKeyword, setImageKeyword] = useState('technology');
    const [imagePrompt, setImagePrompt] = useState('');
    const [imageSeed, setImageSeed] = useState(null); // Wait for backend
    const [customImageUrl, setCustomImageUrl] = useState('');
    const [conversations, setConversations] = useState([]);
    const [replyingTo, setReplyingTo] = useState(null); // ID of thread being replied to
    const [liveEvents, setLiveEvents] = useState([]); 
    const [isPublishing, setIsPublishing] = useState(false);
    const [searchTerm, setSearchTerm] = useState('');
    const [isRefreshing, setIsRefreshing] = useState(false);
    const [isSaving, setIsSaving] = useState(false);
    const [isDemoMode, setIsDemoMode] = useState(false); // Track if we are in demo mode
    const [selectedPillar, setSelectedPillar] = useState(null); // Track selected marketing pillar
    const [allClients, setAllClients] = useState([]); // NEW: For client switcher
    const [customContext, setCustomContext] = useState(''); // NEW: For tailored posts
    const [apiErrors, setApiErrors] = useState([]); // NEW: Detailed backend errors
    const [hasPageToken, setHasPageToken] = useState(true); // NEW: Token status
    const [leadFilter, setLeadFilter] = useState('all'); // NEW: For filtering leads (all, message, comment, sheet)
    const [tokenStatus, setTokenStatus] = useState('valid'); // NEW: valid, expired, missing, permission_denied
    const [showTokenGuide, setShowTokenGuide] = useState(false); // NEW: Guide for permanent tokens
    const [showMobileGuide, setShowMobileGuide] = useState(false); // NEW: Guide for mobile
    const [viewMode, setViewMode] = useState('list'); // 'list' or 'pipeline' (CRM)
    const [updatingStage, setUpdatingStage] = useState(null); // ID of lead being updated
    const [configError, setConfigError] = useState(null); // NEW: Track config loading failures
    const [weeklyDrafts, setWeeklyDrafts] = useState({}); // NEW: Multi-pillar scheduler
    const [isGeneratingWeekly, setIsGeneratingWeekly] = useState(false);

    // Builder State
    const [builderData, setBuilderData] = useState({
        id: 'new_client',
        business_name: 'Client Name',
        name: 'AI Name',
        color: '#2563eb',
        logo: 'CN',
        knowledge: '',
        primary_services: 'AI & IT Solutions'
    });

    const messagesEndRef = useRef(null);
    const scrollContainerRef = useRef(null);

    const fetchConfig = async () => {
        const adminParams = new URLSearchParams(window.location.search);
        const adminMode = adminParams.get('admin');
        const clientId = adminMode === 'secrethub' ? 'admin' : (adminParams.get('client') || 'default');
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 30000); // 30s timeout for cold starts
            
            const res = await fetch(`/api/config?client=${clientId}`, { signal: controller.signal });
            clearTimeout(timeoutId);
            
            if (!res.ok) throw new Error(`Server returned ${res.status}: ${res.statusText}`);
            
            const theme = await res.json();
            if (theme.is_receptionist_error) {
                console.error("DIAGNOSTIC BACKEND ERROR:", theme);
                setConfigError(`[RECEPTIONIST-ERROR] ${theme.detail}\n\nTraceback:\n${theme.traceback}`);
                return;
            }
            setClientConfig(theme);
            if (theme.last_event) setLastEvent(theme.last_event);
            
            // Diagnostic check for Page Token (will be empty if not set in Vercel)
            if (adminMode === 'secrethub' && !theme.has_page_token) {
                console.warn("ADMIN WARNING: FB_PAGE_ACCESS_TOKEN is not set in Vercel Dashboard!");
            }
            document.title = `${(theme.business_name || theme.name)} - Demo`;

            setMessages([{
                role: 'model',
                content: theme.id === 'default'
                    ? "Hello! I'm your SETHCON AI Assistant. How can I help you today?"
                    : `Hello! I'm your ${theme.business_name || theme.name} AI Assistant. How can I help you today?`
            }]);
        } catch (err) {
            console.error("Failed to fetch config:", err);
            setConfigError(err.message);
        }
    };

    useEffect(() => {
        const params = new URLSearchParams(window.location.search);
        const mode = params.get('mode');
        const admin = params.get('admin');
        if (admin === 'secrethub') {
            setView('admin');
        } else if (mode === 'builder') {
            setView('builder');
            // Prepopulate from URL if present
            const bn = params.get('business_name');
            const ws = params.get('website');
            const fb = params.get('fb');
            if (bn || ws || fb) {
                setBuilderData(prev => ({
                    ...prev,
                    business_name: bn || prev.business_name,
                    id: bn ? bn.toLowerCase().replace(/\s+/g, '_') : prev.id,
                    knowledge: `Website: ${ws || 'N/A'}\nFacebook: ${fb || 'N/A'}`
                }));
            }
            return;
        }

        fetchConfig();

        window.vapi = vapi;
        vapi.on('call-start', () => { setVapiStatus('active'); setIsCalling(true); setVapiError(null); });
        vapi.on('call-end', () => { setVapiStatus('idle'); setIsCalling(false); });
        vapi.on('speech-start', () => setIsThinking(true));
        vapi.on('speech-end', () => setIsThinking(false));
        vapi.on('error', (e) => { setVapiStatus('error'); setVapiError(e.message || "Connection Error"); setIsCalling(false); });
    }, []);

    useEffect(() => {
        if (scrollContainerRef.current) {
            scrollContainerRef.current.scrollTop = scrollContainerRef.current.scrollHeight;
        }
    }, [messages, isLoading]);

    useEffect(() => {
        if (view !== 'admin') return;
        const fetchDraft = async () => {
            try {
                const res = await fetch('/api/draft');
                const data = await res.json();
                if (data.draft) setDraftContent(data.draft);
                if (data.seed) setImageSeed(data.seed);
                if (data.pillar && !selectedPillar) setSelectedPillar(data.pillar);
            } catch (e) { }
        };
        const fetchEvents = async () => {
            try {
                const res = await fetch('/api/events');
                const data = await res.json();
                setLiveEvents(data.events);
            } catch (e) { }
        };

        const fetchWeekly = async () => {
            try {
                const res = await fetch('/api/admin/weekly_drafts');
                const data = await res.json();
                if (data.drafts) setWeeklyDrafts(data.drafts);
            } catch (e) { }
        };
        fetchDraft();
        fetchEvents();
        const fetchKeywords = async () => {
            try {
                const res = await fetch('/api/draft/image_keyword');
                const data = await res.json();
                setImageKeyword(data.keyword);
                const resP = await fetch('/api/draft/image_prompt');
                const dataP = await resP.json();
                setImagePrompt(dataP.prompt);
            } catch (e) { }
        };
        const fetchAllClients = async () => {
            try {
                const res = await fetch('/api/admin/clients');
                const data = await res.json();
                setAllClients(data.clients || []);
            } catch (e) { }
        };
        const fetchConversations = async (manual = false) => {
            if (isDemoMode && !manual) return; // Don't overwrite demo data unless manual refresh
            if (manual) setIsRefreshing(true);
            try {
                const res = await fetch('/api/admin/conversations');
                const data = await res.json();
                setConversations(data.threads || []);
                setApiErrors(data.errors || []);
                setHasPageToken(data.has_page_token !== false);
                if (data.token_status) setTokenStatus(data.token_status);
                if (data.debug_info) window.receptionistDebug = data.debug_info;
            } catch (e) { }
            if (manual) setIsRefreshing(false);
        };
        fetchConfig();
        fetchKeywords();
        fetchAllClients();
        fetchConversations();
        fetchWeekly();

        const interval = setInterval(() => {
            fetchDraft();
            fetchEvents();
            fetchKeywords();
            fetchConversations();
            fetchWeekly();
        }, 8000); // 8s interval for weekly refresh

        const interval = setInterval(() => {
            fetchDraft();
            fetchEvents();
            fetchKeywords();
            fetchConversations();
        }, 5000);

        // Expose to window for manual button
        window.refreshLeads = () => fetchConversations(true);

        return () => clearInterval(interval);
    }, [view, isDemoMode]); // Add isDemoMode to dependencies

    const handleRefresh = async () => {
        setIsDemoMode(false); // Exit demo mode on refresh
        setIsRefreshing(true);
        try {
            const res = await fetch('/api/admin/conversations');
            const data = await res.json();
            setConversations(data.threads || []);
        } catch (e) { }
        setIsRefreshing(false);
    };

    const handlePublish = async () => {
        setIsPublishing(true);
        try {
            const res = await fetch('/api/draft/approve', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ custom_image_url: customImageUrl })
            });
            const data = await res.json();
            if (data.status === 'success') {
                alert("Published to Facebook Timeline!");
                setDraftContent(null);
                setCustomImageUrl('');
            }
        } catch (e) {
            alert("Failed to publish.");
        }
        setIsPublishing(false);
    };

    const handleUpdateStage = async (leadId, newStage) => {
        setUpdatingStage(leadId);
        try {
            const res = await fetch('/api/admin/update_lead_stage', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ lead_id: leadId, stage: newStage })
            });
            if (res.ok) {
                setConversations(prev => prev.map(t => t.id === leadId ? { ...t, stage: newStage } : t));
            }
        } catch (e) {
            console.error("Failed to update stage:", e);
        } finally {
            setUpdatingStage(null);
        }
    };

    const handleManualReply = async (threadId, instruction) => {
        setReplyingTo(threadId);
        try {
            const res = await fetch('/api/admin/manual_reply', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ recipient_id: threadId, instruction: instruction || "Reply professionaly" })
            });
            const data = await res.json();
            if (data.status === 'success') {
                alert("Receptionist sent the reply!");
                if (window.refreshLeads) window.refreshLeads();
            } else {
                const errorMsg = data.error || (data.fb_response?.error?.message) || "Unknown Error";
                // Enhanced check for the (#10) Window error
                if (errorMsg.includes("24 hours") || errorMsg.includes("policy") || errorMsg.includes("window") || errorMsg.includes("100")) {
                    alert(`⚠️ FACEBOOK LIMIT: ${errorMsg}\n\nThis lead is older than 24 hours. Facebook blocks automated replies for old leads unless you have App Review approval.\n\nACTION: Please reply to this user manually using the Facebook Business Suite app instead.`);
                } else {
                    alert(`❌ FAILED: ${errorMsg}`);
                }
            }
        } catch (e) { alert("Failed to send reply: " + e.message); }
        setReplyingTo(null);
    };

    const handleSaveClient = async () => {
        setIsSaving(true);
        try {
            const res = await fetch('/api/admin/save_client', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    client_id: builderData.id.toLowerCase().replace(/\s+/g, '_'), 
                    config: {
                        name: builderData.name,
                        business_name: builderData.business_name,
                        primary_services: builderData.primary_services,
                        brand_color: builderData.color,
                        logo: builderData.logo,
                        voice_avatar: "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300&h=400",
                        vapi_assistant_id: "ce73e028-b7d4-478c-853b-c49221077e58",
                        custom_knowledge: builderData.knowledge
                    }
                })
            });
            const data = await res.json();
            if (data.status === 'success') {
                alert("Client configuration saved successfully!");
            }
        } catch (e) { alert("Failed to save client."); }
        setIsSaving(false);
    };

    const handleSuggestPost = async (context) => {
        setIsLoading(true);
        setDraftContent(null);
        setImageSeed(0); // Hide image placeholder
        setSelectedPillar(context);
        try {
            await fetch('/api/admin/suggest_post', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ context, custom_context: customContext })
            });
        } catch (e) { 
            console.error("Suggestion error:", e);
            setIsLoading(false);
        }
    };

    const handleSyncLeads = async () => {
        setIsRefreshing(true);
        try {
            const res = await fetch('/api/admin/sync_leads');
            const data = await res.json();
            if (data.status === 'success') {
                // Now that the backend merges sheet leads in fetchConversations,
                // we just need to trigger a fresh fetch to see them.
                if (window.refreshLeads) window.refreshLeads();
                alert(`Sync Triggered! Merging ${data.threads?.length || 0} sheet leads.`);
            } else {
                alert("Sync failed: " + (data.error || "Unknown error"));
            }
        } catch (e) { alert("Sync failed: " + e.message); }
        setIsRefreshing(false);
    };

    const switchClient = async (clientId) => {
        try {
            const res = await fetch(`/api/config?client=${clientId}`);
            const theme = await res.json();
            setClientConfig(theme);
            setBuilderData({
                id: theme.id,
                business_name: theme.business_name || '',
                name: theme.name || '',
                color: theme.brand_color || '#2563eb',
                logo: theme.logo || '',
                knowledge: theme.custom_knowledge || '',
                primary_services: theme.primary_services || ''
            });
            alert(`Switched to ${theme.business_name || theme.name}`);
        } catch (e) { alert("Failed to switch client."); }
    };

    const handleGenerateImage = async () => {
        if (!selectedPillar) return;
        setImageSeed(-1); // Special "loading image" state
        try {
            await fetch('/api/admin/generate_image', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ context: selectedPillar })
            });
        } catch (e) { 
            console.error("Image generation error:", e);
            setImageSeed(0);
        }
    };

    const toggleCall = async () => {
        if (isCalling || vapiStatus === 'active') { vapi.stop(); return; }
        try {
            setVapiStatus('calling');
            await vapi.start(clientConfig.vapi_assistant_id);
            setTimeout(() => {
                setVapiStatus(p => (p === 'calling' ? 'idle' : p));
            }, 15000);
        } catch (err) {
            setVapiStatus('error');
            setVapiError(err.message || "Failed to start call");
        }
    };

    const sendMessage = async (e) => {
        e.preventDefault();
        const messageContent = input.trim();
        if (!messageContent) return;
        
        const userMessage = { role: 'user', content: messageContent };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: messageContent,
                    client_id: clientConfig.id,
                    history: messages.map(m => ({ role: m.role, content: m.content }))
                })
            });
            const data = await res.json();
            let replyText = data.reply || "Receptionist is here but had trouble generating text. Try again?";
            if (data.error) replyText = `⚠️ Dual-AI Failure\n\nReason: ${data.error}`;
            setMessages(prev => [...prev, { role: 'model', content: replyText }]);
        } catch (err) {
            setMessages(prev => [...prev, { role: 'model', content: "⚠️ Connection Error: Please refresh and try again." }]);
        } finally {
            setIsLoading(false);
        }
    };

    if (!clientConfig && view !== 'builder') {
        return (
            <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', backgroundColor: '#f8fafc', fontFamily: 'Inter, sans-serif' }}>
                <div style={{ textAlign: 'center', maxWidth: '400px', padding: '20px' }}>
                    {configError ? (
                        <>
                            <div style={{ fontSize: '48px', marginBottom: '20px' }}>⚠️</div>
                            <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#be123c', marginBottom: '10px' }}>Connection Error</div>
                            <div style={{ fontSize: '14px', color: '#64748b', marginBottom: '20px' }}>{configError}</div>
                            <button 
                                onClick={() => { setConfigError(null); fetchConfig(); }}
                                style={{ padding: '10px 20px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '8px', fontWeight: 'bold', cursor: 'pointer' }}
                            >
                                🔄 Retry Connection
                            </button>
                        </>
                    ) : (
                        <>
                            <div className="spinner" style={{ border: '4px solid #f3f3f3', borderTop: '4px solid #3b82f6', borderRadius: '50%', width: '40px', height: '40px', animation: 'spin 1s linear infinite', margin: '0 auto 20px auto' }}></div>
                            <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#1e293b' }}>Initializing Digital Receptionist...</div>
                            <div style={{ fontSize: '12px', color: '#64748b', marginTop: '8px' }}>Authenticating Sethcon Systems</div>
                        </>
                    )}
                </div>
            </div>
        );
    }

    if (view === 'admin') {
        return (
            <div className="admin-root" style={{ backgroundColor: '#f0fdf4', minHeight: '100vh', display: 'flex', flexDirection: 'column', fontFamily: 'Inter, sans-serif', overflowX: 'hidden' }}>
                <header className="admin-header" style={{ backgroundColor: '#065f46', color: 'white', padding: '15px 30px', fontWeight: 'bold', fontSize: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
                        <div style={{ display: 'flex', flexDirection: 'column' }}>
                            <div>🛡️ SETHCON Admin Hub</div>
                            <div style={{ fontSize: '9px', fontWeight: 'normal', opacity: 0.7 }}>Build: {clientConfig?.version || 'V24.3_STABLE'}</div>
                        </div>
                        <div style={{ display: 'flex', gap: '8px' }}>
                            <div style={{ fontSize: '11px', backgroundColor: clientConfig?.has_page_token ? '#10b981' : '#ef4444', color: 'white', padding: '2px 8px', borderRadius: '4px' }}>
                                {clientConfig?.has_page_token ? '● FB Connected' : '○ FB Disconnected'}
                            </div>
                            <div style={{ fontSize: '11px', backgroundColor: 'rgba(255,255,255,0.1)', color: 'white', padding: '2px 8px', borderRadius: '4px', border: '1px solid rgba(255,255,255,0.2)' }}>
                                📡 Status: {lastEvent > 0 ? `Listening (Active ${Math.floor((Date.now()/1000 - lastEvent)/60)}m ago)` : 'Idle/Searching'}
                            </div>
                        </div>
                    </div>
                    
                    {/* CLIENT SELECTOR */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <select 
                            onChange={(e) => switchClient(e.target.value)}
                            value={clientConfig?.id || 'default'}
                            style={{ padding: '4px 10px', borderRadius: '6px', border: '1px solid rgba(255,255,255,0.2)', backgroundColor: 'rgba(255,255,255,0.1)', color: 'white', fontSize: '12px', cursor: 'pointer', outline: 'none' }}
                        >
                            <option value="" disabled style={{ color: '#000' }}>Switch Client...</option>
                            {allClients.map(c => (
                                <option key={c.id} value={c.id} style={{ color: '#000' }}>{c.name}</option>
                            ))}
                        </select>
                        <div style={{ fontSize: '14px', fontWeight: 'normal' }}>Live Control Panel</div>
                    </div>
                    <button 
                        onClick={() => setShowMobileGuide(true)}
                        style={{ padding: '6px 12px', backgroundColor: '#fbbf24', color: '#78350f', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: 'pointer' }}
                    >📱 Use as Mobile App</button>
                </header>
                
                <div className="admin-main-container" style={{ display: 'flex', flex: 1, padding: '20px', gap: '20px', maxWidth: '1200px', margin: '0 auto', width: '100%', boxSizing: 'border-box', flexWrap: 'wrap' }}>
                    {/* Left: Draft Preview */}
                    <div className="admin-card" style={{ flex: 1, backgroundColor: 'white', borderRadius: '12px', padding: '30px', boxShadow: '0 4px 6px rgba(0,0,0,0.05)', display: 'flex', flexDirection: 'column', minWidth: 0 }}>
                        <h2 style={{ fontSize: '24px', fontWeight: '800', marginBottom: '20px', color: '#064e3b', display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                            <span>📝 Final Post Preview</span>
                            <span style={{ fontSize: '12px', backgroundColor: draftContent ? '#dcfce7' : '#fef3c7', color: draftContent ? '#166534' : '#92400e', padding: '4px 8px', borderRadius: '99px', fontWeight: 'normal' }}>
                                {draftContent ? 'Ready to Publish' : '✨ AI Strategy in Progress...'}
                            </span>
                        </h2>
                        
                        {/* THE VISUAL PREVIEW BOX */}
                        <div style={{ backgroundColor: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '12px', overflow: 'hidden', marginBottom: '20px', position: 'relative' }}>
                            {/* TEXT DRAFT (Shows first) */}
                            <div style={{ padding: '20px', whiteSpace: 'pre-wrap', fontSize: '15px', lineHeight: '1.6', color: '#1e293b', borderBottom: '1px solid #f1f5f9' }}>
                                {draftContent ? (
                                    draftContent
                                ) : (
                                    <div style={{ textAlign: 'center', padding: '20px' }}>
                                        <div className="spinner" style={{ border: '4px solid #f3f3f3', borderTop: '4px solid #3b82f6', borderRadius: '50%', width: '30px', height: '30px', animation: 'spin 1s linear infinite', margin: '0 auto 10px auto' }}></div>
                                        <span style={{color: '#94a3b8', fontStyle: 'italic'}}>Receptionist is preparing today's {new Date().toLocaleDateString('en-US', { weekday: 'long' })} focus draft...</span>
                                    </div>
                                )}
                            </div>

                            {/* OPTIONAL IMAGE PREVIEW */}
                            {(imageSeed > 0 || customImageUrl) && (
                                <div style={{ height: '250px', backgroundColor: '#e2e8f0', position: 'relative', overflow: 'hidden' }}>
                                    {customImageUrl ? (
                                        customImageUrl.match(/\.(mp4|webm|ogg)$/i) || customImageUrl.startsWith('data:video') ? (
                                            <video src={customImageUrl} controls style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                                        ) : (
                                            <img src={customImageUrl} alt="Manual Media" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                                        )
                                    ) : (
                                        <img 
                                            src={`https://loremflickr.com/800/600/${encodeURIComponent(imageKeyword || 'technology')}?lock=${imageSeed}`} 
                                            alt="AI Suggestion" 
                                            style={{ width: '100%', height: '100%', objectFit: 'cover' }} 
                                        />
                                    )}
                                    <div style={{ position: 'absolute', top: '10px', left: '10px', backgroundColor: 'rgba(0,0,0,0.6)', color: 'white', padding: '4px 10px', borderRadius: '4px', fontSize: '10px', fontWeight: 'bold' }}>
                                        {customImageUrl ? '📤 Final Media' : `🤖 Suggested Visual: ${imageKeyword}`}
                                    </div>
                                </div>
                            )}

                            {imageSeed === -1 && (
                                <div style={{ height: '200px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', backgroundColor: '#f1f5f9' }}>
                                    <div className="spinner" style={{ border: '3px solid #cbd5e1', borderTop: '3px solid #3b82f6', borderRadius: '50%', width: '24px', height: '24px', animation: 'spin 1s linear infinite', marginBottom: '10px' }}></div>
                                    <span style={{ fontSize: '12px', color: '#64748b' }}>Receptionist is selecting the perfect AI visual...</span>
                                </div>
                            )}

                            {/* VISUAL SELECTION HUB (Shows after text is ready) */}
                            {draftContent && !customImageUrl && imageSeed === 0 && (
                                <div style={{ padding: '20px', backgroundColor: '#f0f9ff', textAlign: 'center', borderTop: '1px solid #bae6fd' }}>
                                    <p style={{ fontSize: '13px', color: '#0369a1', marginBottom: '15px', fontWeight: 'bold' }}>✨ Post text is ready! Would you like to add a visual?</p>
                                    <div style={{ display: 'flex', gap: '10px', justifyContent: 'center' }}>
                                        <button 
                                            onClick={handleGenerateImage}
                                            style={{ padding: '10px 15px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '6px', fontSize: '13px', fontWeight: 'bold', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '5px' }}
                                        >
                                            🤖 Add AI Generated Image
                                        </button>
                                        <button 
                                            onClick={() => document.getElementById('media-upload').click()}
                                            style={{ padding: '10px 15px', backgroundColor: '#0f172a', color: 'white', border: 'none', borderRadius: '6px', fontSize: '13px', fontWeight: 'bold', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '5px' }}
                                        >
                                            📤 Upload Manual Media
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* MEDIA MANAGEMENT */}
                        <div style={{ marginBottom: '20px', display: 'flex', gap: '10px', alignItems: 'flex-end' }}>
                            <div style={{ flex: 1 }}>
                                <label style={{ fontSize: '12px', fontWeight: 'bold', color: '#1e293b', marginBottom: '8px', display: 'block' }}>
                                    🔗 Custom Media URL (Optional)
                                </label>
                                <input 
                                    type="text"
                                    value={customImageUrl}
                                    onChange={(e) => setCustomImageUrl(e.target.value)}
                                    placeholder="Paste Image/Video URL to override AI suggestion..."
                                    style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px' }}
                                />
                            </div>
                            <div style={{ flexShrink: 0 }}>
                                <input 
                                    type="file" 
                                    id="media-upload" 
                                    accept="image/*,video/*" 
                                    style={{ display: 'none' }} 
                                    onChange={(e) => {
                                        const file = e.target.files[0];
                                        if (file) {
                                            const reader = new FileReader();
                                            reader.onloadend = () => setCustomImageUrl(reader.result);
                                            reader.readAsDataURL(file);
                                        }
                                    }}
                                />
                                <button 
                                    onClick={() => document.getElementById('media-upload').click()}
                                    style={{ padding: '10px 15px', backgroundColor: '#0f172a', color: 'white', border: 'none', borderRadius: '6px', fontSize: '13px', fontWeight: 'bold', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '5px' }}
                                >
                                    📤 Upload Manual Media
                                </button>
                            </div>
                            {customImageUrl && (
                                <button onClick={() => setCustomImageUrl('')} style={{ padding: '10px', color: '#ef4444', border: 'none', background: 'none', cursor: 'pointer', fontSize: '18px' }}>✕</button>
                              {/* WEEKLY BLUEPRINT PLANNER */}
                        <div style={{ marginTop: '5px', padding: '15px', backgroundColor: '#fdfcfe', border: '1px solid #c084fc', borderRadius: '12px', marginBottom: '15px' }}>
                            <div style={{ fontSize: '14px', fontWeight: '800', color: '#7e22ce', marginBottom: '12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                    <span>🗓️ WEEKLY MARKETING BLUEPRINT</span>
                                    <span style={{ fontSize: '10px', backgroundColor: '#f3e8ff', color: '#7e22ce', padding: '2px 8px', borderRadius: '10px' }}>7 Pillars</span>
                                </div>
                                <button 
                                    onClick={async () => {
                                        setIsGeneratingWeekly(true);
                                        await fetch('/api/admin/weekly_drafts'); // Triggers generation
                                        setTimeout(() => setIsGeneratingWeekly(false), 2000);
                                    }}
                                    disabled={isGeneratingWeekly}
                                    style={{ fontSize: '10px', border: 'none', background: 'none', color: '#9333ea', cursor: 'pointer', textDecoration: 'underline', fontWeight: 'bold' }}
                                >
                                    {isGeneratingWeekly ? '✨ Generating...' : '🔄 Refresh All Pillars'}
                                </button>
                            </div>
                            
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '300px', overflowY: 'auto', paddingRight: '5px' }} className="scrollbar-hidden">
                                {[
                                    { id: '25k_promo', label: '🤖 AI & Tech Expo', icon: '⚡' },
                                    { id: 'security', label: '🛡️ CCTV & Security', icon: '👁️' },
                                    { id: 'it_solutions', label: '🔌 IT Infra Solutions', icon: '🏢' },
                                    { id: 'cabling', label: '🏗️ Structured Cabling', icon: '🧵' },
                                    { id: 'hr_services', label: '👔 HR & Staffing', icon: '🤝' },
                                    { id: 'trending', label: '🔥 Future Trends', icon: '🚀' },
                                    { id: 'general', label: '🏢 Receptionist Excellence', icon: '🌟' }
                                ].map(pillar => {
                                    const draft = weeklyDrafts[pillar.id];
                                    const isSelected = selectedPillar === pillar.id;
                                    return (
                                        <div 
                                            key={pillar.id}
                                            onClick={() => {
                                                setSelectedPillar(pillar.id);
                                                if (draft) {
                                                    setDraftContent(draft.draft);
                                                    setImageSeed(draft.seed);
                                                    setImageKeyword(draft.keyword);
                                                } else {
                                                    handleSuggestPost(pillar.id);
                                                }
                                            }}
                                            style={{ 
                                                padding: '10px', 
                                                borderRadius: '10px', 
                                                backgroundColor: isSelected ? '#faf5ff' : 'white', 
                                                border: isSelected ? '2px solid #a855f7' : '1px solid #f3e8ff',
                                                cursor: 'pointer',
                                                transition: 'all 0.2s',
                                                display: 'flex',
                                                alignItems: 'center',
                                                gap: '12px'
                                            }}
                                        >
                                            <div style={{ fontSize: '20px' }}>{pillar.icon}</div>
                                            <div style={{ flex: 1 }}>
                                                <div style={{ fontSize: '12px', fontWeight: '800', color: isSelected ? '#7e22ce' : '#4b5563' }}>{pillar.label}</div>
                                                <div style={{ fontSize: '10px', color: '#94a3b8', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '180px' }}>
                                                    {draft ? draft.draft : 'Waiting for AI strategy...'}
                                                </div>
                                            </div>
                                            <div style={{ fontSize: '10px', fontWeight: 'bold', color: draft ? '#10b981' : '#f59e0b' }}>
                                                {draft ? '✅ READY' : '⏳ PENDING'}
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                            
                            {/* CUSTOM CONTEXT INPUT */}
                            <div style={{ marginTop: '12px', display: 'flex', gap: '8px' }}>
                                <input 
                                    type="text" 
                                    placeholder="Add specific context (e.g. CDO Solar Branch)..." 
                                    value={customContext}
                                    onChange={(e) => setCustomContext(e.target.value)}
                                    style={{ flex: 1, padding: '8px 12px', borderRadius: '6px', border: '1px solid #e9d5ff', fontSize: '11px', outline: 'none' }}
                                />
                                <button 
                                    onClick={() => handleSuggestPost(selectedPillar || 'trending')}
                                    style={{ padding: '8px 12px', backgroundColor: '#7c3aed', color: 'white', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: 'pointer' }}
                                >🎨 Re-Tailor</button>
                            </div>
                        </div>
��� Trending</button>
                            </div>
                        </div>
                        
                        <div style={{ marginTop: '20px' }}>
                            <button 
                                onClick={handlePublish}
                                disabled={!draftContent || isPublishing}
                                style={{ width: '100%', padding: '15px', backgroundColor: draftContent && !isPublishing ? '#10b981' : '#cbd5e1', color: 'white', border: 'none', borderRadius: '8px', fontSize: '18px', fontWeight: 'bold', cursor: draftContent && !isPublishing ? 'pointer' : 'not-allowed', transition: 'background-color 0.2s', boxShadow: '0 4px 6px rgba(16, 185, 129, 0.2)' }}
                            >
                                {isPublishing ? 'Publishing...' : '🚀 Approve & Publish to Facebook Wall'}
                            </button>
                        </div>
                    </div>

                    {/* Right: Chat UI */}
                    <div className="admin-chat-container" style={{ width: '100%', maxWidth: '350px', flexGrow: 1, height: '400px', flexShrink: 0, backgroundColor: 'white', border: '1px solid #e2e8f0', borderRadius: '12px', boxShadow: '0 4px 6px rgba(0,0,0,0.05)', display: 'flex', flexDirection: 'column', overflow: 'hidden', minWidth: 0 }}>
                        <div style={{ backgroundColor: '#0f172a', color: 'white', padding: '15px', fontWeight: 'bold', textAlign: 'center', fontSize: '16px' }}>
                            🤖 Receptionist Command Chat
                        </div>
                        <div ref={scrollContainerRef} className="scrollbar-hidden" style={{ flex: 1, padding: '15px', overflowY: 'auto', backgroundColor: '#f8fafc', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                            {messages.map((m, i) => (
                                <div key={i} style={{ display: 'flex', justifyContent: m.role === 'user' ? 'flex-end' : 'flex-start' }}>
                                    <div style={{ maxWidth: '85%', padding: '10px 14px', borderRadius: '12px', fontSize: '13px', lineHeight: '1.4', backgroundColor: m.role === 'user' ? '#0f172a' : 'white', color: m.role === 'user' ? 'white' : '#1e293b', border: m.role === 'user' ? 'none' : '1px solid #e2e8f0', whiteSpace: 'pre-wrap' }}>
                                        {m.content}
                                    </div>
                                </div>
                            ))}
                            {isLoading && <div style={{ fontSize: '11px', color: '#94a3b8', fontStyle: 'italic', marginLeft: '10px' }}>Receptionist is typing...</div>}
                            <div ref={messagesEndRef} />
                        </div>
                        <form onSubmit={sendMessage} style={{ display: 'flex', padding: '15px', borderTop: '1px solid #e2e8f0', backgroundColor: 'white' }}>
                            <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type /draft_post or ask for changes..." style={{ flex: 1, padding: '10px 15px', borderRadius: '20px', border: '1px solid #cbd5e1', outline: 'none', fontSize: '13px' }} disabled={isLoading} />
                            <button type="submit" style={{ marginLeft: '10px', padding: '10px 20px', borderRadius: '20px', backgroundColor: '#0f172a', color: 'white', border: 'none', fontWeight: 'bold', cursor: 'pointer' }} disabled={isLoading}>Send</button>
                        </form>
                    </div>
                </div>

                {/* BOTTOM ROW: LEAD INBOX & ENGAGEMENT */}
                <div className="admin-main-container" style={{ display: 'flex', padding: '0 20px 20px 20px', gap: '20px', maxWidth: '1200px', margin: '0 auto', width: '100%', boxSizing: 'border-box', flexWrap: 'wrap' }}>
                    
                    
                    {/* LEFT: TARGETED LEAD INBOX */}
                    <div className="admin-lead-tracker" style={{ flex: 1.5, backgroundColor: 'white', borderRadius: '12px', padding: '25px', boxShadow: '0 4px 6px rgba(0,0,0,0.05)', minWidth: 0 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px', flexWrap: 'wrap', gap: '10px' }}>
                            <h2 style={{ fontSize: '18px', display: 'flex', alignItems: 'center', gap: '10px', color: '#1e293b', margin: 0 }}>📥 Unified Lead Tracker <span style={{ fontSize: '12px', padding: '2px 10px', backgroundColor: '#dbeafe', color: '#1e40af', borderRadius: '20px' }}>{conversations.length} identified</span></h2>
                            <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                                <div style={{ display: 'flex', backgroundColor: '#f1f5f9', borderRadius: '8px', padding: '2px' }}>
                                    <button 
                                        onClick={() => setViewMode('list')}
                                        style={{ padding: '4px 12px', borderRadius: '6px', fontSize: '11px', border: 'none', fontWeight: 'bold', cursor: 'pointer', backgroundColor: viewMode === 'list' ? 'white' : 'transparent', color: viewMode === 'list' ? '#1e40af' : '#64748b', boxShadow: viewMode === 'list' ? '0 1px 2px rgba(0,0,0,0.05)' : 'none' }}
                                    >📋 List</button>
                                    <button 
                                        onClick={() => setViewMode('pipeline')}
                                        style={{ padding: '4px 12px', borderRadius: '6px', fontSize: '11px', border: 'none', fontWeight: 'bold', cursor: 'pointer', backgroundColor: viewMode === 'pipeline' ? 'white' : 'transparent', color: viewMode === 'pipeline' ? '#1e40af' : '#64748b', boxShadow: viewMode === 'pipeline' ? '0 1px 2px rgba(0,0,0,0.05)' : 'none' }}
                                    >📊 Pipeline</button>
                                </div>
                                <button 
                                    onClick={fetchConfig}
                                    style={{ padding: '5px 10px', backgroundColor: 'white', border: '1px solid #e2e8f0', borderRadius: '6px', fontSize: '12px', cursor: 'pointer', color: '#475569' }}
                                >🔄 Refresh</button>
                                <button 
                                    onClick={handleSyncLeads}
                                    style={{ padding: '5px 10px', backgroundColor: '#10b981', border: 'none', borderRadius: '6px', fontSize: '12px', cursor: 'pointer', color: 'white', fontWeight: 'bold' }}
                                >📊 Sync</button>
                            </div>
                            <input 
                                type="text"
                                placeholder="🔍 Search name..."
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                                style={{ padding: '6px 12px', borderRadius: '8px', border: '1px solid #e2e8f0', fontSize: '12px', width: '150px' }}
                            />
                        </div>
                        
                        {/* QUICK GUIDE SECTION */}
                        <div style={{ 
                            backgroundColor: '#eff6ff', 
                            border: '2px solid #3b82f6', 
                            borderRadius: '12px', 
                            padding: '15px', 
                            marginBottom: '20px',
                            boxShadow: '0 4px 6px rgba(59, 130, 246, 0.1)'
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
                                <span style={{ fontSize: '18px' }}>🏹</span>
                                <strong style={{ color: '#1e40af', fontSize: '14px' }}>Digital Receptionist Quick Guide</strong>
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', fontSize: '11px', color: '#1e3a8a' }}>
                                <div style={{ backgroundColor: '#fff', padding: '10px', borderRadius: '8px', border: '1px solid #dbeafe' }}>
                                    <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>🎯 Follow-up / 💬 DM</div>
                                    <div>Consultative greeting & technical requirement gathering.</div>
                                </div>
                                <div style={{ backgroundColor: '#fff', padding: '10px', borderRadius: '8px', border: '1px solid #dbeafe' }}>
                                    <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>🚀 Engage (Promo)</div>
                                    <div>Push the ₱25,000 AI Flagship offer & demo.</div>
                                </div>
                            </div>
                            <div style={{ marginTop: '10px', padding: '8px', backgroundColor: '#fff7ed', border: '1px solid #ffedd5', borderRadius: '8px', fontSize: '10px', color: '#9a3412' }}>
                                <strong>💡 THE PUBLIC + PM RULE:</strong> Manual replies to <b>Comments</b> trigger a Public Post AND a Private Message simultaneously for max visibility!
                            </div>
                        </div>
                        
                        <div style={{ display: 'flex', gap: '8px', marginBottom: '15px', flexWrap: 'wrap' }}>
                             <div style={{ 
                                padding: '4px 10px', 
                                borderRadius: '4px', 
                                fontSize: '11px', 
                                backgroundColor: tokenStatus === 'valid' ? '#dcfce7' : '#fee2e2', 
                                color: tokenStatus === 'valid' ? '#166534' : '#991b1b', 
                                fontWeight: 'bold', 
                                border: `1px solid ${tokenStatus === 'valid' ? '#bbf7d0' : '#fecaca'}`,
                                cursor: tokenStatus === 'expired' ? 'pointer' : 'default'
                            }}
                            onClick={() => { if(tokenStatus === 'expired') setShowTokenGuide(true); }}
                            >
                                🔑 Meta Token: {tokenStatus === 'valid' ? 'Active' : tokenStatus === 'expired' ? 'SESSION EXPIRED (Click to Fix)' : tokenStatus.toUpperCase()}
                            </div>
                            <div style={{ padding: '4px 10px', borderRadius: '4px', fontSize: '11px', backgroundColor: apiErrors.length === 0 ? '#dcfce7' : '#fef9c3', color: apiErrors.length === 0 ? '#166534' : '#854d0e', fontWeight: 'bold', border: `1px solid ${apiErrors.length === 0 ? '#bbf7d0' : '#fef08a'}` }}>
                                📡 Sync Status: {apiErrors.length === 0 ? 'Connected' : 'Warning'}
                            </div>
                            <div style={{ padding: '4px 10px', borderRadius: '4px', fontSize: '11px', backgroundColor: clientConfig?.ai_status === 'healthy' ? '#dcfce7' : '#fee2e2', color: clientConfig?.ai_status === 'healthy' ? '#166534' : '#991b1b', fontWeight: 'bold', border: `1px solid ${clientConfig?.ai_status === 'healthy' ? '#bbf7d0' : '#fecaca'}` }}>
                                🤖 AI Status: {clientConfig?.ai_status === 'healthy' ? 'Healthy' : clientConfig?.ai_status === 'config_error' ? 'Quota Exhausted / Error' : (clientConfig?.ai_status || 'Checking...').toUpperCase()}
                            </div>
                            {apiErrors.map((err, i) => (
                                <div key={i} style={{ padding: '4px 10px', borderRadius: '4px', fontSize: '10px', backgroundColor: '#fff1f2', color: '#be123c', border: '1px solid #fecdd3' }}>
                                    ⚠️ {err}
                                </div>
                            ))}
                        </div>
                        
                        {/* LEAD TYPE FILTER BUTTONS */}
                        <div style={{ display: 'flex', gap: '5px', marginBottom: '15px' }}>
                            {['all', 'message', 'comment', 'sheet'].map(type => (
                                <button 
                                    key={type}
                                    onClick={() => setLeadFilter(type)}
                                    style={{ 
                                        padding: '4px 10px', 
                                        borderRadius: '6px', 
                                        fontSize: '10px', 
                                        fontWeight: 'bold',
                                        backgroundColor: leadFilter === type ? '#1e40af' : 'white',
                                        color: leadFilter === type ? 'white' : '#64748b',
                                        border: '1px solid #e2e8f0',
                                        cursor: 'pointer',
                                        textTransform: 'capitalize'
                                    }}
                                >
                                    {type}
                                </button>
                            ))}
                        </div>
                        

                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxHeight: '500px', overflowY: 'auto', paddingRight: '5px' }}>
                            {conversations.filter(t => t.customer_name.toLowerCase().includes(searchTerm.toLowerCase())).length === 0 ? (
                                <div style={{ padding: '40px', textAlign: 'center', backgroundColor: '#f8fafc', border: '1px dashed #cbd5e1', borderRadius: '12px' }}>
                                    <div style={{ fontSize: '32px', marginBottom: '15px' }}>{searchTerm ? '🔎' : '📭'}</div>
                                    <div style={{ color: '#64748b', fontWeight: 'bold', marginBottom: '5px' }}>
                                        {searchTerm ? 'No leads match your search' : 'Your Lead Tracker is ready'}
                                    </div>
                                    <div style={{ color: '#94a3b8', fontSize: '12px', marginBottom: '25px' }}>
                                        {searchTerm ? 'Try a different name or ID.' : 'Receptionist is listening for Facebook messages and comments. Sync your sheets to pull historical leads.'}
                                    </div>
                                    
                                    {apiErrors.length > 0 && (
                                        <div style={{ backgroundColor: '#fff7ed', border: '1px solid #ffedd5', padding: '15px', borderRadius: '8px', marginBottom: '20px', textAlign: 'left', fontSize: '12px', color: '#9a3412' }}>
                                            <strong>⚠️ Connection Issues Detected:</strong>
                                            <ul style={{ margin: '8px 0 0 0', paddingLeft: '20px' }}>
                                                {apiErrors.map((err, idx) => <li key={idx}>{err}</li>)}
                                                {!hasPageToken && <li>Facebook Page Token is missing or invalid.</li>}
                                            </ul>
                                        </div>
                                    )}

                                    <button 
                                        onClick={() => {
                                            setIsDemoMode(true);
                                            setConversations([{
                                                id: 'demo_123',
                                                type: 'comment',
                                                customer_name: 'Jane Doe (Demo Lead)',
                                                customer_id: '123456789',
                                                last_message: 'Hi, I saw your 25k AI Promo. Is it still available?',
                                                history: [
                                                    { from: 'Client', text: 'hi' },
                                                    { from: 'Client', text: 'I saw your 25k AI Promo. Is it still available?' }
                                                ],
                                                updated_time: new Date().toISOString(),
                                                unread: true
                                            }]);
                                        }}
                                        style={{ padding: '12px 24px', backgroundColor: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', fontSize: '14px', fontWeight: 'bold', cursor: 'pointer', boxShadow: '0 4px 6px rgba(37, 99, 235, 0.2)' }}
                                    >✨ Click here to see the Buttons & History (Demo Mode)</button>
                                </div>
                            ) : (
                                viewMode === 'pipeline' ? (
                                    <div style={{ display: 'flex', gap: '15px', overflowX: 'auto', paddingBottom: '15px', minHeight: '500px' }}>
                                        {['DISCOVERED', 'QUALIFIED', 'CONTACTED', 'WON'].map(stage => (
                                            <div key={stage} style={{ minWidth: '280px', flex: 1, backgroundColor: '#f1f5f9', borderRadius: '12px', padding: '12px', border: '1px solid #e2e8f0', display: 'flex', flexDirection: 'column' }}>
                                                <div style={{ fontWeight: '800', fontSize: '11px', marginBottom: '12px', display: 'flex', justifyContent: 'space-between', color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                                                    <span>{stage === 'DISCOVERED' ? '🆕' : stage === 'QUALIFIED' ? '⭐' : stage === 'CONTACTED' ? '📞' : '🏆'} {stage}</span>
                                                    <span style={{ backgroundColor: '#fff', padding: '1px 8px', borderRadius: '10px', fontSize: '10px' }}>{conversations.filter(c => (c.stage || 'DISCOVERED') === stage).length}</span>
                                                </div>
                                                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', overflowY: 'auto', flex: 1 }}>
                                                    {conversations
                                                        .filter(c => (c.stage || 'DISCOVERED') === stage)
                                                        .filter(t => t.customer_name.toLowerCase().includes(searchTerm.toLowerCase()))
                                                        .map(thread => (
                                                            <div key={thread.id} style={{ backgroundColor: 'white', padding: '12px', borderRadius: '10px', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                                                                <div style={{ fontWeight: 'bold', fontSize: '13px', color: '#1e293b', marginBottom: '4px' }}>{thread.customer_name}</div>
                                                                <div style={{ fontSize: '10px', color: '#64748b', marginBottom: '10px', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden', minHeight: '30px' }}>
                                                                    {thread.last_message || "No message history"}
                                                                </div>
                                                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                                                    <button onClick={() => { setViewMode('list'); setSearchTerm(thread.customer_name); }} style={{ border: 'none', background: 'none', color: '#3b82f6', fontSize: '10px', fontWeight: 'bold', cursor: 'pointer', padding: 0 }}>Review ↗</button>
                                                                    <select 
                                                                        value={thread.stage || 'DISCOVERED'} 
                                                                        onChange={(e) => handleUpdateStage(thread.id, e.target.value)}
                                                                        style={{ fontSize: '9px', border: '1px solid #cbd5e1', borderRadius: '4px', backgroundColor: '#f8fafc', fontWeight: 'bold' }}
                                                                    >
                                                                        <option value="DISCOVERED">🆕</option>
                                                                        <option value="QUALIFIED">⭐</option>
                                                                        <option value="CONTACTED">📞</option>
                                                                        <option value="WON">🏆</option>
                                                                    </select>
                                                                </div>
                                                            </div>
                                                        ))}
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                ) : (
                                    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxHeight: '500px', overflowY: 'auto', paddingRight: '5px' }}>
                                        {conversations
                                            .filter(t => t.customer_name.toLowerCase().includes(searchTerm.toLowerCase()))
                                            .filter(t => leadFilter === 'all' || t.type === leadFilter)
                                            .map(thread => (
                                            <div key={thread.id} style={{ display: 'flex', flexDirection: 'column', padding: '15px', backgroundColor: '#f8fafc', borderRadius: '10px', border: '1px solid #e2e8f0' }}>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '10px' }}>
                                                    <div>
                                                        <div style={{ fontWeight: 'bold', fontSize: '14px', color: '#1e293b' }}>{thread.customer_name}</div>
                                                        <div style={{ fontSize: '11px', color: '#94a3b8' }}>ID: {thread.customer_id} <button onClick={() => { navigator.clipboard.writeText(thread.customer_id); alert("ID Copied!"); }} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}>📋</button></div>
                                                    </div>
                                                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '5px' }}>
                                                        <div style={{ fontSize: '10px', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '4px' }}>
                                                            {new Date(thread.updated_time).toLocaleDateString()}
                                                            {(() => {
                                                                const lastInteraction = new Date(thread.updated_time);
                                                                const hoursSince = (new Date() - lastInteraction) / (1000 * 60 * 60);
                                                                if (hoursSince > 24) {
                                                                    return (
                                                                        <span title="Facebook 24h Window Expired. Use Business Suite app to reply." style={{ cursor: 'help' }}>
                                                                            ⚠️ <span style={{ color: '#ef4444', fontWeight: '800', backgroundColor: '#fee2e2', padding: '1px 5px', borderRadius: '4px' }}>EXPIRED</span>
                                                                        </span>
                                                                    );
                                                                }
                                                                return <span style={{ color: '#10b981', fontWeight: 'bold' }}>● Active</span>;
                                                            })()}
                                                        </div>
                                                        <div style={{ display: 'flex', gap: '5px' }}>
                                                            {thread.status && (
                                                                <div style={{ 
                                                                    fontSize: '9px', 
                                                                    fontWeight: 'bold', 
                                                                    padding: '2px 8px', 
                                                                    borderRadius: '4px', 
                                                                    backgroundColor: thread.status === 'HOT' ? '#fecaca' : thread.status === 'WARM' ? '#fef9c3' : '#e2e8f0',
                                                                    color: thread.status === 'HOT' ? '#991b1b' : thread.status === 'WARM' ? '#854d0e' : '#475569',
                                                                    border: `1px solid ${thread.status === 'HOT' ? '#fca5a5' : thread.status === 'WARM' ? '#fde68a' : '#cbd5e1'}`
                                                                }}>
                                                                    🔥 {thread.status}
                                                                </div>
                                                            )}
                                                            <select 
                                                                value={thread.stage || 'DISCOVERED'} 
                                                                onChange={(e) => handleUpdateStage(thread.id, e.target.value)}
                                                                disabled={updatingStage === thread.id}
                                                                style={{ 
                                                                    fontSize: '9px', 
                                                                    padding: '1px 5px', 
                                                                    borderRadius: '4px', 
                                                                    border: '1px solid #e2e8f0', 
                                                                    backgroundColor: (thread.stage === 'WON' || thread.stage === 'CONTACTED') ? '#dcfce7' : thread.stage === 'QUALIFIED' ? '#fef9c3' : '#fff',
                                                                    color: (thread.stage === 'WON' || thread.stage === 'CONTACTED') ? '#166534' : thread.stage === 'QUALIFIED' ? '#854d0e' : '#1e40af',
                                                                    fontWeight: 'bold',
                                                                    cursor: 'pointer'
                                                                }}
                                                            >
                                                                <option value="DISCOVERED">🆕 DISCOVERED</option>
                                                                <option value="QUALIFIED">⭐ QUALIFIED</option>
                                                                <option value="CONTACTED">📞 CONTACTED</option>
                                                                <option value="WON">🏆 WON</option>
                                                            </select>
                                                        </div>
                                                    </div>
                                                </div>
                                                
                                                <div style={{ fontSize: '12px', color: '#64748b', marginBottom: '12px', borderLeft: '2px solid #e2e8f0', paddingLeft: '10px', backgroundColor: '#fff', borderRadius: '4px', padding: '10px' }}>
                                                    <div style={{ fontSize: '10px', color: '#94a3b8', marginBottom: '5px', fontWeight: 'bold', textTransform: 'uppercase' }}>Recent History</div>
                                                    {(thread.history || []).map((msg, idx) => (
                                                        <div key={idx} style={{ marginBottom: '4px', display: 'flex', gap: '5px' }}>
                                                            <span style={{ fontWeight: 'bold', minWidth: '40px', color: msg.from === 'You' ? '#065f46' : '#1e40af' }}>{msg.from}:</span>
                                                            <span style={{ color: '#334155' }}>{msg.text}</span>
                                                        </div>
                                                    ))}
                                                    {(!thread.history || thread.history.length === 0) && (
                                                        <div style={{ fontStyle: 'italic' }}>"{thread.last_message}"</div>
                                                    )}
                                                </div>
            
                                                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
                                                    {/* TYPE BADGE */}
                                                    <div style={{ 
                                                        fontSize: '9px', 
                                                        fontWeight: 'bold', 
                                                        padding: '2px 6px', 
                                                        borderRadius: '4px', 
                                                        textTransform: 'uppercase',
                                                        backgroundColor: thread.type === 'comment' ? '#fef3c7' : '#dcfce7',
                                                        color: thread.type === 'comment' ? '#92400e' : '#166534',
                                                        border: `1px solid ${thread.type === 'comment' ? '#fde68a' : '#bbf7d0'}`
                                                    }}>
                                                        {thread.type === 'comment' ? '💬 Comment' : '✉️ Message'}
                                                    </div>
            
                                                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', width: '100%' }}>
                                                        {(() => {
                                                            const lastInteraction = new Date(thread.updated_time);
                                                            const hoursSince = (new Date() - lastInteraction) / (1000 * 60 * 60);
                                                            if (hoursSince > 24) {
                                                                return (
                                                                    <div style={{ width: '100%', padding: '6px 10px', backgroundColor: '#fff7ed', border: '1px solid #ffedd5', borderRadius: '6px', fontSize: '10px', color: '#9a3412', marginBottom: '5px', fontWeight: 'bold' }}>
                                                                        ⚠️ 24h WINDOW EXPIRED: Automated replies will likely fail. Please use FB Business Suite.
                                                                    </div>
                                                                );
                                                            }
                                                            return null;
                                                        })()}
                                                        <button 
                                                            onClick={() => handleManualReply(thread.customer_id, "Send a consultative follow-up greeting acknowledging their interest")}
                                                            disabled={replyingTo === thread.customer_id}
                                                            style={{ padding: '6px 12px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: replyingTo === thread.customer_id ? 'not-allowed' : 'pointer', opacity: replyingTo === thread.customer_id ? 0.7 : 1 }}
                                                        >🎯 Follow-up</button>
                                                        
                                                        <button 
                                                            onClick={() => handleManualReply(thread.customer_id, "Ask for their business type and specific technical needs to provide a custom quote")}
                                                            disabled={replyingTo === thread.customer_id}
                                                            style={{ padding: '6px 12px', backgroundColor: '#1e40af', color: 'white', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: replyingTo === thread.customer_id ? 'not-allowed' : 'pointer', opacity: replyingTo === thread.customer_id ? 0.7 : 1 }}
                                                        >💬 DM</button>
                
                                                        <button 
                                                            onClick={() => handleManualReply(thread.customer_id, "Explain our AI Business Agent 25k PHP Flagship promo and ask if they want a demo")}
                                                            disabled={replyingTo === thread.customer_id}
                                                            style={{ padding: '6px 12px', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: replyingTo === thread.customer_id ? 'not-allowed' : 'pointer', opacity: replyingTo === thread.customer_id ? 0.7 : 1 }}
                                                        >🚀 Promo</button>
                                                        
                                                        {thread.type === 'comment' && (
                                                            <button 
                                                                onClick={() => handleManualReply(thread.customer_id, "Send a private direct message thanking them for their comment on our post and offering a consultative demo or quote for SETHCON services.")}
                                                                disabled={replyingTo === thread.customer_id}
                                                                style={{ padding: '6px 12px', backgroundColor: '#7c3aed', color: 'white', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: replyingTo === thread.customer_id ? 'not-allowed' : 'pointer', opacity: replyingTo === thread.customer_id ? 0.7 : 1 }}
                                                            >📩 Secret Reply</button>
                                                        )}
                                                        
                                                        <div style={{ flex: 1, minWidth: '150px', display: 'flex', gap: '4px' }}>
                                                            <input 
                                                                id={`instr-${thread.customer_id}`}
                                                                type="text" 
                                                                placeholder="Receptionist Command..." 
                                                                style={{ flex: 1, fontSize: '11px', padding: '6px 10px', borderRadius: '6px 0 0 6px', border: '1px solid #cbd5e1', borderRight: 'none' }}
                                                            />
                                                            <button 
                                                                onClick={() => {
                                                                    const instr = document.getElementById(`instr-${thread.customer_id}`).value;
                                                                    handleManualReply(thread.customer_id, instr);
                                                                }}
                                                                disabled={replyingTo === thread.customer_id}
                                                                style={{ padding: '6px 12px', backgroundColor: '#0f172a', color: 'white', border: 'none', borderRadius: '0 6px 6px 0', fontSize: '11px', fontWeight: 'bold', cursor: 'pointer' }}
                                                            >
                                                                {replyingTo === thread.customer_id ? '...' : '🤖 Reply'}
                                                            </button>
                                                        </div>
                                                    </div>
                                                </div>
                                            </div>
                                            ))}
                                    </div>
                                )
                            )}
                        </div>

                        {/* MANUAL TARGET ADDITION */}
                        <div style={{ marginTop: '20px', paddingTop: '15px', borderTop: '1px dashed #e2e8f0' }}>
                            <label style={{ fontSize: '12px', fontWeight: 'bold', color: '#64748b', marginBottom: '4px', display: 'block' }}>
                                🎯 Direct ID Entry (For buried leads)
                            </label>
                            <div style={{ fontSize: '10px', color: '#94a3b8', marginBottom: '8px' }}>
                                Note: Only works for active threads (within 24h). For older leads, use official Meta apps.
                            </div>
                            <div style={{ display: 'flex', gap: '8px' }}>
                                <input 
                                    id="manual-id"
                                    type="text" 
                                    placeholder="Facebook ID..." 
                                    style={{ flex: 1, fontSize: '12px', padding: '8px 12px', borderRadius: '6px', border: '1px solid #cbd5e1' }}
                                />
                                <input 
                                    id="manual-instr"
                                    type="text" 
                                    placeholder="Instruction..." 
                                    style={{ flex: 1.5, fontSize: '12px', padding: '8px 12px', borderRadius: '6px', border: '1px solid #cbd5e1' }}
                                />
                                <button 
                                    onClick={() => {
                                        const id = document.getElementById('manual-id').value;
                                        const instr = document.getElementById('manual-instr').value;
                                        if (!id) return alert("Please enter a User ID");
                                        handleManualReply(id, instr);
                                    }}
                                    style={{ padding: '8px 15px', backgroundColor: '#0f172a', color: 'white', border: 'none', borderRadius: '6px', fontSize: '11px', fontWeight: 'bold', cursor: 'pointer' }}
                                >
                                    🚀 Direct AI Reply
                                </button>
                            </div>
                        </div>
                    </div>

                    {/* RIGHT: ENGAGEMENT MONITOR */}
                    <div className="admin-monitor" style={{ flex: 1, backgroundColor: '#0f172a', borderRadius: '12px', padding: '25px', boxShadow: '0 4px 6px rgba(0,0,0,0.05)', color: 'white', minWidth: '350px' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                            <h2 style={{ fontSize: '18px', fontWeight: '700', color: 'white', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <span style={{ width: '8px', height: '8px', backgroundColor: '#ef4444', borderRadius: '50%', display: 'inline-block' }}></span>
                                Live Engagement Monitor
                            </h2>
                            <span style={{ fontSize: '10px', color: '#94a3b8', textTransform: 'uppercase' }}>Sethcon FB Activity</span>
                        </div>
                        
                        <div style={{ height: '500px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '10px', paddingRight: '5px' }}>
                            {liveEvents.length === 0 ? (
                                <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#475569', fontSize: '13px', fontStyle: 'italic' }}>
                                    Listening for reactions, comments, and likes...
                                </div>
                            ) : (
                                liveEvents.map((evt) => (
                                    <div key={evt.id} style={{ backgroundColor: '#1e293b', padding: '12px', borderRadius: '8px', borderLeft: '4px solid #3b82f6' }}>
                                        <div style={{ fontSize: '11px', color: '#94a3b8', marginBottom: '6px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                            <span>{evt.type.toUpperCase()}</span>
                                            <div style={{ display: 'flex', gap: '5px' }}>
                                                <button 
                                                    onClick={() => { navigator.clipboard.writeText(evt.sender_id || ''); alert("ID Copied!"); }}
                                                    style={{ background: '#334155', border: 'none', color: '#94a3b8', fontSize: '9px', padding: '2px 5px', borderRadius: '3px', cursor: 'pointer' }}
                                                >📋 ID</button>
                                                <span>{new Date(evt.timestamp * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                                            </div>
                                        </div>
                                        <div style={{ fontSize: '13px', color: '#f8fafc', marginBottom: '8px' }}>
                                            <strong style={{ color: '#60a5fa' }}>{evt.sender}</strong> {evt.verb === 'add' ? (evt.type === 'reaction' ? 'reacted with' : 'added a') : evt.verb} {evt.type === 'reaction' ? <strong>{evt.reaction_type}</strong> : evt.type}
                                        </div>
                                        {evt.message && (
                                            <div style={{ fontSize: '12px', color: '#cbd5e1', marginTop: '6px', fontStyle: 'italic', paddingLeft: '8px', borderLeft: '2px solid #475569', marginBottom: '10px' }}>
                                                "{evt.message}"
                                            </div>
                                        )}
                                        
                                        {/* QUICK ACTION BUTTONS FOR MONITOR */}
                                        <div style={{ display: 'flex', gap: '5px', marginTop: '5px' }}>
                                            <button 
                                                onClick={() => handleManualReply(evt.sender_id, "Slide into DMs with a professional consultative greeting")}
                                                style={{ flex: 1, padding: '4px', fontSize: '10px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}
                                            >👋 Reply</button>
                                            <button 
                                                onClick={() => handleManualReply(evt.sender_id, "Send 25k AI Promo details")}
                                                style={{ flex: 1, padding: '4px', fontSize: '10px', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}
                                            >🎯 Promo</button>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                </div>

                {/* PERMANENT TOKEN GUIDE MODAL */}
                {showTokenGuide && (
                    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.7)', zIndex: 9999, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '20px' }}>
                        <div style={{ backgroundColor: 'white', borderRadius: '16px', maxWidth: '600px', width: '100%', padding: '30px', boxShadow: '0 20px 25px rgba(0,0,0,0.1)', position: 'relative' }}>
                            <button onClick={() => setShowTokenGuide(false)} style={{ position: 'absolute', top: '20px', right: '20px', background: 'none', border: 'none', fontSize: '24px', cursor: 'pointer', color: '#94a3b8' }}>✕</button>
                            <h2 style={{ fontSize: '24px', fontWeight: '800', color: '#1e3a8a', marginBottom: '15px', display: 'flex', alignItems: 'center', gap: '10px' }}>
                                🛡️ Generate a Permanent Token
                            </h2>
                            <p style={{ fontSize: '14px', color: '#475569', lineHeight: '1.6', marginBottom: '20px' }}>
                                To stop your connection from expiring every 60 days, follow the <b>System User</b> method:
                            </p>
                            <div style={{ backgroundColor: '#f8fafc', padding: '20px', borderRadius: '12px', fontSize: '13px', color: '#334155', border: '1px solid #e2e8f0' }}>
                                <ol style={{ margin: 0, paddingLeft: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                    <li>Go to <b>Meta Business Suite</b> &rarr; <b>Business Settings</b>.</li>
                                    <li>Navigate to <b>Users</b> &rarr; <b>System Users</b>.</li>
                                    <li>Create a new "Admin" System User.</li>
                                    <li>Click <b>"Assign Assets"</b> and add your Facebook Page.</li>
                                    <li>Click <b>"Generate New Token"</b> and check: 
                                        <br/>• <code style={{color: '#be123c'}}>pages_messaging</code>
                                        <br/>• <code style={{color: '#be123c'}}>pages_read_engagement</code>
                                        <br/>• <code style={{color: '#be123c'}}>pages_manage_metadata</code>
                                    </li>
                                    <li>Copy the new token into your <b>.env</b> file.</li>
                                </ol>
                            </div>
                            <button 
                                onClick={() => setShowTokenGuide(false)}
                                style={{ width: '100%', marginTop: '25px', padding: '12px', backgroundColor: '#3b82f6', color: 'white', border: 'none', borderRadius: '8px', fontWeight: 'bold', cursor: 'pointer' }}
                            >
                                I Understand, Close Guide
                            </button>
                        </div>
                    </div>
                )}

                {/* MOBILE INSTALLATION GUIDE MODAL */}
                {showMobileGuide && (
                    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.85)', zIndex: 10000, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '20px', backdropFilter: 'blur(5px)' }}>
                        <div style={{ backgroundColor: 'white', borderRadius: '24px', maxWidth: '500px', width: '100%', padding: '35px', boxShadow: '0 25px 50px -12px rgba(0,0,0,0.25)', position: 'relative', overflow: 'hidden' }}>
                            <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: '6px', backgroundColor: '#fbbf24' }}></div>
                            <button onClick={() => setShowMobileGuide(false)} style={{ position: 'absolute', top: '20px', right: '20px', background: '#f1f5f9', border: 'none', width: '30px', height: '30px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'pointer', color: '#64748b', fontWeight: 'bold' }}>✕</button>
                            
                            <div style={{ textAlign: 'center', marginBottom: '25px' }}>
                                <div style={{ fontSize: '48px', marginBottom: '15px' }}>📲</div>
                                <h2 style={{ fontSize: '24px', fontWeight: '900', color: '#0f172a', marginBottom: '10px' }}>Install Sethcon Digital Receptionist</h2>
                                <p style={{ fontSize: '14px', color: '#64748b' }}>Access the Admin Hub like a native mobile app without downloading any APK.</p>
                            </div>

                            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                                {/* iOS Section */}
                                <div style={{ padding: '15px', backgroundColor: '#f8fafc', borderRadius: '16px', border: '1px solid #e2e8f0' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                                        <span style={{ fontSize: '20px' }}>🍎</span>
                                        <strong style={{ fontSize: '16px', color: '#1e293b' }}>iPhone / iOS Instructions</strong>
                                    </div>
                                    <ol style={{ margin: 0, paddingLeft: '20px', fontSize: '13px', color: '#475569', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                        <li>Open this link in <b>Safari</b>.</li>
                                        <li>Tap the <b>Share</b> icon <span style={{ fontSize: '16px' }}>⎋</span> (square with arrow) at the bottom.</li>
                                        <li>Scroll down and tap <b>'Add to Home Screen'</b> <span style={{ fontSize: '16px' }}>⊕</span>.</li>
                                        <li>Tap <b>'Add'</b> in the top right corner.</li>
                                    </ol>
                                </div>

                                {/* Android Section */}
                                <div style={{ padding: '15px', backgroundColor: '#f0f9ff', borderRadius: '16px', border: '1px solid #bae6fd' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
                                        <span style={{ fontSize: '20px' }}>🤖</span>
                                        <strong style={{ fontSize: '16px', color: '#0369a1' }}>Android / Chrome Instructions</strong>
                                    </div>
                                    <ol style={{ margin: 0, paddingLeft: '20px', fontSize: '13px', color: '#0c4a6e', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                        <li>Open this link in <b>Chrome</b>.</li>
                                        <li>Tap the <b>Three Dots</b> icon <span style={{ fontWeight: 'bold' }}>⋮</span> in the top right.</li>
                                        <li>Tap <b>'Install app'</b> or <b>'Add to Home screen'</b>.</li>
                                        <li>Follow the prompt to finish installation.</li>
                                    </ol>
                                </div>
                            </div>

                            <button 
                                onClick={() => setShowMobileGuide(false)}
                                style={{ width: '100%', marginTop: '30px', padding: '14px', backgroundColor: '#0f172a', color: 'white', border: 'none', borderRadius: '12px', fontWeight: 'bold', fontSize: '15px', cursor: 'pointer', transition: 'transform 0.2s' }}
                            >
                                Got it! Let's go
                            </button>
                        </div>
                    </div>
                )}

                {/* CRM LEAD DATABASE */}
                <div style={{ padding: '0 20px 40px 20px', maxWidth: '1200px', margin: '0 auto', width: '100%', boxSizing: 'border-box' }}>
                    <div style={{ backgroundColor: 'white', borderRadius: '12px', padding: '25px', boxShadow: '0 4px 6px rgba(0,0,0,0.05)' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
                            <h2 style={{ fontSize: '20px', fontWeight: '800', color: '#064e3b', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                📊 Live Leads CRM Database
                            </h2>
                            <button 
                                onClick={() => window.open('https://docs.google.com/spreadsheets/d/11cMPHQJzNcgEWeC7FY3doIGzIftaFdXp_hIgQ0pztg8/edit', '_blank')}
                                style={{ padding: '8px 15px', backgroundColor: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0', borderRadius: '6px', fontSize: '12px', fontWeight: 'bold', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '5px' }}
                            >
                                🖊️ Open Editor
                            </button>
                        </div>
                        <iframe 
                            src="https://docs.google.com/spreadsheets/d/11cMPHQJzNcgEWeC7FY3doIGzIftaFdXp_hIgQ0pztg8/preview?gid=0&gridlines=false"
                            width="100%"
                            height="500px"
                            style={{ borderRadius: '8px', border: '1px solid #cbd5e1' }}
                            title="SETHCON Leads CRM"
                        />
                    </div>
                </div>
            </div>
        );
    }

    if (view === 'builder') {
        const generatedJson = `    "${builderData.id}": {
        "name": "${builderData.name}",
        "business_name": "${builderData.business_name}",
        "primary_services": "...",
        "brand_color": "${builderData.color}",
        "logo": "${builderData.logo}",
        "voice_avatar": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300&h=400",
        "vapi_assistant_id": "ce73e028-b7d4-478c-853b-c49221077e58",
        "custom_knowledge": """${builderData.knowledge}"""
    },`;

        return (
            <div style={{ padding: '40px', maxWidth: '800px', margin: '0 auto', fontFamily: 'Inter, sans-serif' }}>
                <h1 style={{ fontWeight: '800', fontSize: '32px', marginBottom: '10px' }}>🚀 Mockup Generator</h1>
                <p style={{ color: '#666', marginBottom: '30px' }}>Fill this out to generate a new branded AI Demo.</p>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', marginBottom: '30px' }}>
                    <div>
                        <label style={styles.label}>Client ID (Link Slug)</label>
                        <input style={styles.inputBuilder} value={builderData.id} onChange={e => setBuilderData({ ...builderData, id: e.target.value })} placeholder="e.g. coffee_shop" />
                    </div>
                    <div>
                        <label style={styles.label}>Business Name</label>
                        <input style={styles.inputBuilder} value={builderData.business_name} onChange={e => setBuilderData({ ...builderData, business_name: e.target.value })} placeholder="e.g. Brewed Awakenings" />
                    </div>
                    <div>
                        <label style={styles.label}>AI Name</label>
                        <input style={styles.inputBuilder} value={builderData.name} onChange={e => setBuilderData({ ...builderData, name: e.target.value })} placeholder="e.g. Sethcon" />
                    </div>
                    <div>
                        <label style={styles.label}>Brand Color</label>
                        <input type="color" style={{ ...styles.inputBuilder, height: '40px', padding: '2px' }} value={builderData.color} onChange={e => setBuilderData({ ...builderData, color: e.target.value })} />
                    </div>
                    <div>
                        <label style={styles.label}>Logo Details (2 Letters)</label>
                        <input style={styles.inputBuilder} value={builderData.logo} onChange={e => setBuilderData({ ...builderData, logo: e.target.value.toUpperCase() })} maxLength={2} />
                    </div>
                    <div>
                        <label style={styles.label}>Primary Services (Short)</label>
                        <input style={styles.inputBuilder} value={builderData.primary_services} onChange={e => setBuilderData({ ...builderData, primary_services: e.target.value })} placeholder="e.g. Baking & SEO Consulting" />
                    </div>
                </div>

                <label style={styles.label}>Business Knowledge (Menu, Hours, FAQ)</label>
                <textarea style={{ ...styles.inputBuilder, height: '150px' }} value={builderData.knowledge} onChange={e => setBuilderData({ ...builderData, knowledge: e.target.value })} placeholder="Paste the menu or website info here..." />

                <div style={{ marginTop: '40px', padding: '30px', backgroundColor: '#f8fafc', borderRadius: '16px', border: '1px solid #e2e8f0' }}>
                    <h3 style={{ fontWeight: 'bold', marginBottom: '15px' }}>✅ Your Demo is Ready!</h3>
                    <p style={{ fontSize: '14px', marginBottom: '10px' }}><strong>1. Share this Link:</strong></p>
                    <code style={{ display: 'block', backgroundColor: '#fff', padding: '10px', borderRadius: '8px', border: '1px solid #ddd', marginBottom: '20px' }}>
                        https://sethcon-messenger-ai.vercel.app/?client={builderData.id}
                    </code>

                    <pre style={{ backgroundColor: '#1e293b', color: '#fff', padding: '20px', borderRadius: '12px', fontSize: '12px', overflowX: 'auto' }}>
                        {generatedJson}
                    </pre>
                    
                    <button 
                        onClick={handleSaveClient}
                        disabled={isSaving}
                        style={{ width: '100%', marginTop: '20px', padding: '15px', backgroundColor: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', fontSize: '16px', fontWeight: 'bold', cursor: isSaving ? 'not-allowed' : 'pointer' }}
                    >
                        {isSaving ? 'Saving...' : '💾 Save to Live Dashboard'}
                    </button>
                </div>
                <div style={{ textAlign: 'center', marginTop: '30px' }}>
                    <a href="/" style={{ color: '#2563eb', textDecoration: 'none', fontWeight: 'bold' }}>← Back to Demo</a>
                </div>
            </div>
        );
    }

    if (!clientConfig) return <div style={{ display: 'flex', height: '100vh', alignItems: 'center', justifyContent: 'center' }}>🚀 Loading Engine...</div>;

    return (
        <div style={styles.container}>
            <header style={styles.header}>
                <div style={styles.logoText}>
                    {(clientConfig.business_name || clientConfig.name).toUpperCase().replace(/\s/g, '')}
                    <span style={{ color: clientConfig.color }}>DEMO</span>
                </div>
                <div style={styles.headerInfo}>
                    <div style={styles.headerTitle}>NEVER MISS A CALL AGAIN!</div>
                    <div style={styles.headerSubtitle}>{(clientConfig.business_name || clientConfig.name)} Live Demo</div>
                </div>
                <div style={styles.headerIcon}>🎙️</div>
            </header>

            <main style={styles.main}>
                <div style={styles.sidebar}>
                    <h1 style={styles.h1}>AI Chat <br /><span style={{ color: '#2563eb' }}>Employee</span></h1>
                    <p style={styles.p}>Available 24/7 to handle leads.</p>
                </div>

                <div className="iphone-frame" style={styles.iphoneContainer}>
                    <div style={styles.iphoneNotch}></div>
                    <div style={styles.iphoneScreen}>
                        <div style={styles.chatApp}>
                            <div style={styles.chatHeader}>
                                <div style={{ ...styles.avatarSmall, backgroundColor: clientConfig.color }}>{clientConfig.logo}</div>
                                <div>
                                    <div style={styles.chatName}>{clientConfig.name}</div>
                                    <div style={styles.chatStatus}>● Online</div>
                                </div>
                            </div>

                            <div ref={scrollContainerRef} style={styles.messagesList} className="scrollbar-hidden">
                                {messages.map((m, i) => (
                                    <div key={i} style={{ ...styles.messageRow, justifyContent: m.role === 'user' ? 'flex-end' : 'flex-start' }}>
                                        <div style={{
                                            ...styles.bubble,
                                            backgroundColor: m.role === 'user' ? clientConfig.color : '#fff',
                                            color: m.role === 'user' ? '#fff' : '#1f2937',
                                            border: m.role === 'user' ? 'none' : '1px solid #e5e7eb',
                                            borderRadius: m.role === 'user' ? '14px 14px 2px 14px' : '14px 14px 14px 2px'
                                        }}>
                                            {m.content}
                                        </div>
                                    </div>
                                ))}
                                {isLoading && <div style={styles.typing}>Thinking...</div>}
                                <div ref={messagesEndRef} style={{ height: '10px' }}></div>
                            </div>

                            {isCalling ? (
                                <div style={{ ...styles.inputArea, justifyContent: 'center', backgroundColor: '#f0fdf4', color: '#166534', fontSize: '11px', fontWeight: 'bold' }}>
                                    🎙️ Live Voice Call in Progress...
                                </div>
                            ) : (
                                <form onSubmit={sendMessage} style={styles.inputArea}>
                                    <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type a message..." style={styles.input} disabled={isLoading} />
                                    <button type="submit" style={{ ...styles.sendButton, backgroundColor: clientConfig?.color || '#0f172a', opacity: isLoading ? 0.6 : 1 }} disabled={isLoading}>✈️</button>
                                </form>
                            )}
                        </div>
                    </div>
                </div>

                <div style={styles.voiceCard}>
                    <span style={styles.badge}>Voice Employee</span>
                    <h2 style={styles.h2}>AI Voice Employee</h2>
                    <div style={styles.imageContainer}>
                        <img src={clientConfig?.voice_avatar} style={{ ...styles.avatarMain, filter: isCalling ? 'grayscale(0)' : 'grayscale(1)' }} alt="AI" />
                        {isThinking && <div style={styles.thinkingOverlay}>{clientConfig.name} is thinking...</div>}
                    </div>
                    <button onClick={toggleCall} style={{ ...styles.callButton, backgroundColor: isCalling ? '#ef4444' : '#22c55e' }}>
                        {vapiStatus === 'calling' ? "Connecting..." : isCalling ? "End Voice Call" : "Start Live AI Call"}
                    </button>
                    {vapiError && <div style={styles.errorText}>⚠️ {vapiError}</div>}
                </div>
            </main>

            <style>{`
                .scrollbar-hidden::-webkit-scrollbar { display: none; }
                .iphone-frame {
                    position: relative;
                    width: 240px;
                    height: 500px;
                    background: #1a1a1b;
                    border-radius: 36px;
                    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.25);
                    border: 8px solid #333;
                }
                @keyframes pulse {
                    0% { transform: scale(0.95); opacity: 0.5; }
                    50% { transform: scale(1.05); opacity: 1; }
                    100% { transform: scale(0.95); opacity: 0.5; }
                }
                @keyframes slideIn {
                    from { transform: translateX(-20px); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `}</style>
        </div>
    );
};

const styles = {
    container: { minHeight: '100vh', backgroundColor: '#fff', fontFamily: 'Inter, system-ui, sans-serif' },
    header: { padding: '12px 24px', borderBottom: '1px solid #eee', display: 'flex', justifyContent: 'space-between', alignItems: 'center' },
    logoText: { fontSize: '20px', fontWeight: '900', letterSpacing: '-1px' },
    headerInfo: { textAlign: 'center' },
    headerTitle: { fontSize: '10px', fontWeight: '800', color: '#333' },
    headerSubtitle: { fontSize: '9px', color: '#666' },
    headerIcon: { fontSize: '18px' },
    main: { maxWidth: '1000px', margin: '0 auto', padding: '20px 20px', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', gap: '30px' },
    sidebar: { width: '180px', textAlign: 'center' },
    h1: { fontSize: '32px', fontWeight: '800', margin: '0 0 10px 0' },
    p: { fontSize: '14px', color: '#666' },
    iphoneContainer: { flexShrink: 0 },
    iphoneNotch: { position: 'absolute', top: 0, left: '50%', transform: 'translateX(-50%)', width: '110px', height: '20px', backgroundColor: '#1a1a1b', borderRadius: '0 0 14px 14px', zIndex: 10 },
    iphoneScreen: { position: 'absolute', top: '2px', left: '2px', right: '2px', bottom: '2px', borderRadius: '28px', overflow: 'hidden', backgroundColor: '#fff' },
    chatApp: { display: 'flex', flexDirection: 'column', height: '100%' },
    chatHeader: { padding: '32px 14px 10px 14px', borderBottom: '1px solid #f0f0f0', display: 'flex', alignItems: 'center' },
    avatarSmall: { width: '32px', height: '32px', borderRadius: '50%', marginRight: '10px', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '10px', fontWeight: 'bold' },
    chatName: { fontSize: '11px', fontWeight: 'bold' },
    chatStatus: { fontSize: '9px', color: '#22c55e', fontWeight: 'bold' },
    messagesList: { flex: 1, padding: '16px 12px', overflowY: 'auto', backgroundColor: '#f9f9f9', display: 'flex', flexDirection: 'column', gap: '8px' },
    messageRow: { display: 'flex', width: '100%', margin: '2px 0' },
    bubble: { maxWidth: '85%', padding: '10px 14px', fontSize: '13px', lineHeight: '1.4', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' },
    typing: { fontSize: '10px', color: '#999', fontStyle: 'italic', paddingLeft: '12px' },
    inputArea: { padding: '8px 14px', borderTop: '1px solid #eee', display: 'flex', gap: '6px', paddingBottom: '24px' },
    input: { flex: 1, padding: '8px 12px', borderRadius: '20px', border: '1px solid #ddd', fontSize: '12px', outline: 'none' },
    sendButton: { width: '32px', height: '32px', borderRadius: '50%', border: 'none', color: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '14px' },
    voiceCard: { width: '240px', padding: '24px', border: '1px solid #eee', borderRadius: '24px', boxShadow: '0 10px 25px rgba(0,0,0,0.05)', textAlign: 'center' },
    badge: { fontSize: '9px', fontWeight: 'bold', backgroundColor: '#f0f7ff', color: '#2563eb', padding: '2px 8px', borderRadius: '10px', textTransform: 'uppercase' },
    h2: { fontSize: '20px', fontWeight: '800', margin: '10px 0' },
    imageContainer: { width: '100%', aspectRatio: '1/1', borderRadius: '18px', overflow: 'hidden', margin: '15px 0', position: 'relative' },
    avatarMain: { width: '100%', height: '100%', objectFit: 'cover', transition: 'filter 0.5s' },
    thinkingOverlay: { position: 'absolute', bottom: 0, left: 0, right: 0, background: 'rgba(0,0,0,0.5)', color: '#fff', fontSize: '10px', padding: '4px' },
    callButton: { width: '100%', padding: '12px', borderRadius: '12px', border: 'none', color: '#fff', fontWeight: 'bold', fontSize: '12px', cursor: 'pointer', transition: 'transform 0.1s' },
    errorText: { fontSize: '9px', color: '#ef4444', marginTop: '8px' },
    label: { display: 'block', fontSize: '12px', fontWeight: 'bold', color: '#475569', marginBottom: '8px' },
    inputBuilder: { width: '100%', padding: '10px 12px', borderRadius: '8px', border: '1px solid #e2e8f0', fontSize: '14px', outline: 'none', boxSizing: 'border-box' },
    pillarBtn: { padding: '8px', backgroundColor: 'white', color: '#7e22ce', border: '1px solid #e9d5ff', borderRadius: '6px', fontSize: '10px', fontWeight: 'bold', cursor: 'pointer', transition: 'all 0.2s', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }
};

export default App;
