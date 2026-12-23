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
      path: "/explore",
      name: "explore",
      component: () => import("../views/ExploreView.vue"),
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

export default router;
