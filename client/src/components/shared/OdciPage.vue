<script setup lang="ts">
import AppBreadcrumb from './AppBreadcrumb.vue';
import EntityHero from './EntityHero.vue';
import OdciPageHeader from './OdciPageHeader.vue';
import OdciPageContainer from './OdciPageContainer.vue';
import type { BreadcrumbItem } from './breadcrumbRoutes';
import type { HeroFamily } from './heroFamilies';

withDefaults(
  defineProps<{
    as?: 'div' | 'section';
    heroFamily?: HeroFamily;
    background?: 'gradient' | 'image';
    heroVisible?: boolean;
    embedded?: boolean;
    heroClass?: string | Record<string, unknown> | (string | Record<string, unknown>)[];
    gradient?: string;
    heroInnerClass?: string;
    image?: string;
    artwork?: 'calm';
    breadcrumbs?: BreadcrumbItem[];
    breadcrumbRoute?: string;
    breadcrumbHierarchy?: boolean;
    title?: string;
    titleId?: string;
    eyebrow?: string;
    description?: string;
    brandMessage?: string;
    showBrandStatement?: boolean;
    actionScope?: 'page' | 'entity' | 'tab' | 'collection' | 'section';
  }>(),
  { as: 'section', background: 'gradient', heroVisible: true, breadcrumbs: () => [] },
);
// Ancestor links can retain an editor's existing unsaved-change navigation guard.
const emit = defineEmits<{ breadcrumbNavigate: [destination: string, event: MouseEvent] }>();
</script>

<template>
  <component
    :is="as"
    class="odci-page-frame"
    data-breadcrumb-placement="integrated"
    :data-page-frame="embedded ? undefined : ''"
  >
    <!-- Page geometry has one owner; catalogue screens supply only content and permitted actions. -->
    <EntityHero
      :style="gradient ? { background: gradient } : undefined"
      v-if="heroVisible && !embedded"
      :class="heroClass"
      :family="heroFamily"
      :emphasis="background === 'gradient' ? 'detail' : 'overview'"
      :image="image"
      :artwork="artwork"
      size="compact"
      bleed
      :aria-labelledby="titleId"
    >
      <OdciPageContainer
        class="page-header--hero page-header--browse odci-page-frame__hero"
        :class="heroInnerClass"
      >
        <AppBreadcrumb
          v-if="breadcrumbs.length || breadcrumbRoute"
          :items="breadcrumbs.length ? breadcrumbs : undefined"
          :route="breadcrumbRoute"
          :hierarchy="breadcrumbHierarchy"
          placement="integrated"
          @navigate="(destination, event) => emit('breadcrumbNavigate', destination, event)"
        />
        <!-- Existing specialised identities can migrate without changing their business controls. -->
        <slot name="header">
          <OdciPageHeader
            :entity-emphasis="background === 'gradient' ? 'detail' : 'overview'"
            :hero-family="heroFamily"
            embedded
            variant="banner"
            :title="title"
            :title-id="titleId"
            :eyebrow="eyebrow"
            :description="description"
            :show-brand-statement="showBrandStatement ?? false"
            :brand-message="brandMessage"
            :action-scope="actionScope"
          >
            <template v-if="$slots.leading" #leading><slot name="leading" /></template>
            <template v-if="$slots.title" #title><slot name="title" /></template>
            <template v-if="$slots.status" #status><slot name="status" /></template>
            <template v-if="$slots['hero-metadata']" #metadata
              ><slot name="hero-metadata"
            /></template>
            <template v-if="$slots.actions" #action><slot name="actions" /></template>
          </OdciPageHeader>
        </slot>
        <slot name="hero-after" />
      </OdciPageContainer>
    </EntityHero>
    <OdciPageContainer
      :embedded="embedded"
      class="odci-page-frame__content"
      :class="{ 'odci-page-frame__content--embedded': embedded }"
    >
      <slot name="summary" />
      <slot name="navigation" />
      <slot />
    </OdciPageContainer>
    <slot name="dialogs" />
  </component>
</template>

<style scoped>
.odci-page-frame[data-page-frame] {
  /* Hero copy and every content section share the cap, including former graph/search workspaces. */
  --app-content-max-width: var(--layout-container-wide);

  display: block;
  width: 100%;
  max-width: none;
  min-width: 0;
  margin: 0;
  padding: 0 0 var(--space-9);
}
.odci-page-frame__hero :deep(.odci-page-header) {
  margin-bottom: 0;
}
.odci-page-frame__content:not(.odci-page-frame__content--embedded) {
  min-width: 0;
  padding-top: var(--layout-section-gap);
}
</style>
