import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore, useChatStore } from '../store';
import { FiLogOut, FiSettings } from 'react-icons/fi';
import SettingsModal from './SettingsModal';

export default function Header({ onSettingsSaved }) {
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);
  const clearMessages = useChatStore((state) => state.clearMessages);
  const [showSettings, setShowSettings] = useState(false);

  const handleLogout = () => {
    logout();
    clearMessages();
    navigate('/login');
  };

  return (
    <>
      <header className="gradient-bg border-b-2 border-neon-cyan border-opacity-30 px-6 py-4">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold neon-text">✨ Neon Chat Bot</h1>
            {user && <p className="text-sm text-neon-cyan mt-1">Welcome, {user.username}</p>}
          </div>
          <div className="flex gap-4 items-center">
            <button
              onClick={() => setShowSettings(true)}
              className="flex items-center gap-2 neon-btn text-sm"
            >
              <FiSettings size={18} />
              Settings
            </button>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 neon-btn text-sm"
            >
              <FiLogOut size={18} />
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Settings Modal */}
      <SettingsModal 
        isOpen={showSettings} 
        onClose={() => setShowSettings(false)}
        onSave={onSettingsSaved}
      />
    </>
  );
}
