<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod';
import Button from 'primevue/button';
import Card from 'primevue/card';
import Divider from 'primevue/divider';
import InputText from 'primevue/inputtext';
import Message from 'primevue/message';
import Password from 'primevue/password';
import SelectButton from 'primevue/selectbutton';
import Tag from 'primevue/tag';
import { useForm } from 'vee-validate';
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { describeApiError } from '@/shared/api';
import { formatInteger, formatPlanPrice } from '@/shared/utils/format';
import { authApi } from '../api/authApi';
import { PUBLIC_PLANS, RECOMMENDED_PLAN_CODE, planAudience, planFeatureSet, planPitch, type PublicPlan } from '../constants/plans';
import { registerSchema, type RegisterForm } from '../schemas/auth.schemas';
import { useSessionStore } from '../stores/session';

const router = useRouter();
const session = useSessionStore();
const submitError = ref<string | null>(null);
const catalog = ref<PublicPlan[]>([...PUBLIC_PLANS]);
const plansLive = ref(false);
const selected = ref<PublicPlan>(PUBLIC_PLANS[0]!);
const comparing = ref(false);
const step = ref<'plans' | 'account'>('plans');

const submitLabel = computed(() => `Crear negocio con ${selected.value.name}`);

const { defineField, errors, handleSubmit, isSubmitting } = useForm({
  validationSchema: toTypedSchema(registerSchema),
  initialValues: {
    businessName: '',
    firstName: '',
    lastName: '',
    email: '',
    password: '',
    confirmPassword: '',
  },
});

const [businessName, businessAttrs] = defineField('businessName');
const [firstName, firstAttrs] = defineField('firstName');
const [lastName, lastAttrs] = defineField('lastName');
const [email, emailAttrs] = defineField('email');
const [password, passwordAttrs] = defineField('password');
const [confirmPassword, confirmAttrs] = defineField('confirmPassword');

onMounted(async () => {
  try {
    const plans = await authApi.listPlans();
    if (plans.length === 0) {
      return;
    }
    catalog.value = plans;
    plansLive.value = true;
    selected.value = plans.find((plan) => plan.code === selected.value.code) ?? plans[0]!;
  } catch {
    plansLive.value = false;
  }
});

function limitLines(plan: PublicPlan): string[] {
  return [
    plan.maxUsers === null ? 'Usuarios ilimitados' : `Hasta ${formatInteger(plan.maxUsers)} usuarios`,
    plan.maxProducts === null ? 'Productos ilimitados' : `Hasta ${formatInteger(plan.maxProducts)} productos`,
  ];
}

function highlights(plan: PublicPlan): string[] {
  return [...planPitch(plan.code), ...limitLines(plan)];
}

function priceLine(plan: PublicPlan): string {
  if (plan.monthlyPrice === null || plan.monthlyPrice === '') {
    return 'Precio por confirmar';
  }
  if (Number(plan.monthlyPrice) === 0) {
    return 'Sin costo mensual';
  }
  return formatPlanPrice(plan.monthlyPrice);
}

const compareFeatures = computed(() => {
  const rows: string[] = [];
  for (const plan of catalog.value) {
    for (const feature of planFeatureSet(plan.code)) {
      if (!rows.includes(feature)) {
        rows.push(feature);
      }
    }
  }
  return rows;
});

function includesFeature(code: string, feature: string): boolean {
  return planFeatureSet(code).includes(feature);
}

function selectPlan(plan: PublicPlan): void {
  selected.value = plan;
}

function onPickCode(code: string): void {
  const plan = catalog.value.find((item) => item.code === code);
  if (plan) {
    selectPlan(plan);
  }
}

function moveSelection(delta: number): void {
  const index = catalog.value.findIndex((plan) => plan.code === selected.value.code);
  const next = catalog.value[(index + delta + catalog.value.length) % catalog.value.length];
  if (next) {
    selectPlan(next);
  }
}

function onPlanKey(event: KeyboardEvent): void {
  if (event.key === 'ArrowRight' || event.key === 'ArrowDown') {
    event.preventDefault();
    moveSelection(1);
  } else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
    event.preventDefault();
    moveSelection(-1);
  }
}

function choose(plan: PublicPlan): void {
  selected.value = plan;
  step.value = 'account';
}

function backToPlans(): void {
  step.value = 'plans';
}

async function createAccount(values: RegisterForm): Promise<void> {
  try {
    await session.register({
      businessName: values.businessName,
      firstName: values.firstName,
      lastName: values.lastName,
      email: values.email,
      password: values.password,
      ...(plansLive.value ? { planCode: selected.value.code } : {}),
    });
    const chosen = selected.value.code;
    const assigned = plansLive.value && chosen !== 'FREE';
    const pending = !plansLive.value && chosen !== 'FREE';
    await router.replace(
      assigned || pending
        ? { name: 'business-plan', query: assigned ? { asignado: chosen } : { pendiente: chosen } }
        : { name: 'home' },
    );
  } catch (error) {
    submitError.value = describeApiError(error);
  }
}

const onSubmit = handleSubmit(async (values) => {
  submitError.value = null;
  await createAccount(values);
});

</script>

<template>
  <Transition name="step" mode="out-in">
  <div v-if="step === 'plans'" key="plans">
    <div class="mb-6 text-center sm:mb-8">
      <p class="mb-2 mt-0 text-sm font-medium text-primary">Paso 1 de 2</p>
      <h1 class="mb-2 mt-0 text-2xl font-medium text-surface-900 dark:text-surface-0 sm:text-3xl">Elige el plan de tu negocio</h1>
      <p class="mx-auto m-0 max-w-2xl text-sm text-muted-color sm:text-base">
        El plan que elijas queda en el negocio al crear la cuenta. No hay cobro en esta pantalla.
        <template v-if="!plansLive"> Si el catálogo no responde, el negocio empieza en Gratis y el cambio se pide después en Mi plan.</template>
      </p>
    </div>
    <div class="mb-5 flex flex-wrap items-center justify-center gap-3 sm:justify-between">
      <SelectButton
        :model-value="selected.code"
        :options="catalog"
        option-label="name"
        option-value="code"
        :allow-empty="false"
        aria-label="Cambiar de plan"
        @update:model-value="onPickCode"
      />
      <Button
        type="button"
        outlined
        severity="secondary"
        :icon="comparing ? 'pi pi-th-large' : 'pi pi-table'"
        :label="comparing ? 'Ver tarjetas' : 'Comparar'"
        @click="comparing = !comparing"
      />
    </div>
    <div v-if="!comparing" class="grid grid-cols-1 items-stretch gap-4 sm:grid-cols-2 sm:gap-6 xl:grid-cols-3" role="radiogroup" aria-label="Planes disponibles" @keydown="onPlanKey">
      <Card
        v-for="plan in catalog"
        :key="plan.code"
        class="plan-card h-full"
        :class="selected.code === plan.code ? 'plan-card--selected' : ''"
        role="radio"
        :aria-checked="selected.code === plan.code"
        tabindex="0"
        @click="selectPlan(plan)"
        @keydown.enter.prevent="choose(plan)"
      >
        <template #title>
          <span class="flex flex-wrap items-center justify-between gap-2">
            <span class="inline-flex items-center gap-2">
              <i :class="selected.code === plan.code ? 'pi pi-check-circle text-primary' : 'pi pi-circle text-muted-color'" aria-hidden="true" />
              {{ plan.name }}
            </span>
            <Tag v-if="plan.code === RECOMMENDED_PLAN_CODE" value="Recomendado" />
          </span>
        </template>
        <template #subtitle>{{ planAudience(plan.code) }}</template>
        <template #content>
          <p class="m-0 text-2xl font-medium text-surface-900 dark:text-surface-0 sm:text-3xl">{{ priceLine(plan) }}</p>
          <p class="mb-0 mt-3 min-h-12 text-sm leading-6 text-muted-color">{{ plan.description }}</p>
          <Divider />
          <ul class="m-0 list-none space-y-3 p-0">
            <li v-for="item in highlights(plan)" :key="item" class="flex items-start gap-3">
              <i class="pi pi-check mt-1 text-primary" />
              <span>{{ item }}</span>
            </li>
          </ul>
        </template>
        <template #footer>
          <Button
            type="button"
            class="w-full"
            size="large"
            :severity="selected.code === plan.code ? undefined : 'secondary'"
            :outlined="selected.code !== plan.code"
            :label="plan.code === 'FREE' ? 'Empezar gratis' : 'Continuar'"
            @click.stop="choose(plan)"
          />
        </template>
      </Card>
    </div>
    <div v-else class="card mb-0 overflow-x-auto">
      <table class="plan-compare w-full min-w-[36rem] border-collapse text-sm">
        <thead>
          <tr>
            <th class="text-left">Incluye</th>
            <th v-for="plan in catalog" :key="plan.code" :class="selected.code === plan.code ? 'is-selected' : ''">
              <button type="button" class="plan-compare-pick" @click="selectPlan(plan)">{{ plan.name }}</button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="feature in compareFeatures" :key="feature">
            <th class="text-left font-normal">{{ feature }}</th>
            <td v-for="plan in catalog" :key="plan.code" :class="selected.code === plan.code ? 'is-selected' : ''">
              <i :class="includesFeature(plan.code, feature) ? 'pi pi-check text-primary' : 'pi pi-minus text-muted-color'" aria-hidden="true" />
              <span class="sr-only">{{ includesFeature(plan.code, feature) ? 'Sí' : 'No' }}</span>
            </td>
          </tr>
          <tr>
            <th class="text-left font-normal">Usuarios</th>
            <td v-for="plan in catalog" :key="`${plan.code}-users`" :class="selected.code === plan.code ? 'is-selected' : ''">
              {{ plan.maxUsers === null ? 'Ilimitados' : formatInteger(plan.maxUsers) }}
            </td>
          </tr>
          <tr>
            <th class="text-left font-normal">Productos</th>
            <td v-for="plan in catalog" :key="`${plan.code}-products`" :class="selected.code === plan.code ? 'is-selected' : ''">
              {{ plan.maxProducts === null ? 'Ilimitados' : formatInteger(plan.maxProducts) }}
            </td>
          </tr>
        </tbody>
      </table>
      <div class="mt-4 flex justify-end">
        <Button type="button" :label="selected.code === 'FREE' ? 'Empezar gratis' : 'Continuar'" @click="choose(selected)" />
      </div>
    </div>
    <p class="mb-0 mt-8 text-center text-sm">
      <span class="text-muted-color">¿Ya tienes cuenta?</span>
      <router-link :to="{ name: 'login' }" class="ml-2 font-medium text-primary">Ingresar</router-link>
    </p>
  </div>
  <form v-else id="registro" key="account" class="mx-auto w-full max-w-lg" novalidate @submit="onSubmit">
    <Card>
      <template #content>
      <Button type="button" label="Volver a los planes" severity="secondary" text icon="pi pi-arrow-left" class="mb-2" @click="backToPlans" />
      <p class="mb-1 mt-0 text-sm font-medium text-primary">Paso 2 de 2</p>
      <h2 class="mb-1 mt-0 text-2xl font-medium text-surface-900 dark:text-surface-0">Datos del negocio</h2>
      <p class="mb-6 mt-0 text-sm text-muted-color">Plan {{ selected.name }} · {{ priceLine(selected) }}. {{ selected.description }}</p>
      <Message v-if="!plansLive && selected.code !== 'FREE'" severity="warn" class="mb-4" :closable="false">
        El catálogo no está disponible. El negocio quedará en Gratis y podrás pedir {{ selected.name }} desde Mi plan.
      </Message>
      <Message v-if="submitError" severity="error" class="mb-4" :closable="false" role="alert">{{ submitError }}</Message>
      <div class="mb-4">
        <label for="register-business" class="mb-2 block text-base font-medium text-surface-900 dark:text-surface-0">Negocio</label>
        <InputText id="register-business" v-model="businessName" v-bind="businessAttrs" maxlength="120" :invalid="Boolean(errors.businessName)" :aria-describedby="errors.businessName ? 'register-business-error' : undefined" :disabled="isSubmitting" fluid autofocus />
        <p v-if="errors.businessName" id="register-business-error" class="mb-0 mt-2 text-sm text-red-500" role="alert">{{ errors.businessName }}</p>
      </div>
      <div class="mb-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label for="register-first" class="mb-2 block text-base font-medium text-surface-900 dark:text-surface-0">Nombre</label>
          <InputText id="register-first" v-model="firstName" v-bind="firstAttrs" maxlength="120" :invalid="Boolean(errors.firstName)" :aria-describedby="errors.firstName ? 'register-first-error' : undefined" :disabled="isSubmitting" fluid />
          <p v-if="errors.firstName" id="register-first-error" class="mb-0 mt-2 text-sm text-red-500" role="alert">{{ errors.firstName }}</p>
        </div>
        <div>
          <label for="register-last" class="mb-2 block text-base font-medium text-surface-900 dark:text-surface-0">Apellido</label>
          <InputText id="register-last" v-model="lastName" v-bind="lastAttrs" maxlength="120" :invalid="Boolean(errors.lastName)" :aria-describedby="errors.lastName ? 'register-last-error' : undefined" :disabled="isSubmitting" fluid />
          <p v-if="errors.lastName" id="register-last-error" class="mb-0 mt-2 text-sm text-red-500" role="alert">{{ errors.lastName }}</p>
        </div>
      </div>
      <div class="mb-4">
        <label for="register-email" class="mb-2 block text-base font-medium text-surface-900 dark:text-surface-0">Correo electrónico</label>
        <InputText id="register-email" v-model="email" v-bind="emailAttrs" type="email" autocomplete="username" :invalid="Boolean(errors.email)" :aria-describedby="errors.email ? 'register-email-error' : undefined" :disabled="isSubmitting" fluid />
        <p v-if="errors.email" id="register-email-error" class="mb-0 mt-2 text-sm text-red-500" role="alert">{{ errors.email }}</p>
      </div>
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label for="register-password" class="mb-2 block text-base font-medium text-surface-900 dark:text-surface-0">Contraseña</label>
          <Password v-model="password" v-bind="passwordAttrs" input-id="register-password" :feedback="false" toggle-mask autocomplete="new-password" :invalid="Boolean(errors.password)" :aria-describedby="errors.password ? 'register-password-error' : undefined" :disabled="isSubmitting" fluid />
          <p v-if="errors.password" id="register-password-error" class="mb-0 mt-2 text-sm text-red-500" role="alert">{{ errors.password }}</p>
        </div>
        <div>
          <label for="register-confirm" class="mb-2 block text-base font-medium text-surface-900 dark:text-surface-0">Confirmar contraseña</label>
          <Password v-model="confirmPassword" v-bind="confirmAttrs" input-id="register-confirm" :feedback="false" toggle-mask autocomplete="new-password" :invalid="Boolean(errors.confirmPassword)" :aria-describedby="errors.confirmPassword ? 'register-confirm-error' : undefined" :disabled="isSubmitting" fluid />
          <p v-if="errors.confirmPassword" id="register-confirm-error" class="mb-0 mt-2 text-sm text-red-500" role="alert">{{ errors.confirmPassword }}</p>
        </div>
      </div>
      <Button type="submit" :label="submitLabel" class="mt-6 w-full" :loading="isSubmitting" />
      <p class="mb-0 mt-4 text-center text-sm">
        <span class="text-muted-color">¿Ya tienes cuenta?</span>
        <router-link :to="{ name: 'login' }" class="ml-2 font-medium text-primary">Ingresar</router-link>
      </p>
      </template>
    </Card>
  </form>
  </Transition>
</template>

<style scoped>
.step-enter-active,
.step-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.step-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.step-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.plan-card {
  border: 1px solid var(--surface-border);
  cursor: pointer;
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.plan-card:hover {
  transform: translateY(-4px);
  border-color: var(--primary-color);
}

.plan-card--selected,
.plan-card:focus-visible {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px var(--primary-color);
  outline: none;
}

.plan-compare th,
.plan-compare td {
  border-bottom: 1px solid var(--surface-border);
  padding: 0.75rem;
  text-align: center;
}

.plan-compare th:first-child,
.plan-compare td:first-child {
  text-align: left;
  min-width: 12rem;
}

.plan-compare .is-selected {
  background: color-mix(in srgb, var(--primary-color), transparent 90%);
}

.plan-compare-pick {
  border: 0;
  background: transparent;
  color: var(--text-color);
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

@media (prefers-reduced-motion: reduce) {
  .plan-card:hover {
    transform: none;
  }
}

.plan-card :deep(.p-card-body) {
  display: flex;
  height: 100%;
  flex-direction: column;
}

.plan-card :deep(.p-card-content) {
  flex: 1;
}
</style>
