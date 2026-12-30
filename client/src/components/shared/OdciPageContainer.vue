<script setup lang="ts">
// Standalone pages and hero copy share one width; embedded panels inherit their parent's gutters.
withDefaults(
  defineProps<{
    as?: 'div' | 'main' | 'section';
    embedded?: boolean;
  }>(),
  { as: 'div', embedded: false },
);
</script>

<template>
  <component
    :is="as"
    class="odci-page-container"
    :class="{ container: !embedded, 'odci-page-container--embedded': embedded }"
    :data-page-container="embedded ? undefined : ''"
  >
    <slot />
  </component>
</template>

<style scoped>
.odci-page-container {
  box-sizing: border-box;
  min-width: 0;
}
.odci-page-container:not(.odci-page-container--embedded) {
  /* The cap includes responsive gutters so every page section lines up with its breadcrumb. */
  width: 100%;
  max-width: var(--layout-container-wide);
  padding-inline: var(--app-page-padding);
  margin-inline: auto;
}
</style>
