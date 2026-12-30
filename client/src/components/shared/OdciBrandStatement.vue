<script setup lang="ts">
import { branding } from '../../services/branding';
withDefaults(defineProps<{ message?: string; size?: 'compact' | 'detail' }>(), {
  size: 'detail',
});
</script>

<template>
  <p class="odci-brand-statement" :data-brand-size="size" aria-hidden="true">
    {{ message ?? branding.headline }}<span></span>
  </p>
</template>

<style scoped>
.odci-brand-statement {
  color: var(--link-hover);
  font-size: var(--font-size-section-heading);
  font-weight: 700;
  line-height: 1.15;
  margin: 0;
  overflow-wrap: anywhere;
}
.odci-brand-statement span {
  display: block;
  width: 2.5rem;
  height: 3px;
  margin-top: var(--space-3);
  background: var(--brand-motif);
}
.odci-brand-statement[data-brand-size='compact'] {
  font-size: var(--font-size-card-title);
}
</style>
