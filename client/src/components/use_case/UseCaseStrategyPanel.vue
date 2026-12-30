<script setup lang="ts">
import OdciDetailFacts from '../shared/OdciDetailFacts.vue';
import OdciDetailCard from '../shared/OdciDetailCard.vue';
import { onMounted, ref } from 'vue';
import type { UseCaseDetailResponse } from '../../services/useCases';
import { getStrategicDrivers } from '../../services/useCases';
import type { StrategicDriverResponse } from '../../services/generated/strategic_driver_response';
import OdciStatusBadge from '../shared/OdciStatusBadge.vue';
import UserLink from '../shared/UserLink.vue';
import { importanceLevels } from './strategyPresentation';
import { formatDate, userName } from '../../utils/presentation';

// Display server-owned assessment facts without calculating criticality from saved benefits.
defineProps<{ useCase: UseCaseDetailResponse }>();
const drivers = ref<StrategicDriverResponse[]>([]);
onMounted(async () => {
  try {
    drivers.value = await getStrategicDrivers();
  } catch {
    /* Stable codes remain readable when reference names are temporarily unavailable. */
  }
});
</script>

<template>
  <OdciDetailCard title="Strategic importance" class="strategy-panel" title-id="strategy-heading">
    <template #badge>
      <OdciStatusBadge
        :label="
          useCase.strategic_importance
            ? importanceLevels[useCase.strategic_importance].label
            : 'Not yet assessed'
        "
        :tone="
          useCase.strategic_importance
            ? importanceLevels[useCase.strategic_importance].tone
            : 'neutral'
        "
        :class="{ 'strategy-unclassified': !useCase.strategic_importance }"
      />
    </template>
    <OdciDetailFacts :columns="2">
      <div>
        <dt>Strategic drivers</dt>
        <dd>
          <ul v-if="useCase.strategic_drivers?.length">
            <li v-for="code in useCase.strategic_drivers" :key="code">
              {{ drivers.find((driver) => driver.code === code)?.name ?? code }}
            </li>
          </ul>
          <span v-else>None selected</span>
        </dd>
      </div>
      <div>
        <dt>Strategic justification</dt>
        <dd :class="{ 'detail-facts__prose': useCase.strategic_justification }">
          {{ useCase.strategic_justification || 'No justification recorded' }}
        </dd>
      </div>
      <div>
        <dt>Last assessment</dt>
        <dd>
          <time v-if="useCase.strategic_assessed_at" :datetime="useCase.strategic_assessed_at">{{
            formatDate(useCase.strategic_assessed_at)
          }}</time
          ><span v-else>Not yet assessed</span>
        </dd>
      </div>
      <div>
        <dt>Assessed by</dt>
        <dd>
          <UserLink
            v-if="useCase.strategic_assessed_by"
            :user-id="useCase.strategic_assessed_by.id"
            :display-name="userName(useCase.strategic_assessed_by)"
          /><span v-else>{{
            useCase.strategic_assessed_at ? 'Assessor unavailable' : 'Not yet assessed'
          }}</span>
        </dd>
      </div>
    </OdciDetailFacts>
  </OdciDetailCard>
</template>

<style scoped>
.strategy-unclassified {
  background: var(--bg-canvas);
  color: var(--fg-secondary);
}
</style>
