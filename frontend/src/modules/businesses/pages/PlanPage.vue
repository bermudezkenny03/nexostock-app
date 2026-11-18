<script setup lang="ts">
import Button from 'primevue/button';
import Card from 'primevue/card';
import Message from 'primevue/message';
import ProgressBar from 'primevue/progressbar';
import Skeleton from 'primevue/skeleton';
import Tag from 'primevue/tag';
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import { RECOMMENDED_PLAN_CODE } from '@/modules/auth';
import { useProductList } from '@/modules/products';
import { describeApiError } from '@/shared/api';
import { useConfirmAction } from '@/shared/composables/useConfirmAction';
import { useNotify } from '@/shared/composables/useNotify';
import { usePermissions } from '@/shared/composables/usePermissions';
import { Permission } from '@/shared/constants/permissions';
import { formatInteger, formatPlanPrice } from '@/shared/utils/format';
import { useMyBusiness, useMyPlanRequest, usePublicPlans, useRequestPlanChange } from '../composables/useMyBusiness';

const route = useRoute();
const notify = useNotify();
const confirm = useConfirmAction();
const { can } = usePermissions();
const canManageBusiness = computed(() => can(Permission.BUSINESS_MANAGE));
const pendingPlan = computed(() => {
  const value = route.query.pendiente ?? route.query.simulado;
  return typeof value === 'string' ? value : null;
});
const assignedPlan = computed(() => (typeof route.query.asignado === 'string' ? route.query.asignado : null));
const business = useMyBusiness();
const planRequest = useMyPlanRequest();
const catalog = usePublicPlans();
const requestPlan = useRequestPlanChange();
const canCountProducts = computed(() => can([Permission.PRODUCTS_VIEW, Permission.SALES_VIEW]));
const products = useProductList(computed(() => ({ page: 1, pageSize: 1 })), canCountProducts);

const profile = computed(() => business.data.value);
const plan = computed(() => profile.value?.plan);
const planPrice = computed(() => {
  const price = (plan.value as { monthlyPrice?: string | null } | undefined)?.monthlyPrice;
  return price === undefined ? null : formatPlanPrice(price);
});
const error = computed(() => (business.error.value ? describeApiError(business.error.value) : null));

const activeProducts = computed(() => (canCountProducts.value ? (products.data.value?.total ?? null) : null));

const tones = {
  blue: { wrap: 'bg-blue-100 dark:bg-blue-400/10', icon: 'text-blue-500' },
  orange: { wrap: 'bg-orange-100 dark:bg-orange-400/10', icon: 'text-orange-500' },
};

const usages = computed(() => {
  if (!plan.value || !profile.value) {
    return [];
  }
  return [
    { label: 'Usuarios activos', used: profile.value.activeUsers, limit: plan.value.maxUsers, icon: 'pi pi-users', tone: 'blue' as const, pending: false },
    {
      label: 'Productos activos',
      used: activeProducts.value,
      limit: plan.value.maxProducts,
      icon: 'pi pi-box',
      tone: 'orange' as const,
      pending: canCountProducts.value && products.isPending.value,
    },
  ];
});

function limitLabel(limit: number | null): string {
  return limit === null ? 'Ilimitado' : formatInteger(limit);
}

function percent(used: number | null, limit: number | null): number {
  if (used === null || limit === null || limit === 0) {
    return 0;
  }
  return Math.min(100, Math.round((used / limit) * 100));
}

function optionPrice(price: string | null): string {
  if (price === null || price === '') {
    return 'Precio por confirmar';
  }
  if (Number(price) === 0) {
    return 'Sin costo mensual';
  }
  return formatPlanPrice(price);
}

const otherPlans = computed(() => (catalog.data.value ?? []).filter((item) => item.code !== plan.value?.code));

async function askPlanChange(planCode: string, planName: string): Promise<void> {
  const accepted = await confirm({
    title: 'Solicitar plan',
    message: `¿Pedir ${planName}? La plataforma confirma el cambio.`,
    acceptLabel: 'Solicitar',
  });
  if (!accepted) {
    return;
  }
  try {
    await requestPlan.mutateAsync(planCode);
    notify.success('Solicitud enviada', planName);
  } catch (error) {
    notify.error(error, 'No se pudo solicitar el cambio');
  }
}
</script>

<template>
  <div>
    <Message v-if="pendingPlan" severity="info" :closable="false" class="mb-4">
      Pediste {{ pendingPlan }}. El plan activo es el de arriba.
    </Message>
    <Message v-else-if="assignedPlan && plan && plan.code === assignedPlan" severity="success" :closable="false" class="mb-4">
      El plan {{ plan.name }} quedó asignado a tu negocio.
    </Message>

    <Message v-if="error" severity="error" :closable="false" class="mb-4">
      {{ error }}
      <Button label="Reintentar" icon="pi pi-refresh" text size="small" class="ml-2" @click="business.refetch()" />
    </Message>

    <div class="grid grid-cols-12 gap-4 sm:gap-8">
      <div class="col-span-12">
        <div class="card mb-0">
          <div class="flex flex-wrap items-start justify-between gap-4">
            <div>
              <span class="block text-muted-color font-medium mb-2">Plan del negocio</span>
              <div v-if="business.isPending.value" class="text-muted-color">Cargando…</div>
              <template v-else-if="profile && plan">
                <div class="text-surface-900 dark:text-surface-0 font-medium text-3xl mb-2">{{ plan.name }}</div>
                <p v-if="planPrice" class="text-surface-900 dark:text-surface-0 m-0 mb-2">{{ planPrice }}</p>
                <p class="text-muted-color m-0">{{ profile.name }}</p>
                <p v-if="plan.description" class="text-muted-color mt-3 mb-0">{{ plan.description }}</p>
              </template>
            </div>
            <Tag v-if="plan" value="Plan actual" icon="pi pi-star" />
          </div>
        </div>
      </div>

      <div v-for="usage in usages" :key="usage.label" class="col-span-12 lg:col-span-6">
        <div class="card mb-0">
          <div class="flex justify-between mb-4">
            <div>
              <span class="block text-muted-color font-medium mb-4">{{ usage.label }}</span>
              <Skeleton v-if="business.isPending.value || usage.pending" width="8rem" height="1.5rem" />
              <div v-else class="text-surface-900 dark:text-surface-0 font-medium text-xl">
                {{ usage.used === null ? '—' : formatInteger(usage.used) }}
                <span class="text-muted-color text-base font-normal"> / {{ limitLabel(usage.limit) }}</span>
              </div>
            </div>
            <div class="flex items-center justify-center rounded-border" :class="tones[usage.tone].wrap" style="width: 2.5rem; height: 2.5rem">
              <i :class="[usage.icon, tones[usage.tone].icon, 'text-xl!']" />
            </div>
          </div>
          <ProgressBar
            v-if="usage.limit !== null && usage.used !== null"
            :value="percent(usage.used, usage.limit)"
            :show-value="false"
            style="height: 0.5rem"
            :aria-label="`${usage.label}: ${percent(usage.used, usage.limit)}% del límite`"
          />
          <p v-else-if="usage.limit === null && usage.used !== null" class="text-muted-color m-0">Sin límite en este plan.</p>
          <p v-else-if="usage.label.startsWith('Productos') && !canCountProducts" class="text-muted-color m-0">
            Tu rol no incluye el listado de productos.
          </p>
        </div>
      </div>

      <div v-if="canManageBusiness && plan" class="col-span-12">
        <div class="card mb-0">
          <div class="font-semibold text-xl mb-4">Cambiar de plan</div>
          <Message v-if="planRequest.data.value" severity="info" :closable="false">
            Solicitud enviada: {{ planRequest.data.value.requestedPlanName }}.
          </Message>
          <div v-else-if="otherPlans.length > 0" class="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <Card v-for="option in otherPlans" :key="option.code">
              <template #title>
                <span class="flex flex-wrap items-center justify-between gap-2">
                  {{ option.name }}
                  <Tag v-if="option.code === RECOMMENDED_PLAN_CODE" value="Recomendado" />
                </span>
              </template>
              <template #subtitle>{{ optionPrice(option.monthlyPrice) }}</template>
              <template #content>
                <p v-if="option.description" class="m-0 text-sm text-muted-color">{{ option.description }}</p>
              </template>
              <template #footer>
                <Button
                  class="w-full"
                  :label="`Solicitar ${option.name}`"
                  icon="pi pi-star"
                  :loading="requestPlan.isPending.value"
                  @click="askPlanChange(option.code, option.name)"
                />
              </template>
            </Card>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
