import React, { useState, useEffect } from 'react';
import Header from '../components/Header';
import { useSettingsStore } from '../store';
import { settingsAPI } from '../api/client';
import { toast } from 'react-toastify';
import { FiSave, FiKey, FiToggleLeft, FiToggleRight } from 'react-icons/fi';

export default function SettingsPage() {
  const setApiConfig = useSettingsStore((state) => state.setApiConfig);
  const [useDefaultApi, setUseDefaultApi] = useState(true);
  const [apiKey, setApiKey] = useState('');
  const [baseUrl, setBaseUrl] = useState('');
  const [model, setModel] = useState('gpt-3.5-turbo');
  const [isLoading, setIsLoading] = useState(false);
  const [isFetching, setIsFetching] = useState(true);
  const [showApiKey, setShowApiKey] = useState(false);

  useEffect(() => {
    fetchApiConfig();
  }, []);

  const fetchApiConfig = async () => {
    try {
      const response = await settingsAPI.getApiConfig();
      const config = response.data;
      setUseDefaultApi(config.use_default_api);
      setBaseUrl(config.base_url || 'https://api.openai.com/v1');
      setModel(config.model || 'gpt-3.5-turbo');
      setApiConfig(config);
    } catch (error) {
      toast.error('Failed to load API config');
    } finally {
      setIsFetching(false);
    }
  };

  const handleSave = async () => {
    if (!useDefaultApi && !apiKey) {
      toast.error('API key is required when not using default API');
      return;
    }

    if (!useDefaultApi && !baseUrl) {
      toast.error('Base URL is required');
      return;
    }

    setIsLoading(true);

    try {
      const response = await settingsAPI.updateApiConfig(
        useDefaultApi,
        apiKey,
        baseUrl,
        model
      );
      setApiConfig(response.data.settings);
      toast.success('Settings saved successfully!');
      setApiKey(''); // Clear API key from form after save
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to save settings');
    } finally {
      setIsLoading(false);
    }
  };

  if (isFetching) {
    return (
      <div className="min-h-screen gradient-bg">
        <Header />
        <div className="flex items-center justify-center h-screen">
          <div className="text-2xl neon-text">Loading...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen gradient-bg">
      <Header />

      <div className="max-w-2xl mx-auto p-4 md:p-6">
        <div className="neon-box rounded-lg p-8">
          <h2 className="text-2xl font-bold neon-text mb-6">⚙️ Settings</h2>

          {/* API Configuration Section */}
          <div className="mb-8 pb-8 border-b border-neon-cyan border-opacity-30">
            <h3 className="text-xl font-bold text-neon-cyan mb-4">OpenAI API Configuration</h3>

            {/* Use Default API Toggle */}
            <div className="mb-6">
              <div className="flex items-center justify-between p-4 bg-neon-cyan bg-opacity-10 rounded-lg border border-neon-cyan border-opacity-20">
                <div>
                  <label className="text-neon-cyan font-semibold flex items-center gap-2">
                    {useDefaultApi ? (
                      <FiToggleRight size={24} className="text-neon-green" />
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
                  className="neon-btn px-4 py-2 text-sm"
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
                  <label className="block text-neon-cyan mb-2">Base URL</label>
                  <input
                    type="text"
                    value={baseUrl}
                    onChange={(e) => setBaseUrl(e.target.value)}
                    className="w-full neon-input px-4 py-2 rounded"
                    placeholder="https://api.openai.com/v1"
                  />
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
                  💡 Your API key is encrypted and only used for your requests.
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

          {/* Save Button */}
          <div className="flex gap-4">
            <button
              onClick={handleSave}
              disabled={isLoading}
              className="neon-btn px-6 py-3 rounded font-bold flex items-center gap-2 disabled:opacity-50"
            >
              <FiSave size={18} />
              {isLoading ? 'Saving...' : 'Save Settings'}
            </button>
            <button
              onClick={() => fetchApiConfig()}
              className="px-6 py-3 rounded font-bold border-2 border-neon-cyan text-neon-cyan hover:bg-neon-cyan hover:text-neon-black transition-all"
            >
              Cancel
            </button>
          </div>

          {/* Info Box */}
          <div className="mt-8 p-4 bg-neon-purple bg-opacity-10 rounded-lg border border-neon-purple border-opacity-30">
            <h4 className="text-neon-purple font-bold mb-2">ℹ️ How to get your API Key</h4>
            <ol className="text-sm text-neon-cyan text-opacity-70 space-y-1 list-decimal list-inside">
              <li>Go to <a href="https://platform.openai.com" target="_blank" rel="noopener noreferrer" className="text-neon-blue hover:underline">platform.openai.com</a></li>
              <li>Navigate to API Keys section</li>
              <li>Create a new secret key</li>
              <li>Copy and paste it here</li>
            </ol>
          </div>
        </div>
      </div>
    </div>
  );
}
