// src/stores/useDemoStore.js
import { create } from 'zustand';

export const useDemoStore = create((set) => ({
  demoData: [],
  setDemoData: (data) => set({ demoData: data }),
}));
