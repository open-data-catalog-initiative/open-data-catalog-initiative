<script setup lang="ts">
withDefaults(
  defineProps<{
    label: string;
    tone?: 'neutral' | 'success' | 'warning' | 'danger' | 'info';
    withIndicator?: boolean;
  }>(),
  { tone: 'neutral', withIndicator: false },
);
</script>

<template>
  <span
    class="odci-status-badge"
    :class="[`odci-status-badge--${tone}`, { 'odci-status-badge--with-indicator': withIndicator }]"
  >
    <span v-if="withIndicator" class="odci-status-badge__indicator" aria-hidden="true" />
    <slot name="leading" />
    {{ label }}
  </span>
</template>

<style scoped>
.odci-status-badge {
  display: inline-flex;
  min-height: 24px;
  align-items: center;
  gap: var(--space-1);
  padding-inline: var(--space-2);
  border-radius: var(--radius-pill);
  font-size: var(--font-size-badge);
  font-weight: 600;
  white-space: nowrap;
}
.odci-status-badge--with-indicator {
  gap: var(--space-2);
}
.odci-status-badge__indicator {
  width: 6px;
  height: 6px;
  flex: 0 0 auto;
  border-radius: var(--radius-pill);
  background: currentColor;
}
.odci-status-badge--neutral {
  background: var(--status-neutral-bg);
  color: var(--fg-primary);
}
.odci-status-badge--success {
  background: var(--status-success-bg);
  color: var(--status-success);
}
.odci-status-badge--warning {
  background: var(--status-warning-bg);
  color: var(--status-warning);
}
.odci-status-badge--danger {
  background: var(--status-danger-bg);
  color: var(--status-danger);
}
.odci-status-badge--info {
  background: var(--status-info-bg);
  color: var(--status-info);
}
</style>
