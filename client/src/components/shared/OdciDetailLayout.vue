<script setup lang="ts">
withDefaults(
  defineProps<{
    sidebar?: 'compact' | 'expanded' | 'filter' | 'source' | 'tools' | 'none';
    position?: 'left' | 'right';
    collapse?: 'detail' | 'navigation' | 'drawer';
    joined?: boolean;
  }>(),
  { sidebar: 'compact', position: 'right', collapse: 'detail', joined: false },
);
</script>

<template>
  <!-- Keep entity cards and their semantic ordering in the caller; this component owns only the tracks. -->
  <div
    class="odci-detail-layout"
    :class="[
      `odci-detail-layout--${sidebar}`,
      `odci-detail-layout--${position}`,
      `odci-detail-layout--collapse-${collapse}`,
      { 'odci-detail-layout--joined': joined },
    ]"
  >
    <slot />
  </div>
</template>

<style scoped>
.odci-detail-layout {
  --layout-sidebar-width: var(--layout-sidebar-compact);

  display: grid;
  grid-template-columns: minmax(0, 1fr) var(--layout-sidebar-width);
  gap: var(--layout-column-gap);
  align-items: start;
  min-width: 0;
}
.odci-detail-layout > :deep(*) {
  min-width: 0;
}
.odci-detail-layout--left {
  grid-template-columns: var(--layout-sidebar-width) minmax(0, 1fr);
}
.odci-detail-layout--expanded {
  --layout-sidebar-width: var(--layout-sidebar-expanded);
}
.odci-detail-layout--filter {
  --layout-sidebar-width: var(--layout-sidebar-filter);
}
.odci-detail-layout--source {
  --layout-sidebar-width: var(--layout-sidebar-source);
}
.odci-detail-layout--tools {
  --layout-sidebar-width: var(--layout-sidebar-tools);
}
.odci-detail-layout--none {
  grid-template-columns: minmax(0, 1fr);
}
.odci-detail-layout--joined {
  /* A canvas and its bordered inspector form one continuous workspace surface. */
  gap: 0;
  align-items: stretch;
}

@media (max-width: 1100px) {
  .odci-detail-layout--collapse-detail {
    grid-template-columns: minmax(0, 1fr);
  }
  .odci-detail-layout--source {
    --layout-sidebar-width: var(--layout-sidebar-compact);
  }
}
@media (max-width: 1023px) {
  .odci-detail-layout--filter {
    --layout-sidebar-width: var(--layout-sidebar-filter-narrow);
  }
}
@media (max-width: 900px) {
  .odci-detail-layout--collapse-navigation {
    grid-template-columns: minmax(0, 1fr);
  }
}
@media (max-width: 720px) {
  .odci-detail-layout--collapse-drawer {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
