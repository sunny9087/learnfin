// src/stores/useAuthStore.js
import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null, // store logged-in user
  setUser: (user) => set({ user }),
  logout: () => set({ user: null }),
}));
