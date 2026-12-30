<script setup lang="ts">
import '../../styles/tables.css';

// Embedded inventories keep their card's frame and size columns to their content.
defineProps<{ label: string; compact?: boolean; embedded?: boolean; tableClass?: string }>();
</script>

<template>
  <div
    class="odci-table-scroll"
    :class="{ 'odci-table-scroll--embedded': embedded }"
    tabindex="0"
    role="region"
    :aria-label="label"
  >
    <table class="odci-table" :class="[tableClass, { 'odci-table--compact': compact }]">
      <slot />
    </table>
  </div>
</template>

<style>
.odci-table-scroll {
  /* Hidden action labels stay anchored inside their locally scrolling collection. */
  position: relative;
  max-width: 100%;
  overflow-x: auto;
  border: var(--border-width) solid var(--border-default);
  border-radius: var(--radius-card);
  background: var(--bg-surface);
  scrollbar-color: var(--border-default) transparent;
}
.odci-table-scroll--embedded {
  min-width: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
}
/* Only a standalone inventory needs the full browse-table minimum. */
:where(.odci-table-scroll:not(.odci-table-scroll--embedded)) > .odci-table {
  min-width: 900px;
  table-layout: fixed;
}
:where(.odci-table-scroll:not(.odci-table-scroll--embedded)) > .odci-table--compact {
  min-width: 760px;
}
</style>
