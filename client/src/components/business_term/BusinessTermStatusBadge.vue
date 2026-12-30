<script setup lang="ts">
import type { BusinessTerm } from '../../services/businessTerms';
import OdciStatusBadge from '../shared/OdciStatusBadge.vue';

const props = defineProps<{ status: BusinessTerm['status'] }>();
</script>

<template>
  <OdciStatusBadge
    :label="props.status === 'published' ? 'Published' : 'Draft'"
    :tone="props.status === 'published' ? 'success' : 'warning'"
    with-indicator
  />
</template>
