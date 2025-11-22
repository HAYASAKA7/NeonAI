import React, { useState, useEffect, useRef, useCallback } from 'react';
import Header from '../components/Header';
import MessageBox from '../components/MessageBox';
import { useChatStore, useAuthStore } from '../store';
import { chatAPI, settingsAPI } from '../api/client';
import { toast } from 'react-toastify';
import { FiSend, FiTrash2, FiChevronDown, FiVolume2 } from 'react-icons/fi';
import { v4 as uuidv4 } from 'uuid';

export default function ChatPage() {
  const user = useAuthStore((state) => state.user);
  const messages = useChatStore((state) => state.messages);
  const sessionId = useChatStore((state) => state.sessionId);
  const addMessage = useChatStore((state) => state.addMessage);
  const setSessionId = useChatStore((state) => state.setSessionId);
  const setIsLoading = useChatStore((state) => state.setIsLoading);
  const clearMessages = useChatStore((state) => state.clearMessages);
  const selectedModel = useChatStore((state) => state.selectedModel);
  const availableModels = useChatStore((state) => state.availableModels);
  const tokenInfo = useChatStore((state) => state.tokenInfo);
  const setSelectedModel = useChatStore((state) => state.setSelectedModel);
  const setAvailableModels = useChatStore((state) => state.setAvailableModels);
  const setTokenInfo = useChatStore((state) => state.setTokenInfo);
  const musicAgentEnabled = useChatStore((state) => state.musicAgentEnabled);
  const setMusicAgentEnabled = useChatStore((state) => state.setMusicAgentEnabled);
  const testAgentEnabled = useChatStore((state) => state.testAgentEnabled);
  const setTestAgentEnabled = useChatStore((state) => state.setTestAgentEnabled);

  const [input, setInput] = useState('');
  const [isLoading, setLocalIsLoading] = useState(false);
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const [loadingModels, setLoadingModels] = useState(false);
  const [playingAudio, setPlayingAudio] = useState(null);
  const [ttsLoading, setTtsLoading] = useState(null);
  const [ttsInputEnabled, setTtsInputEnabled] = useState(false);
  const [voiceChoice, setVoiceChoice] = useState('alloy');  // User's selected voice
  const audioRef = useRef(null);
  const messagesEndRef = useRef(null);
  const messagesContainerRef = useRef(null);
  const dropdownRef = useRef(null);

  useEffect(() => {
    if (!sessionId) {
      setSessionId(uuidv4());
    }
  }, [sessionId, setSessionId]);

  const loadAvailableModels = useCallback(async () => {
    setLoadingModels(true);
    try {
      const response = await chatAPI.getAvailableModels();
      const models = response.data.models || ['gpt-3.5-turbo'];
      setAvailableModels(models);
      
      // If selected model is not in available models, select the first one
      if (!models.includes(selectedModel)) {
        setSelectedModel(models[0]);
      }
    } catch (error) {
      console.error('Failed to load models:', error);
      // Set default models if API call fails
      setAvailableModels(['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo']);
    } finally {
      setLoadingModels(false);
    }
  }, [selectedModel, setAvailableModels, setSelectedModel]);

  const loadTokenInfo = useCallback(async () => {
    try {
      const response = await chatAPI.getTokenInfo();
      const data = response.data;
      
      // Only set token info if show_token_info is true (default API users)
      if (data.show_token_info) {
        setTokenInfo(data);
      } else {
        // Custom API user - don't show token info
        setTokenInfo(null);
      }
    } catch (error) {
      console.error('Failed to load token info:', error);
      // Set default token info if API call fails
      setTokenInfo({
        tokens_used: 0,
        token_limit: 50000,
        tokens_remaining: 50000,
        usage_percentage: 0,
        show_token_info: true,
      });
    }
  }, [setTokenInfo]);

  // Load available models and token info on component mount
  useEffect(() => {
    loadAvailableModels();
    loadTokenInfo();
    
    // Load user's voice choice from settings
    const loadVoiceChoice = async () => {
      try {
        const response = await settingsAPI.getApiConfig();
        if (response.data.voice_choice) {
          setVoiceChoice(response.data.voice_choice);
        }
      } catch (error) {
        console.error('Failed to load voice choice:', error);
        // Keep default 'alloy'
      }
    };
    loadVoiceChoice();
  }, [loadAvailableModels, loadTokenInfo]);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        setShowModelDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();

    if (!input.trim()) return;

    const userMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    addMessage(userMessage);
    setInput('');
    setLocalIsLoading(true);
    setIsLoading(true);

    try {
      let response;
      
      // If TTS input is enabled, generate TTS from user input ONLY (no chat response)
      if (ttsInputEnabled) {
        // Generate TTS from user's message (mp3 format)
        const ttsResponse = await chatAPI.generateTTSFromInput(input, sessionId, voiceChoice, 'tts-1');
        
        // Store the audio blob URL for the playback message
        const audioUrl = URL.createObjectURL(ttsResponse.data);
        
        // Create a synthetic assistant message with audio playback
        const ttsMessage = {
          role: 'assistant',
          content: ttsResponse.data,  // Store blob for playback
          audioUrl: audioUrl,
          isTTSMessage: true,  // Mark as TTS-only message
          timestamp: new Date().toISOString(),
        };
        
        // Add the TTS message to chat history
        addMessage(ttsMessage);
        
        // Play audio automatically
        const audio = new Audio(audioUrl);
        
        audio.onended = () => {
          setPlayingAudio(null);
          URL.revokeObjectURL(audioUrl);
        };
        
        audioRef.current = audio;
        audio.play();
        setPlayingAudio(messages.length);
        
        toast.success('Voice generation complete!');
        
        // Exit early - don't send to chat when only generating TTS
        return;
      }
      
      if (testAgentEnabled) {
        // Use test agent
        response = await chatAPI.sendAgentMessage(input, sessionId);
      } else if (musicAgentEnabled) {
        // Use music agent
        response = await chatAPI.sendMusicMessage(input, sessionId);
      } else {
        // Use regular OpenAI API
        response = await chatAPI.sendMessage(input, sessionId, false, selectedModel);
      }
      
      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString(),
      };
      addMessage(assistantMessage);
      
      // Refresh token info after sending message
      await loadTokenInfo();
    } catch (error) {
      const errorMessage = error.response?.data?.error || error.response?.data?.message || error.message || 'Failed to send message';
      const statusCode = error.response?.status;
      console.error(`[Chat Error] Status: ${statusCode}, Message: ${errorMessage}`);
      toast.error(errorMessage);
      
      // Check if it's a token limit error and refresh token info
      if (error.response?.status === 429 && !musicAgentEnabled) {
        await loadTokenInfo();
      }
    } finally {
      setLocalIsLoading(false);
      setIsLoading(false);
    }
  };

  const handleClear = async () => {
    if (window.confirm('Are you sure you want to clear all chat history?')) {
      try {
        await chatAPI.clearHistory();
        clearMessages();
        setSessionId(uuidv4());
        toast.success('Chat history cleared');
      } catch (error) {
        toast.error('Failed to clear history');
      }
    }
  };

  const handlePlayTTS = async (messageIndex, text) => {
    try {
      if (playingAudio === messageIndex) {
        // Stop current playback
        if (audioRef.current) {
          audioRef.current.pause();
          audioRef.current = null;
        }
        setPlayingAudio(null);
        return;
      }

      setTtsLoading(messageIndex);
      
      // Use OPUS format for AI responses (better quality)
      const response = await chatAPI.generateSpeech(
        text,
        voiceChoice,  // Use user's selected voice from settings
        'tts-1',
        'opus'    // High-quality Opus format for AI responses
      );
      
      // Create audio blob and play
      const audioUrl = URL.createObjectURL(response.data);
      const audio = new Audio(audioUrl);
      
      audio.onended = () => {
        setPlayingAudio(null);
        URL.revokeObjectURL(audioUrl);
      };
      
      audioRef.current = audio;
      audio.play();
      setPlayingAudio(messageIndex);
      setTtsLoading(null);
    } catch (error) {
      console.error('TTS Error:', error);
      toast.error('Failed to generate speech');
      setTtsLoading(null);
    }
  };

  return (
    <div className="h-screen w-screen flex flex-col bg-gradient-to-br from-gray-900 via-blue-900 to-black overflow-hidden">
      {/* Fixed Header at Top */}
      <div className="flex-shrink-0 border-b border-neon-cyan border-opacity-30">
        <Header onSettingsSaved={loadTokenInfo} />
      </div>

      {/* Scrollable Messages Container */}
      <div 
        ref={messagesContainerRef}
        className="flex-1 overflow-y-auto overflow-x-hidden px-4 md:px-6 py-4 space-y-4"
      >
        <div className="max-w-4xl mx-auto w-full">
          {messages.length === 0 ? (
            <div className="flex items-center justify-center h-full min-h-[300px]">
              <div className="text-center">
                <h2 className="text-3xl font-bold neon-text mb-4">Welcome! 👋</h2>
                <p className="text-neon-cyan text-opacity-70 mb-4">
                  {user ? `Hi ${user.username}, start a conversation with me!` : 'Start chatting!'}
                </p>
                <p className="text-sm text-neon-cyan text-opacity-50">
                  Check your settings to use your own OpenAI API key
                </p>
              </div>
            </div>
          ) : (
            <>
              {messages.map((msg, idx) => (
                <div key={idx} className="flex gap-2 items-start">
                  <div className="flex-1">
                    {msg.isTTSMessage ? (
                      // TTS-only message: Show play button with audio player
                      <div className="flex justify-start my-3">
                        <div className="message-assistant px-4 py-3 rounded-lg flex items-center gap-3">
                          <button
                            onClick={() => {
                              if (playingAudio === idx) {
                                if (audioRef.current) {
                                  audioRef.current.pause();
                                  audioRef.current = null;
                                }
                                setPlayingAudio(null);
                              } else {
                                const audio = new Audio(msg.audioUrl);
                                audio.onended = () => {
                                  setPlayingAudio(null);
                                };
                                audioRef.current = audio;
                                audio.play();
                                setPlayingAudio(idx);
                              }
                            }}
                            className={`p-2 rounded transition ${
                              playingAudio === idx
                                ? 'bg-neon-green bg-opacity-30 text-neon-green'
                                : 'bg-neon-cyan bg-opacity-20 text-neon-cyan hover:bg-opacity-40'
                            }`}
                            title={playingAudio === idx ? 'Stop audio' : 'Play your message'}
                          >
                            <FiVolume2 size={24} />
                          </button>
                          <div className="flex flex-col">
                            <span className="text-sm font-semibold text-neon-cyan">
                              {playingAudio === idx ? '🎵 Playing...' : '🎤 Voice Message'}
                            </span>
                            <p className="text-xs text-opacity-50 mt-1">
                              {new Date(msg.timestamp).toLocaleTimeString()}
                            </p>
                          </div>
                        </div>
                      </div>
                    ) : (
                      // Regular message: Show text content
                      <MessageBox
                        content={msg.content}
                        timestamp={msg.timestamp}
                        role={msg.role}
                      />
                    )}
                  </div>
                  {msg.role === 'assistant' && !msg.isTTSMessage && (
                    <button
                      onClick={() => handlePlayTTS(idx, msg.content)}
                      disabled={ttsLoading === idx}
                      className={`flex-shrink-0 p-2 rounded transition mt-1 ${
                        playingAudio === idx
                          ? 'bg-neon-green bg-opacity-30 text-neon-green'
                          : 'bg-neon-cyan bg-opacity-10 text-neon-cyan hover:bg-opacity-20'
                      } ${ttsLoading === idx ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                      title={playingAudio === idx ? 'Stop audio' : 'Listen to response'}
                    >
                      <FiVolume2 size={18} />
                    </button>
                  )}
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="message-assistant px-4 py-3 rounded-lg">
                    <div className="flex gap-2">
                      <div className="w-2 h-2 bg-neon-cyan rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-neon-cyan rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      <div className="w-2 h-2 bg-neon-cyan rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>
      </div>

      {/* Fixed Input Area at Bottom */}
      <div className="flex-shrink-0 border-t border-neon-cyan border-opacity-30 bg-gradient-to-t from-black to-transparent px-4 md:px-6 py-4">
        <div className="max-w-4xl mx-auto w-full">
          <div className="flex gap-2 mb-4 items-center justify-between">
            {/* Left side: Model Selector and Clear button */}
            <div className="flex gap-2">
              {/* Model Selector */}
              <div className="relative" ref={dropdownRef}>
                <button
                  onClick={() => setShowModelDropdown(!showModelDropdown)}
                  className={`neon-btn flex items-center gap-2 px-4 py-2 min-w-[150px] transition`}
                  title="Select model"
                >
                  <span className="truncate flex-1 text-left text-sm">
                    {musicAgentEnabled ? '🎸 Music Agent' : (loadingModels ? 'Loading...' : selectedModel)}
                  </span>
                  <FiChevronDown size={16} />
                </button>
                
                {showModelDropdown && !musicAgentEnabled && (
                  <div className="absolute bottom-full mb-2 left-0 w-full bg-gray-900 border-2 border-neon-cyan rounded shadow-lg z-50 max-h-48 overflow-y-auto">
                    {availableModels.length > 0 ? (
                      availableModels.map((model) => (
                        <button
                          key={model}
                          onClick={() => {
                            setSelectedModel(model);
                            setShowModelDropdown(false);
                          }}
                          className={`block w-full text-left px-4 py-2 hover:bg-gray-800 transition ${
                            selectedModel === model
                              ? 'bg-gray-800 border-l-2 border-neon-cyan text-neon-cyan'
                              : 'text-gray-100'
                          }`}
                        >
                          {model}
                        </button>
                      ))
                    ) : (
                      <div className="px-4 py-2 text-gray-400 text-sm">No models available</div>
                    )}
                  </div>
                )}
              </div>

              <button
                onClick={handleClear}
                className="neon-btn flex items-center gap-2 px-4 py-2"
                title="Clear chat history"
              >
                <FiTrash2 size={18} />
                Clear
              </button>

              {/* Music Agent Toggle Button */}
              <button
                onClick={() => {
                  setMusicAgentEnabled(!musicAgentEnabled);
                  // If enabling music, disable others
                  if (!musicAgentEnabled) {
                    setTtsInputEnabled(false);
                    setTestAgentEnabled(false);
                  }
                }}
                disabled={ttsInputEnabled || testAgentEnabled}
                className={`flex items-center gap-2 px-4 py-2 rounded transition ${
                  musicAgentEnabled
                    ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white border-2 border-purple-400 shadow-lg shadow-purple-500/50'
                    : ttsInputEnabled || testAgentEnabled
                    ? 'neon-btn opacity-50 cursor-not-allowed'
                    : 'neon-btn'
                }`}
                title={
                  ttsInputEnabled || testAgentEnabled
                    ? 'Disable TTS or Agent first'
                    : musicAgentEnabled
                    ? 'Music agent enabled - click to disable'
                    : 'Click to enable music agent'
                }
              >
                <span className="text-xl">🎸</span>
                <span className="text-sm font-semibold hidden sm:inline">
                  {musicAgentEnabled ? 'Music ON' : 'Music'}
                </span>
              </button>

              {/* TTS Input Toggle Button */}
              <button
                onClick={() => {
                  setTtsInputEnabled(!ttsInputEnabled);
                  // If enabling TTS, disable others
                  if (!ttsInputEnabled) {
                    setMusicAgentEnabled(false);
                    setTestAgentEnabled(false);
                  }
                }}
                disabled={musicAgentEnabled || testAgentEnabled}
                className={`flex items-center gap-2 px-4 py-2 rounded transition ${
                  ttsInputEnabled
                    ? 'bg-gradient-to-r from-green-600 to-emerald-600 text-white border-2 border-green-400 shadow-lg shadow-green-500/50'
                    : musicAgentEnabled || testAgentEnabled
                    ? 'neon-btn opacity-50 cursor-not-allowed'
                    : 'neon-btn'
                }`}
                title={
                  musicAgentEnabled || testAgentEnabled
                    ? 'Disable Music or Agent first'
                    : ttsInputEnabled
                    ? 'TTS enabled - generate voice from your input messages'
                    : 'Click to enable TTS generation for your input'
                }
              >
                <span className="text-xl">🔊</span>
                <span className="text-sm font-semibold hidden sm:inline">
                  {ttsInputEnabled ? 'TTS ON' : 'TTS'}
                </span>
              </button>
            </div>

            {/* Test Agent Toggle Button */}
            <button
              onClick={() => {
                setTestAgentEnabled(!testAgentEnabled);
                // If enabling Agent, disable others
                if (!testAgentEnabled) {
                  setMusicAgentEnabled(false);
                  setTtsInputEnabled(false);
                }
              }}
              disabled={musicAgentEnabled || ttsInputEnabled}
              className={`flex items-center gap-2 px-4 py-2 rounded transition ${
                testAgentEnabled
                  ? 'bg-gradient-to-r from-blue-600 to-cyan-600 text-white border-2 border-blue-400 shadow-lg shadow-blue-500/50'
                  : musicAgentEnabled || ttsInputEnabled
                  ? 'neon-btn opacity-50 cursor-not-allowed'
                  : 'neon-btn'
              }`}
              title={
                musicAgentEnabled || ttsInputEnabled
                  ? 'Disable Music or TTS first'
                  : testAgentEnabled
                  ? 'Test agent enabled - click to disable'
                  : 'Click to enable test agent'
              }
            >
              <span className="text-xl">🤖</span>
              <span className="text-sm font-semibold hidden sm:inline">
                {testAgentEnabled ? 'Agent ON' : 'Agent'}
              </span>
            </button>


            {/* Right side: Token Usage Display (Compact) - Only show for default API users */}
            {tokenInfo && tokenInfo.show_token_info && (
              <div className="flex items-center gap-2 px-3 py-2 bg-gray-800 bg-opacity-50 border border-neon-cyan border-opacity-30 rounded whitespace-nowrap">
                <span className="text-xs text-neon-cyan text-opacity-70">
                  {tokenInfo.tokens_remaining}/{tokenInfo.token_limit}
                </span>
                <div className="w-16 h-1.5 bg-gray-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full transition-all duration-300 ${
                      tokenInfo.usage_percentage >= 95 ? 'bg-red-500' :
                      tokenInfo.usage_percentage >= 80 ? 'bg-yellow-500' :
                      'bg-neon-cyan'
                    }`}
                    style={{ width: `${Math.min(tokenInfo.usage_percentage, 100)}%` }}
                  ></div>
                </div>
              </div>
            )}
          </div>

          <form onSubmit={handleSendMessage} className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              className="flex-1 neon-input px-4 py-3 rounded"
              placeholder="Type your message..."
              disabled={isLoading || (tokenInfo && tokenInfo.tokens_remaining <= 0)}
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim() || (tokenInfo && tokenInfo.tokens_remaining <= 0)}
              className="neon-btn px-6 py-3 rounded flex items-center gap-2 disabled:opacity-50"
            >
              <FiSend size={18} />
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
