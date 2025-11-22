import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore, useChatStore } from '../store';
import { authAPI } from '../api/client';
import { toast } from 'react-toastify';
import { FiMail, FiLock } from 'react-icons/fi';

export default function LoginPage() {
  const navigate = useNavigate();
  const setToken = useAuthStore((state) => state.setToken);
  const setUser = useAuthStore((state) => state.setUser);
  const clearMessages = useChatStore((state) => state.clearMessages);

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!email || !password) {
      toast.error('Please fill in all fields');
      return;
    }

    setIsLoading(true);

    try {
      const response = await authAPI.login(email, password);
      const { user, access_token } = response.data;

      setUser(user);
      setToken(access_token);
      clearMessages();
      toast.success('Login successful!');
      navigate('/chat');
    } catch (error) {
      const message = error.response?.data?.error || 'Login failed';
      toast.error(message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen gradient-bg flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="neon-box p-8 rounded-lg">
          <h1 className="text-4xl font-bold neon-text text-center mb-2">✨ Neon Chat Bot</h1>
          <p className="text-center text-neon-cyan text-opacity-70 mb-8">Login to continue</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-neon-cyan mb-2 flex items-center gap-2">
                <FiMail size={18} />
                Email
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full neon-input px-4 py-2 rounded"
                placeholder="Enter your email"
                required
              />
            </div>

            <div>
              <label className="block text-neon-cyan mb-2 flex items-center gap-2">
                <FiLock size={18} />
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full neon-input px-4 py-2 rounded"
                placeholder="Enter your password"
                required
              />
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full neon-btn py-3 rounded font-bold text-lg mt-6 disabled:opacity-50"
            >
              {isLoading ? 'Logging in...' : 'Login'}
            </button>
          </form>

          <p className="text-center text-neon-cyan text-opacity-70 mt-6">
            Don't have an account?{' '}
            <Link to="/register" className="text-neon-pink font-bold hover:underline">
              Register here
            </Link>
          </p>

          <div className="mt-6 pt-6 border-t border-neon-cyan border-opacity-30">
            <p className="text-xs text-neon-cyan text-opacity-50 text-center">
              Demo Credentials (if available):
            </p>
            <p className="text-xs text-neon-cyan text-opacity-70 text-center mt-2">
              Email: demo@example.com<br/>
              Password: Demo@123
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
