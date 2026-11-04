<script setup lang="ts">
import Button from 'primevue/button';
import DatePicker from 'primevue/datepicker';
import Message from 'primevue/message';
import { computed, ref } from 'vue';
import { BestSellingWidget, RevenueStreamWidget, StatsWidget } from '@/modules/dashboard';
import { describeApiError } from '@/shared/api';
import { downloadCsv } from '@/shared/utils/csv';
import { colombianDateRange } from '@/shared/utils/dateRange';
import { useLowStock, useReportsOverview, useSalesSeries, useTopProducts } from '../composables/useReports';
import type { DateRange } from '../types';
import { lowStockRows, overviewRows, salesRows, topProductRows } from '../utils/reportExports';

const range = ref<Date[] | null>(null);

const queryRange = computed<DateRange>(() => colombianDateRange(range.value));
const incompleteRange = computed(() => Boolean(range.value?.[0] && !range.value?.[1]));

const overview = useReportsOverview(true, queryRange);
const lowStock = useLowStock();
const series = useSalesSeries(true, queryRange);
const topProducts = useTopProducts(true, queryRange);
const overviewError = computed(() => (overview.error.value ? describeApiError(overview.error.value) : null));
const exportError = computed(() => {
  const error = series.error.value ?? topProducts.error.value ?? lowStock.error.value;
  return error ? describeApiError(error) : null;
});
const downloadStamp = computed(() => (queryRange.value.from ?? overview.data.value?.sales.from ?? '').slice(0, 10));

function exportOverview(): void {
  if (overview.data.value) downloadCsv(`nexostock-resumen-${downloadStamp.value}.csv`, overviewRows(overview.data.value));
}
function exportSales(): void {
  if (series.data.value) downloadCsv(`nexostock-ventas-${downloadStamp.value}.csv`, salesRows(series.data.value));
}
function exportTopProducts(): void {
  if (topProducts.data.value) downloadCsv(`nexostock-mas-vendidos-${downloadStamp.value}.csv`, topProductRows(topProducts.data.value));
}
function exportLowStock(): void {
  if (lowStock.data.value) downloadCsv('nexostock-stock-bajo-actual.csv', lowStockRows(lowStock.data.value));
}
</script>

<template>
  <div class="grid grid-cols-12 gap-4 sm:gap-8">
    <div class="col-span-12">
      <div class="card mb-0">
        <div class="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div class="font-semibold text-xl mb-1">Reportes</div>
            <p class="text-muted-color m-0">Ventas en COP y horario de Bogotá. Sin fechas se consultan los últimos 30 días.</p>
          </div>
          <DatePicker
            v-model="range"
            selection-mode="range"
            :manual-input="false"
            show-icon
            date-format="dd/mm/yy"
            placeholder="Periodo"
            input-id="report-range"
            aria-label="Periodo del reporte"
            class="w-full sm:w-72"
          />
        </div>
        <p v-if="incompleteRange" class="text-orange-600 mt-4 mb-0" role="status">Selecciona la fecha final para aplicar el periodo.</p>
        <div class="flex flex-wrap gap-2 mt-5" role="group" aria-label="Descargar reportes">
          <Button label="Resumen CSV" icon="pi pi-download" outlined :disabled="overview.isFetching.value || overview.isError.value || !overview.data.value || incompleteRange" @click="exportOverview" />
          <Button label="Ventas CSV" icon="pi pi-download" outlined :disabled="series.isFetching.value || series.isError.value || !series.data.value || incompleteRange" @click="exportSales" />
          <Button label="Más vendidos CSV" icon="pi pi-download" outlined :disabled="topProducts.isFetching.value || topProducts.isError.value || !topProducts.data.value || incompleteRange" @click="exportTopProducts" />
          <Button label="Stock bajo CSV" icon="pi pi-download" outlined :disabled="lowStock.isFetching.value || lowStock.isError.value || !lowStock.data.value" @click="exportLowStock" />
        </div>
        <p class="text-muted-color text-sm mt-3 mb-0">Archivos para Excel. El inventario y el stock bajo muestran el estado actual; las ventas respetan el periodo seleccionado. Más vendidos incluye los primeros 10 productos.</p>
      </div>
    </div>

    <Message v-if="overviewError" severity="error" class="col-span-12 mb-0" :closable="false">{{ overviewError }}</Message>
    <Message v-if="exportError" severity="error" class="col-span-12 mb-0" :closable="false">No se pudo cargar uno de los reportes: {{ exportError }}</Message>
    <StatsWidget :overview="overview.data.value" :loading="overview.isFetching.value" :sales-label="queryRange.from ? 'Ventas del periodo' : 'Ventas (30 días)'" />

    <div class="col-span-12 xl:col-span-6">
      <BestSellingWidget :items="topProducts.data.value ?? []" :loading="topProducts.isPending.value" />
      <div class="card">
        <div class="font-semibold text-xl mb-4">Stock bajo</div>
        <p v-if="lowStock.isPending.value" class="text-muted-color m-0">Cargando…</p>
        <p v-else-if="(lowStock.data.value ?? []).length === 0" class="text-muted-color m-0">Sin productos por debajo del mínimo.</p>
        <ul v-else class="list-none p-0 m-0">
          <li
            v-for="(item, index) in lowStock.data.value"
            :key="item.productId"
            class="flex items-center py-2 border-surface"
            :class="{ 'border-b': index < (lowStock.data.value?.length ?? 0) - 1 }"
          >
            <div class="w-12 h-12 flex items-center justify-center bg-orange-100 dark:bg-orange-400/10 rounded-full mr-4 shrink-0">
              <i class="pi pi-exclamation-triangle text-xl! text-orange-500" />
            </div>
            <span class="text-surface-900 dark:text-surface-0 leading-normal">
              {{ item.name ?? item.sku ?? 'Producto' }}
              <span class="text-surface-700 dark:text-surface-100">
                está en <span class="text-primary font-bold">{{ item.quantity }}</span>, mínimo {{ item.minQuantity }}.
              </span>
            </span>
          </li>
        </ul>
      </div>
    </div>
    <div class="col-span-12 xl:col-span-6">
      <RevenueStreamWidget :series="series.data.value" :loading="series.isPending.value" />
    </div>
  </div>
</template>
