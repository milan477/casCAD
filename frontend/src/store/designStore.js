import { create } from 'zustand';

const useDesignStore = create((set) => ({
  designs: [],
  currentDesign: null,

  addDesign: (design) =>
    set((state) => ({
      designs: [...state.designs, design],
      currentDesign: design,
    })),

  setCurrentDesign: (design) =>
    set({
      currentDesign: design,
    }),

  clearDesigns: () =>
    set({
      designs: [],
      currentDesign: null,
    }),
}));

export default useDesignStore;
