import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../store';
import { authAPI } from '../api/client';
import { toast } from 'react-toastify';
import { FiMail, FiLock, FiUser } from 'react-icons/fi';

export default function RegisterPage() {
  const navigate = useNavigate();
  const setToken = useAuthStore((state) => state.setToken);
  const setUser = useAuthStore((state) => state.setUser);

  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [isLoading, setIsLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!formData.username || !formData.email || !formData.password) {
      toast.error('Please fill in all fields');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }

    if (formData.password.length < 8) {
      toast.error('Password must be at least 8 characters');
      return;
    }

    setIsLoading(true);

    try {
      const response = await authAPI.register(
        formData.username,
        formData.email,
        formData.password
      );

      const { user, access_token } = response.data;
      setUser(user);
      setToken(access_token);
      toast.success('Registration successful!');
      navigate('/chat');
    } catch (error) {
      const message = error.response?.data?.error || 'Registration failed';
      toast.error(message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen gradient-bg flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="neon-box p-8 rounded-lg">
          <h1 className="text-4xl font-bold neon-text text-center mb-2">✨ Create Account</h1>
          <p className="text-center text-neon-cyan text-opacity-70 mb-8">Join Neon Chat Bot</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-neon-cyan mb-2 flex items-center gap-2">
                <FiUser size={18} />
                Username
              </label>
              <input
                type="text"
                name="username"
                value={formData.username}
                onChange={handleChange}
                className="w-full neon-input px-4 py-2 rounded"
                placeholder="Choose a username"
                required
              />
            </div>

            <div>
              <label className="block text-neon-cyan mb-2 flex items-center gap-2">
                <FiMail size={18} />
                Email
              </label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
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
                name="password"
                value={formData.password}
                onChange={handleChange}
                className="w-full neon-input px-4 py-2 rounded"
                placeholder="Min. 8 characters"
                required
              />
              <p className="text-xs text-neon-cyan text-opacity-50 mt-1">
                Must contain uppercase letter and number
              </p>
            </div>

            <div>
              <label className="block text-neon-cyan mb-2 flex items-center gap-2">
                <FiLock size={18} />
                Confirm Password
              </label>
              <input
                type="password"
                name="confirmPassword"
                value={formData.confirmPassword}
                onChange={handleChange}
                className="w-full neon-input px-4 py-2 rounded"
                placeholder="Confirm your password"
                required
              />
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full neon-btn py-3 rounded font-bold text-lg mt-6 disabled:opacity-50"
            >
              {isLoading ? 'Creating Account...' : 'Register'}
            </button>
          </form>

          <p className="text-center text-neon-cyan text-opacity-70 mt-6">
            Already have an account?{' '}
            <Link to="/login" className="text-neon-pink font-bold hover:underline">
              Login here
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
