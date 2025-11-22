import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useSettingsStore } from '../store';
import { settingsAPI } from '../api/client';
import { toast } from 'react-toastify';
import { FiSave, FiKey, FiToggleLeft, FiToggleRight, FiX } from 'react-icons/fi';

export default function SettingsModal({ isOpen, onClose, onSave }) {
  const setApiConfig = useSettingsStore((state) => state.setApiConfig);
  const [useDefaultApi, setUseDefaultApi] = useState(true);
  const [apiKey, setApiKey] = useState('');
  const [baseUrl, setBaseUrl] = useState('');
  const [model, setModel] = useState('gpt-3.5-turbo');
  const [voiceChoice, setVoiceChoice] = useState('alloy');
  const [voiceFilesPath, setVoiceFilesPath] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isFetching, setIsFetching] = useState(true);
  const [showApiKey, setShowApiKey] = useState(false);
  const modalRef = useRef(null);

  // Close modal when clicking outside
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (modalRef.current && !modalRef.current.contains(e.target)) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [isOpen, onClose]);

  // Prevent body scroll when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
      return () => {
        document.body.style.overflow = 'unset';
      };
    }
  }, [isOpen]);

  const fetchApiConfig = useCallback(async () => {
    try {
      const response = await settingsAPI.getApiConfig();
      const config = response.data;
      setUseDefaultApi(config.use_default_api);
      setBaseUrl(config.base_url || 'https://api.openai.com/v1');
      setModel(config.model || 'gpt-3.5-turbo');
      setVoiceChoice(config.voice_choice || 'alloy');
      setVoiceFilesPath(config.voice_files_path || '');
      setApiConfig(config);
    } catch (error) {
      toast.error('Failed to load API config');
    } finally {
      setIsFetching(false);
    }
  }, [setApiConfig]);

  useEffect(() => {
    if (isOpen) {
      fetchApiConfig();
    }
  }, [isOpen, fetchApiConfig]);

  const handleSave = async () => {
    if (!useDefaultApi && !apiKey) {
      toast.error('API key is required when not using default API');
      return;
    }

    // Base URL is optional now - will default to OpenAI official endpoint
    // But validate it's a valid URL if provided
    if (!useDefaultApi && baseUrl) {
      try {
        new URL(baseUrl);
      } catch (e) {
        toast.error('Invalid Base URL format. Please enter a valid URL.');
        return;
      }
    }

    setIsLoading(true);

    try {
      const response = await settingsAPI.updateApiConfig(
        useDefaultApi,
        apiKey,
        baseUrl || 'https://api.openai.com/v1', // Default to OpenAI if empty
        model,
        voiceChoice,
        voiceFilesPath
      );
      setApiConfig(response.data.settings);
      toast.success('Settings saved successfully!');
      setApiKey(''); // Clear API key from form after save
      
      // Call onSave callback if provided to refresh token info
      if (onSave) {
        onSave();
      }
      
      onClose();
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to save settings');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancel = () => {
    setApiKey('');
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 modal-backdrop">
      {/* Modal Container */}
      <div
        ref={modalRef}
        className="bg-gradient-to-br from-gray-900 via-blue-900 to-black rounded-lg border-2 border-neon-cyan w-full max-w-2xl max-h-[90vh] overflow-hidden flex flex-col modal-content shadow-2xl"
      >
        {/* Modal Header */}
        <div className="flex justify-between items-center p-6 border-b border-neon-cyan border-opacity-30 flex-shrink-0">
          <h2 className="text-2xl font-bold neon-text">⚙️ Settings</h2>
          <button
            onClick={handleCancel}
            className="text-neon-cyan hover:text-neon-pink transition-colors"
            title="Close settings"
          >
            <FiX size={24} />
          </button>
        </div>

        {/* Modal Content - Scrollable */}
        <div className="overflow-y-auto flex-1 p-6">
          {isFetching ? (
            <div className="flex items-center justify-center h-full">
              <div className="text-xl neon-text">Loading...</div>
            </div>
          ) : (
            <div className="space-y-6">
              {/* API Configuration Section */}
              <div className="pb-6 border-b border-neon-cyan border-opacity-30">
                <h3 className="text-lg font-bold text-neon-cyan mb-4">OpenAI API Configuration</h3>

                {/* Use Default API Toggle */}
                <div className="mb-6">
                  <div className="flex items-center justify-between p-4 bg-neon-cyan bg-opacity-10 rounded-lg border border-neon-cyan border-opacity-20">
                    <div>
                      <label className="text-neon-cyan font-semibold flex items-center gap-2">
                        {useDefaultApi ? (
                          <FiToggleRight size={24} className="text-green-400" />
                        ) : (
                          <FiToggleLeft size={24} className="text-neon-pink" />
                        )}
                        {useDefaultApi ? 'Using Default API' : 'Using Custom API'}
                      </label>
                      <p className="text-sm text-neon-cyan text-opacity-60 mt-1">
                        {useDefaultApi
                          ? 'Using shared default OpenAI API key'
                          : 'Using your own OpenAI API key'}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setUseDefaultApi(!useDefaultApi)}
                      className="neon-btn px-4 py-2 text-sm flex-shrink-0"
                    >
                      Switch
                    </button>
                  </div>
                </div>

                {/* Custom API Key Section */}
                {!useDefaultApi && (
                  <div className="space-y-4 p-4 bg-neon-pink bg-opacity-5 rounded-lg border border-neon-pink border-opacity-30">
                    <div>
                      <label className="block text-neon-cyan mb-2 flex items-center gap-2">
                        <FiKey size={18} />
                        OpenAI API Key
                      </label>
                      <input
                        type={showApiKey ? 'text' : 'password'}
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        className="w-full neon-input px-4 py-2 rounded"
                        placeholder="sk-..."
                      />
                      <button
                        type="button"
                        onClick={() => setShowApiKey(!showApiKey)}
                        className="text-xs text-neon-cyan mt-1 hover:underline"
                      >
                        {showApiKey ? 'Hide' : 'Show'} API Key
                      </button>
                    </div>

                    <div>
                      <label className="block text-neon-cyan mb-2">
                        Base URL (Optional)
                        <span className="text-xs text-neon-cyan text-opacity-50 ml-2">
                          - For transferred APIs like yunai.chat
                        </span>
                      </label>
                      <input
                        type="text"
                        value={baseUrl}
                        onChange={(e) => setBaseUrl(e.target.value)}
                        className="w-full neon-input px-4 py-2 rounded"
                        placeholder="https://api.openai.com/v1"
                      />
                      <p className="text-xs text-neon-cyan text-opacity-50 mt-1">
                        💡 Leave default for OpenAI official, or use custom endpoints like https://yunai.chat/v1
                      </p>
                    </div>

                    <div>
                      <label className="block text-neon-cyan mb-2">Model</label>
                      <select
                        value={model}
                        onChange={(e) => setModel(e.target.value)}
                        className="w-full neon-input px-4 py-2 rounded"
                      >
                        <option value="gpt-3.5-turbo">GPT-3.5 Turbo</option>
                        <option value="gpt-4">GPT-4</option>
                        <option value="gpt-4-turbo">GPT-4 Turbo</option>
                      </select>
                    </div>

                    <p className="text-xs text-neon-cyan text-opacity-50">
                      🔒 Your API key is encrypted and only used for your requests.
                    </p>
                  </div>
                )}

                {useDefaultApi && (
                  <div className="p-4 bg-neon-cyan bg-opacity-5 rounded-lg border border-neon-cyan border-opacity-30">
                    <p className="text-sm text-neon-cyan text-opacity-70">
                      📝 Default API is managed by the administrator. You can switch to use your own API key anytime.
                    </p>
                  </div>
                )}
              </div>

              {/* Voice Settings Section */}
              <div className="pb-6 border-b border-neon-cyan border-opacity-30">
                <h3 className="text-lg font-bold text-neon-cyan mb-4">🎤 Voice Settings</h3>
                
                <div className="space-y-4">
                  {/* Voice Selection */}
                  <div>
                    <label className="block text-neon-cyan mb-2">
                      Select Voice for TTS
                    </label>
                    <select
                      value={voiceChoice}
                      onChange={(e) => setVoiceChoice(e.target.value)}
                      className="w-full neon-input px-4 py-2 rounded"
                    >
                      <option value="alloy">Alloy (Neutral)</option>
                      <option value="echo">Echo (Deep)</option>
                      <option value="fable">Fable (Narrative)</option>
                      <option value="onyx">Onyx (Dark)</option>
                      <option value="nova">Nova (Bright)</option>
                      <option value="shimmer">Shimmer (Clear)</option>
                    </select>
                    <p className="text-xs text-neon-cyan text-opacity-50 mt-1">
                      💬 Choose your preferred voice for text-to-speech responses
                    </p>
                  </div>

                  {/* Voice Files Path */}
                  <div>
                    <label className="block text-neon-cyan mb-2">
                      Voice Files Storage Path (Optional)
                    </label>
                    <input
                      type="text"
                      value={voiceFilesPath}
                      onChange={(e) => setVoiceFilesPath(e.target.value)}
                      className="w-full neon-input px-4 py-2 rounded"
                      placeholder="e.g., C:\Users\YourName\Documents\voice_files"
                    />
                    <p className="text-xs text-neon-cyan text-opacity-50 mt-1">
                      📁 Path to save voice files. Two folders will be created:
                    </p>
                    <ul className="text-xs text-neon-cyan text-opacity-50 mt-1 ml-4 list-disc">
                      <li><code className="text-neon-pink">response_voices/</code> - for AI response audio files</li>
                      <li><code className="text-neon-pink">tts_generated/</code> - for TTS generated files</li>
                    </ul>
                  </div>
                </div>
              </div>

              {/* Info Box */}
              <div className="p-4 bg-neon-purple bg-opacity-10 rounded-lg border border-neon-purple border-opacity-30">
                <h4 className="text-neon-purple font-bold mb-2">ℹ️ How to get your API Key</h4>
                <ol className="text-sm text-neon-cyan text-opacity-70 space-y-1 list-decimal list-inside">
                  <li>Go to <a href="https://platform.openai.com" target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:underline">platform.openai.com</a></li>
                  <li>Navigate to API Keys section</li>
                  <li>Create a new secret key</li>
                  <li>Copy and paste it here</li>
                </ol>
                <div className="mt-3 pt-3 border-t border-neon-purple border-opacity-20">
                  <p className="text-xs text-neon-cyan text-opacity-70">
                    🌐 <strong>Transferred APIs:</strong> You can also use transferred API services like yunai.chat, openai-proxy, etc. 
                    Just enter the API key and custom base URL (e.g., https://yunai.chat/v1).
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer - Always visible */}
        <div className="flex gap-4 p-6 border-t border-neon-cyan border-opacity-30 flex-shrink-0 bg-gradient-to-r from-black to-transparent">
          <button
            onClick={handleSave}
            disabled={isLoading || isFetching}
            className="neon-btn px-6 py-2 rounded font-bold flex items-center gap-2 disabled:opacity-50"
          >
            <FiSave size={18} />
            {isLoading ? 'Saving...' : 'Save'}
          </button>
          <button
            onClick={handleCancel}
            className="px-6 py-2 rounded font-bold border-2 border-neon-cyan text-neon-cyan hover:bg-neon-cyan hover:text-neon-black transition-all"
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}
