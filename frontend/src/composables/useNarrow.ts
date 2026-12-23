import { readonly, ref } from "vue";

// Same limit as Tailwind's md:, for layout that CSS can't reach, such as inside charts
const query = window.matchMedia("(max-width: 767px)");
const narrow = ref(query.matches);
query.addEventListener("change", (e) => (narrow.value = e.matches));

/** True on phones and other narrow windows. */
export const useNarrow = () => readonly(narrow);
