import { ref, shallowRef } from "vue";

/** Loads data for one view. If load() is called again meanwhile, the older result is dropped. */
export function useLoad<T>(request: () => Promise<T>) {
  const data = shallowRef<T | null>(null);
  const loading = ref(true);
  const error = ref<string | null>(null);
  let latest = 0;

  async function load() {
    const id = ++latest;
    loading.value = true;
    error.value = null;
    try {
      const result = await request();
      if (id === latest) data.value = result;
    } catch (e) {
      if (id === latest) error.value = (e as Error).message;
    } finally {
      if (id === latest) loading.value = false;
    }
  }

  return { data, loading, error, load };
}
