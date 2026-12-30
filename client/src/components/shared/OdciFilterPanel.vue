<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, useId } from 'vue';
import { Filter, ChevronDown } from '@lucide/vue';
// Catalogue pages supply filter choices and reset behavior; the panel owns their presentation.
const props = withDefaults(
  defineProps<{
    activeCount?: number;
    title?: string;
    headingId?: string;
    clearDisabled?: boolean;
    disclosure?: boolean;
    layout?: 'rail' | 'toolbar' | 'grid';
  }>(),
  { activeCount: 0, title: 'Filters', clearDisabled: false, disclosure: true, layout: 'rail' },
);
defineEmits<{ clear: [] }>();
// One filter body serves desktop and mobile; only its disclosure changes with available space.
const media = window.matchMedia?.('(max-width: 900px)');
const narrow = ref(props.disclosure && (media?.matches ?? false));
const open = ref(false);
const trigger = ref<HTMLButtonElement | null>(null);
const body = ref<HTMLElement | null>(null);
const footer = ref<HTMLElement | null>(null);
const panelId = useId();
function syncViewport() {
  // Keep keyboard users on a visible control when the catalogue changes layout.
  const wasTrigger = document.activeElement === trigger.value;
  narrow.value = props.disclosure && (media?.matches ?? false);
  if (
    narrow.value &&
    !open.value &&
    [body.value, footer.value].some((section) => section?.contains(document.activeElement))
  )
    void nextTick(() => trigger.value?.focus());
  else if (!narrow.value && wasTrigger)
    void nextTick(() => body.value?.querySelector<HTMLElement>('input,button,select')?.focus());
}
function escape(event: KeyboardEvent) {
  // Nested widgets consume their own Escape before the surrounding filter surface closes.
  if (event.defaultPrevented || !open.value || !narrow.value) return;
  event.preventDefault();
  open.value = false;
  void nextTick(() => trigger.value?.focus());
}
onMounted(() => media?.addEventListener('change', syncViewport));
onBeforeUnmount(() => media?.removeEventListener('change', syncViewport));
</script>
<template>
  <aside class="odci-filter-panel" :class="`odci-filter-panel--${layout}`" @keydown.esc="escape">
    <!-- Filter recovery stays visible even when the narrow-screen choices are collapsed. -->
    <div class="odci-filter-panel__heading">
      <slot name="heading">
        <h2 :id="headingId">
          <button
            v-if="narrow"
            ref="trigger"
            type="button"
            class="odci-filter-panel__trigger"
            :aria-expanded="open"
            :aria-controls="panelId"
            @click="open = !open"
          >
            <Filter aria-hidden="true" /> {{ title }}
            <span v-if="activeCount">({{ activeCount }})</span>
            <ChevronDown aria-hidden="true" />
          </button>
          <template v-else>{{ title }}</template>
        </h2>
        <button
          class="odci-filter-panel__clear"
          type="button"
          :disabled="clearDisabled"
          @click="$emit('clear')"
        >
          Clear all
        </button>
      </slot>
    </div>
    <div v-if="$slots.search" class="odci-filter-panel__search">
      <slot name="search" />
    </div>
    <div ref="body" :id="panelId" v-show="!narrow || open" class="odci-filter-panel__body">
      <slot />
    </div>
    <div
      v-if="$slots.footer"
      ref="footer"
      v-show="!narrow || open"
      class="odci-filter-panel__footer"
    >
      <slot name="footer" />
    </div>
  </aside>
</template>
<style scoped>
/* One calm filter surface keeps catalogue choices aligned across pages and themes. */
.odci-filter-panel {
  /* Slotted controls own their markup and inherit the panel's presentation. */
  --filter-control-height: var(--form-control-height);
  --filter-label-color: var(--fg-secondary);

  min-width: 0;
  align-self: start;
  padding: var(--space-4);
  border: var(--border-width) solid var(--border-default);
  border-radius: var(--radius-card);
  background: var(--bg-surface);
  color: var(--fg-primary);
  box-shadow: var(--shadow-xs);
}
.odci-filter-panel__heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}
.odci-filter-panel__heading :deep(h2) {
  margin: 0;
  color: var(--fg-heading);
  font-size: var(--font-size-control);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-heading);
}
.odci-filter-panel__heading :deep(button) {
  flex-shrink: 0;
  padding: var(--space-1) 0;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--link-color);
  font: inherit;
  font-size: var(--font-size-small);
  font-weight: var(--font-weight-semibold);
  cursor: pointer;
}
.odci-filter-panel__heading :deep(button:hover:not(:disabled):not(.odci-filter-panel__trigger)) {
  color: var(--link-hover);
  text-decoration: underline;
}
.odci-filter-panel__heading :deep(button:disabled) {
  color: var(--fg-muted);
  cursor: default;
}
.odci-filter-panel__heading :deep(button:focus-visible) {
  outline: var(--focus-width) solid var(--focus-ring);
  outline-offset: var(--focus-offset);
}
.odci-filter-panel__search {
  margin-bottom: var(--space-4);
}
.odci-filter-panel__body {
  display: grid;
  align-content: start;
  gap: var(--space-4);
}
.odci-filter-panel__footer {
  margin-top: var(--space-4);
  color: var(--fg-muted);
  font-size: var(--font-size-small);
  font-weight: normal;
}
.odci-filter-panel__footer :deep(p) {
  margin: 0;
  color: inherit;
  font: inherit;
}
/* Field labels describe the choice; selected values retain the same regular emphasis. */
.odci-filter-panel :deep(.odci-filter-panel__field) {
  display: grid;
  min-width: 0;
  gap: var(--space-2);
}
.odci-filter-panel :deep(.odci-filter-panel__field),
.odci-filter-panel :deep(legend),
.odci-filter-panel :deep(h3),
.odci-filter-panel :deep(.search-filter-group__toggle) {
  color: var(--filter-label-color);
  font-size: var(--font-size-small);
  font-weight: var(--font-weight-semibold);
}
.odci-filter-panel :deep(select),
.odci-filter-panel :deep(.odci-filter-control) {
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  min-height: var(--filter-control-height);
  padding: 0 var(--space-3);
  border: var(--border-width) solid var(--border-default);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
  color: var(--fg-primary);
  font: inherit;
  font-size: var(--font-size-control);
  font-weight: normal;
}
.odci-filter-panel :deep(select:hover:not(:disabled)) {
  border-color: var(--border-hover);
  background: var(--bg-hover);
}
.odci-filter-panel :deep(select:focus-visible) {
  border-color: var(--focus-ring);
  outline: var(--focus-width) solid var(--focus-ring);
  outline-offset: var(--focus-offset);
}
/* Group headings and individual choices share the same left edge as standalone fields. */
.odci-filter-panel :deep(fieldset) {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}
.odci-filter-panel :deep(legend) {
  margin-bottom: var(--space-2);
  padding: 0;
}
.odci-filter-panel :deep(.search-filter-group) {
  display: grid;
  gap: var(--space-2);
}
.odci-filter-panel :deep(h3) {
  margin: 0;
}
.odci-filter-panel :deep(select:disabled),
.odci-filter-panel :deep(.odci-filter-control:disabled) {
  background: var(--bg-canvas);
  color: var(--fg-muted);
}
/* Search remains available when narrow-screen filter choices are collapsed. */
.odci-filter-panel :deep(.domain-search),
.odci-filter-panel :deep(.odci-filter-panel__search-control) {
  --focus-width: var(--border-width);

  display: flex;
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  min-height: var(--form-control-height);
  align-items: center;
  gap: var(--space-2);
  margin: 0;
  padding: 0 var(--space-3);
  border: var(--border-width) solid var(--border-default);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
  color: var(--fg-secondary);
}
.odci-filter-panel :deep(input[type='search']) {
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  min-height: calc(var(--form-control-height) - 2 * var(--border-width));
  padding: 0;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--fg-primary);
  font: inherit;
  font-size: var(--font-size-control);
  font-weight: normal;
}
.odci-filter-panel :deep(input[type='search']::placeholder) {
  color: var(--fg-secondary);
  opacity: 1;
}
.odci-filter-panel :deep(.domain-search:focus-within),
.odci-filter-panel :deep(.odci-filter-panel__search-control:focus-within) {
  border-color: var(--focus-ring);
  outline: var(--focus-width) solid var(--focus-ring);
  outline-offset: var(--focus-offset);
}
.odci-filter-panel :deep(.domain-search .icon),
.odci-filter-panel :deep(.odci-filter-panel__search-control svg) {
  position: static;
  width: var(--icon-size-control);
  height: var(--icon-size-control);
  flex: 0 0 var(--icon-size-control);
  color: var(--fg-secondary);
}
.odci-filter-panel :deep(.odci-filter-panel__option) {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--fg-primary);
  font-size: var(--font-size-control);
  font-weight: normal;
}
/* Collapsible groups retain the same label hierarchy and left edge as named fields. */
.odci-filter-panel :deep(.odci-filter-panel__group > summary) {
  display: flex;
  min-height: var(--space-6);
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  color: var(--fg-secondary);
  font-size: var(--font-size-small);
  font-weight: var(--font-weight-semibold);
  cursor: pointer;
  list-style: none;
}
.odci-filter-panel :deep(.odci-filter-panel__group > summary::-webkit-details-marker) {
  display: none;
}
.odci-filter-panel :deep(.odci-filter-panel__group > summary:focus-visible) {
  outline: var(--focus-width) solid var(--focus-ring);
  outline-offset: var(--focus-offset);
}
.odci-filter-panel :deep(.odci-filter-panel__group > summary .icon) {
  width: var(--icon-size-small);
  height: var(--icon-size-small);
  transform: rotate(-90deg);
}
.odci-filter-panel :deep(.odci-filter-panel__group[open] > summary .icon) {
  transform: rotate(0deg);
}
.odci-filter-panel :deep(.odci-filter-panel__group > summary + *) {
  margin-top: var(--space-2);
}
h2 .odci-filter-panel__trigger {
  display: inline-flex;
  min-height: var(--form-control-height);
  align-items: center;
  gap: var(--space-2);
  margin: 0;
  padding: 0;
  border: 0;
  border-radius: var(--radius-md);
  background: transparent;
  color: inherit;
  font: inherit;
}
.odci-filter-panel__trigger:focus-visible {
  outline: var(--focus-width) solid var(--focus-ring);
  outline-offset: var(--focus-offset);
}
.odci-filter-panel__trigger svg {
  width: var(--icon-size-control);
  height: var(--icon-size-control);
}
.odci-filter-panel__trigger svg:last-child {
  margin-inline-start: auto;
}

/* Embedded inventories wrap their controls and keep reset after the choices. */
.odci-filter-panel--toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) 0;
  width: 100%;
  border: 0;
  box-shadow: none;
  background: transparent;
}
/* Flatten the filter rail's presentation wrappers into the embedded toolbar. */
.odci-filter-panel--toolbar .odci-filter-panel__body {
  display: contents;
}
.odci-filter-panel--toolbar .odci-filter-panel__search {
  flex: 0 1 var(--layout-sidebar-filter-narrow);
  min-width: 0;
  max-width: 100%;
  margin: 0;
}
.odci-filter-panel--toolbar .odci-filter-panel__heading {
  order: 5;
  flex: 0 0 auto;
  margin: 0;
}
.odci-filter-panel--toolbar .odci-filter-panel__heading button {
  min-height: var(--form-control-height);
  white-space: nowrap;
}
.odci-filter-panel--toolbar :deep(.odci-filter-panel__field) {
  flex: 1 1 10rem;
  min-width: 0;
  margin: 0;
}
/* A result count must not take space from the last field in a narrow card. */
.odci-filter-panel--toolbar .odci-filter-panel__footer {
  margin: 0;
}
@media (max-width: 900px) {
  .odci-filter-panel--toolbar .odci-filter-panel__footer,
  .odci-filter-panel--toolbar .odci-filter-panel__search {
    flex-basis: 100%;
  }
}

/* Expanded filter drawers distribute fields across the available width. */
.odci-filter-panel--grid .odci-filter-panel__body {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
  align-items: end;
}
</style>
