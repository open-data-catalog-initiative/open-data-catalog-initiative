<script setup lang="ts">
import OdciDetailLayout from './OdciDetailLayout.vue';

withDefaults(
  defineProps<{
    as?: 'div' | 'section';
    pattern: 'collection' | 'entity' | 'branded' | 'workspace';
    breadcrumbs?: 'external' | 'integrated';
    navigationScope?: 'page' | 'main' | 'section';
    sidebar?: 'compact' | 'expanded';
  }>(),
  { as: 'div', breadcrumbs: 'external', navigationScope: 'page', sidebar: 'expanded' },
);
</script>

<template>
  <!-- Containers keep their existing width; composition owns only sequence and navigation scope. -->
  <component
    :is="as"
    class="odci-page-composition"
    :data-composition="pattern"
    :data-breadcrumb-placement="breadcrumbs"
    :data-navigation-scope="navigationScope"
  >
    <slot v-if="breadcrumbs === 'external'" name="breadcrumbs" />
    <div v-if="$slots.hero" class="odci-page-composition__hero">
      <slot v-if="breadcrumbs === 'integrated'" name="breadcrumbs" />
      <slot name="hero" />
    </div>
    <slot name="metadata" />
    <slot v-if="navigationScope === 'page'" name="navigation" />
    <OdciDetailLayout v-if="$slots.sidebar" :sidebar="sidebar">
      <div class="odci-page-composition__main">
        <slot v-if="navigationScope !== 'page'" name="navigation" />
        <slot />
      </div>
      <aside><slot name="sidebar" /></aside>
    </OdciDetailLayout>
    <template v-else>
      <slot v-if="navigationScope !== 'page'" name="navigation" />
      <slot />
    </template>
    <slot name="footer" />
  </component>
</template>

<style scoped>
.odci-page-composition,
.odci-page-composition__main,
.odci-page-composition__hero {
  min-width: 0;
}
.odci-page-composition__hero {
  margin-bottom: var(--layout-section-gap);
}
.odci-page-composition__hero :deep(.odci-page-header) {
  margin-bottom: 0;
}
.odci-page-composition[data-composition='branded'] > .odci-page-composition__hero {
  /* Painted browse regions already meet the result container's shared section gutter. */
  margin-bottom: 0;
}
.odci-page-composition aside {
  display: grid;
  min-width: 0;
  align-content: start;
  gap: var(--layout-card-gap);
}
</style>
