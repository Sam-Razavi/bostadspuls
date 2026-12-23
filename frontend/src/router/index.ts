import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior: (_to, _from, saved) => saved ?? { top: 0 },
  routes: [
    {
      path: "/",
      name: "dashboard",
      component: () => import("../views/DashboardView.vue"),
    },
    {
      path: "/trends",
      name: "trends",
      component: () => import("../views/TrendsView.vue"),
    },
    {
      path: "/regions",
      name: "regions",
      component: () => import("../views/RegionsView.vue"),
    },
    {
      path: "/map",
      name: "map",
      component: () => import("../views/MapView.vue"),
    },
    {
      path: "/municipalities",
      name: "municipalities",
      component: () => import("../views/MunicipalitiesView.vue"),
    },
    {
      path: "/municipalities/:code",
      name: "municipality",
      component: () => import("../views/MunicipalityView.vue"),
      props: true,
    },
    {
      path: "/affordability",
      name: "affordability",
      component: () => import("../views/AffordabilityView.vue"),
    },
    {
      path: "/distribution",
      name: "distribution",
      component: () => import("../views/DistributionView.vue"),
    },
    {
      path: "/by-type",
      name: "by-type",
      component: () => import("../views/ByTypeView.vue"),
    },
    {
      path: "/compare",
      name: "compare",
      component: () => import("../views/CompareView.vue"),
    },
    {
      path: "/:pathMatch(.*)*",
      name: "not-found",
      component: () => import("../views/NotFoundView.vue"),
    },
  ],
});

// Publishing a new version replaces the script files, so a tab that was already open can't load
// its next page. Fetch that page from the server instead, but don't keep trying if that fails too.
router.onError((_error, to) => {
  const key = "last-reload";
  if (Date.now() - Number(sessionStorage.getItem(key)) < 10_000) return;
  sessionStorage.setItem(key, String(Date.now()));
  window.location.assign(router.resolve(to.fullPath).href);
});

export default router;
