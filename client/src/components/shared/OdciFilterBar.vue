<script setup lang="ts">
import { computed, ref } from 'vue';
import type { Component } from 'vue';
import { X } from '@lucide/vue';
import FilterDropdown from './FilterDropdown.vue';
import type { FilterOption } from './FilterDropdown.vue';
import OdciSearchField from './OdciSearchField.vue';

export interface OdciFilter {
  key: string;
  label: string;
  icon: string | Component;
  values: string[];
  options: FilterOption[];
  searchPlaceholder?: string;
  clearLabel?: string;
  disabled?: boolean;
  disabledReason?: string;
  mode?: 'flat' | 'tree';
}

const props = withDefaults(
  defineProps<{
    id: string;
    label: string;
    searchLabel: string;
    placeholder: string;
    modelValue: string;
    filters: OdciFilter[];
    additionalFilters?: OdciFilter[];
    disabled?: boolean;
    // Some catalogues place a filter beside the results, outside the search bar.
    hasExternalFilters?: boolean;
  }>(),
  { additionalFilters: () => [], disabled: false },
);
const emit = defineEmits<{
  'update:modelValue': [value: string];
  'update:filter': [key: string, values: string[]];
  clear: [];
}>();
const openFilter = ref<string | null>(null);
const hasFilters = computed(() =>
  Boolean(
    props.hasExternalFilters ||
    props.modelValue ||
    [...props.filters, ...props.additionalFilters].some((filter) => filter.values.length),
  ),
);

// Additional filter chips remain visible when the More filters menu is closed.
const activeMoreFilters = computed(() =>
  props.additionalFilters.flatMap((filter) =>
    filter.values.map((value) => ({
      key: filter.key,
      disabled: filter.disabled,
      value,
      label: `${filter.label}: ${filter.options.find((option) => option.value === value)?.label ?? value}`,
      remaining: filter.values.filter((item) => item !== value),
    })),
  ),
);

const additionalTrigger = ref<HTMLElement | null>(null);
// When a refinement disappears, keep keyboard users beside its filter controls.
function removeChoice(key: string, remaining: string[]) {
  emit('update:filter', key, remaining);
  additionalTrigger.value?.focus();
}

function setOpenFilter(key: string, open: boolean) {
  openFilter.value = open ? key : openFilter.value === key ? null : openFilter.value;
}

function clear() {
  openFilter.value = null;
  emit('clear');
}
</script>

<template>
  <div
    class="odci-filter-bar"
    :class="{ 'odci-filter-bar--stacked': filters.length }"
    role="group"
    :aria-label="label"
  >
    <OdciSearchField
      :id="`${id}-search`"
      :model-value="modelValue"
      :label="searchLabel"
      :placeholder="placeholder"
      compact
      clearable
      :disabled="disabled"
      @update:model-value="emit('update:modelValue', $event)"
    />
    <FilterDropdown
      v-for="filter in filters"
      :id="`${id}-${filter.key}`"
      :key="filter.key"
      :model-value="filter.values"
      :label="filter.label"
      :display-label="
        filter.mode === 'tree'
          ? filter.values.length
            ? 'Selected domains'
            : 'All domains'
          : undefined
      "
      :icon="filter.icon"
      :options="filter.options"
      :mode="filter.mode"
      :open="openFilter === filter.key"
      :disabled="disabled || filter.disabled"
      :disabled-reason="filter.disabledReason"
      :search-placeholder="filter.searchPlaceholder"
      :clear-label="filter.mode === 'tree' ? 'All domains' : filter.clearLabel"
      @update:model-value="emit('update:filter', filter.key, $event)"
      @update:open="setOpenFilter(filter.key, $event)"
    />
    <details v-if="additionalFilters.length" class="odci-filter-bar__additional">
      <summary ref="additionalTrigger"><slot name="additional-trigger">More filters</slot></summary>
      <FilterDropdown
        v-for="filter in additionalFilters"
        :id="`${id}-${filter.key}`"
        :key="filter.key"
        :model-value="filter.values"
        :label="filter.label"
        :display-label="
          filter.mode === 'tree'
            ? filter.values.length
              ? 'Selected domains'
              : 'All domains'
            : undefined
        "
        :icon="filter.icon"
        :options="filter.options"
        :mode="filter.mode"
        :open="openFilter === filter.key"
        :disabled="disabled || filter.disabled"
        :disabled-reason="filter.disabledReason"
        :search-placeholder="filter.searchPlaceholder"
        :clear-label="filter.mode === 'tree' ? 'All domains' : filter.clearLabel"
        @update:model-value="emit('update:filter', filter.key, $event)"
        @update:open="setOpenFilter(filter.key, $event)"
      />
    </details>
    <button
      class="text-link odci-filter-bar__clear-all"
      type="button"
      :disabled="disabled || !hasFilters"
      @click="clear"
    >
      Clear all
    </button>
    <div
      v-if="activeMoreFilters.length"
      class="odci-filter-bar__active"
      role="group"
      aria-label="Active additional filters"
    >
      <button
        v-for="choice in activeMoreFilters"
        :key="choice.key + '-' + choice.value"
        type="button"
        class="button button-secondary"
        :disabled="disabled || choice.disabled"
        :aria-label="'Remove ' + choice.label"
        @click="removeChoice(choice.key, choice.remaining)"
      >
        {{ choice.label }}<X aria-hidden="true" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.odci-filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2);
  border: var(--border-width) solid var(--border-default);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}
.odci-filter-bar :deep(.domain-search) {
  /* Keep catalogue search beside the filters while it can still be used comfortably. */
  flex: 1 1 12rem;
  width: auto;
  min-width: 12rem;
  border-color: transparent;
  background: transparent;
}
.odci-filter-bar :deep(.domain-search:focus-within) {
  border-color: var(--focus-ring);
  outline: none;
  box-shadow: none;
}
.odci-filter-bar__clear-all {
  margin-left: auto;
  min-height: var(--form-select-height);
  padding-inline: var(--space-2);
  white-space: nowrap;
}
.odci-filter-bar__additional {
  position: relative;
}
.odci-filter-bar__additional summary {
  display: flex;
  min-height: var(--form-select-height);
  align-items: center;
  padding-inline: var(--space-2);
  color: var(--fg-secondary);
  font-size: var(--font-size-small);
  cursor: pointer;
  list-style-position: inside;
  white-space: nowrap;
}
.odci-filter-bar__additional summary:hover {
  color: var(--fg-primary);
}
.odci-filter-bar__clear-all:disabled {
  color: var(--fg-secondary);
  opacity: var(--disabled-opacity);
  cursor: not-allowed;
  text-decoration: none;
}

/* Multi-filter inventories reserve the first row for search. */
.odci-filter-bar--stacked {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-card);
}
.odci-filter-bar--stacked :deep(.domain-search) {
  flex-basis: 100%;
  min-height: var(--space-7);
  padding-inline: 0;
  border: 0;
  border-bottom: var(--border-width) solid var(--border-subtle);
  border-radius: 0;
}
.odci-filter-bar--stacked :deep(.domain-search:focus-within) {
  border-color: var(--focus-ring);
}
.odci-filter-bar__active {
  display: flex;
  flex: 1 1 100%;
  flex-wrap: wrap;
  gap: var(--space-2);
}
.odci-filter-bar__active button {
  max-width: 100%;
  font-size: var(--font-size-caption);
  white-space: normal;
  overflow-wrap: anywhere;
}
.odci-filter-bar__active svg {
  width: var(--icon-size-small);
  height: var(--icon-size-small);
}
/* Preserve compact desktop density and larger touch targets on small screens. */
@media (min-width: 1101px) {
  .odci-filter-bar--stacked {
    padding-block: var(--space-2);
  }
  .odci-filter-bar--stacked :deep(.domain-search input),
  .odci-filter-bar--stacked :deep(.domain-search),
  .odci-filter-bar--stacked :deep(.filter-dropdown__trigger),
  .odci-filter-bar--stacked .odci-filter-bar__clear-all,
  .odci-filter-bar--stacked .odci-filter-bar__additional > summary {
    min-height: var(--space-6);
    padding-block: var(--space-1);
  }
}
@media (max-width: 720px) {
  .odci-filter-bar :deep(.domain-search) {
    flex-basis: 100%;
  }
}
</style>
