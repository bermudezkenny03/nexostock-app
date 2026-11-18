<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue';
import { useSessionStore } from '@/modules/auth';
import { describeApiError } from '@/shared/api';
import { usePermissions } from '@/shared/composables/usePermissions';
import { Permission } from '@/shared/constants/permissions';
import { advisorApi } from '../api/advisorApi';

interface Burbuja {
  id: number;
  rol: 'usuario' | 'asesor';
  texto: string;
  foto?: string;
  fuera?: boolean;
  consultados?: { producto: string; stock_actual: number; alcanza?: string | null }[];
}

const session = useSessionStore();
const { can } = usePermissions();
const esPropietario = computed(() => (session.user?.roles ?? []).includes('OWNER'));
const visible = computed(
  () => esPropietario.value && can(Permission.REPORTS_VIEW) && !session.isPlatform,
);
const abierto = ref(false);
const amplio = ref(false);
const pregunta = ref('');
const foto = ref('');
const avisoFoto = ref('');
const enviando = ref(false);
const mensajes = ref<Burbuja[]>([]);
const lista = ref<HTMLElement | null>(null);
const campo = ref<HTMLTextAreaElement | null>(null);
const archivo = ref<HTMLInputElement | null>(null);
let consecutivo = 0;

const puedeInventario = computed(() => can([Permission.INVENTORY_VIEW, Permission.PRODUCTS_VIEW, Permission.SALES_VIEW]));
const ideas = computed(() => [
  ...(puedeInventario.value ? ['¿Qué se puede agotar?', '¿Qué compro esta semana?'] : []),
  '¿Qué se vende junto?',
]);
const nombre = computed(() => session.user?.firstName?.trim() || '');
const saludoInicial = computed(() =>
  nombre.value
    ? `Hola ${nombre.value}, ¿qué deseas consultar el día de hoy?`
    : 'Hola, ¿qué deseas consultar el día de hoy?',
);
const SILENCIO_MS = 60_000;
const CIERRE_MS = 2_500;
let silencio: ReturnType<typeof setTimeout> | undefined;
let cierre: ReturnType<typeof setTimeout> | undefined;

function alternar(): void {
  abierto.value = !abierto.value;
}

function cancelarTiempos(): void {
  if (silencio) clearTimeout(silencio);
  if (cierre) clearTimeout(cierre);
  silencio = undefined;
  cierre = undefined;
}

function reiniciar(): void {
  cancelarTiempos();
  mensajes.value = [];
  pregunta.value = '';
  foto.value = '';
  avisoFoto.value = '';
}

function programarSilencio(): void {
  if (cierre) clearTimeout(cierre);
  cierre = undefined;
  if (silencio) clearTimeout(silencio);
  silencio = setTimeout(() => {
    if (!abierto.value || mensajes.value.length === 0 || enviando.value) return;
    mensajes.value.push({
      id: ++consecutivo,
      rol: 'asesor',
      texto: 'Si no tienes otra pregunta, me despido.',
    });
    cierre = setTimeout(() => reiniciar(), CIERRE_MS);
  }, SILENCIO_MS);
}

function cerrar(): void {
  abierto.value = false;
}

function ampliar(): void {
  amplio.value = !amplio.value;
}

function onTecla(evento: KeyboardEvent): void {
  if (evento.key === 'Escape') cerrar();
}

watch(abierto, async (visible) => {
  if (!visible) return;
  await nextTick();
  campo.value?.focus();
});

watch(mensajes, async () => {
  await nextTick();
  if (lista.value) lista.value.scrollTop = lista.value.scrollHeight;
}, { deep: true });

watch(enviando, async () => {
  await nextTick();
  if (lista.value) lista.value.scrollTop = lista.value.scrollHeight;
});

watch(abierto, (visible) => {
  if (visible) window.addEventListener('keydown', onTecla);
  else window.removeEventListener('keydown', onTecla);
});

watch(pregunta, () => {
  if (pregunta.value.trim()) programarSilencio();
});

watch(abierto, (estaAbierto) => {
  if (!estaAbierto) cancelarTiempos();
});

onBeforeUnmount(() => {
  cancelarTiempos();
  window.removeEventListener('keydown', onTecla);
});

async function onFoto(evento: Event): Promise<void> {
  const entrada = evento.target as HTMLInputElement;
  const elegido = entrada.files?.[0];
  entrada.value = '';
  if (!elegido) return;
  try {
    foto.value = await prepararFoto(elegido);
    avisoFoto.value = '';
  } catch (causa) {
    foto.value = '';
    avisoFoto.value = causa instanceof Error ? causa.message : 'No pude preparar la foto.';
  }
}

function quitarFoto(): void {
  foto.value = '';
  avisoFoto.value = '';
}

async function enviar(texto = pregunta.value): Promise<void> {
  const limpio = texto.trim();
  const adjunta = foto.value;
  if ((!limpio && !adjunta) || enviando.value) return;
  cancelarTiempos();
  pregunta.value = '';
  foto.value = '';
  avisoFoto.value = '';
  mensajes.value.push({
    id: ++consecutivo,
    rol: 'usuario',
    texto: limpio || 'Foto del producto',
    foto: adjunta || undefined,
  });
  enviando.value = true;
  try {
    const historial = mensajes.value.slice(0, -1).slice(-6).map((mensaje) => ({
      rol: mensaje.rol,
      texto: mensaje.texto.slice(0, 500),
    }));
    const respuesta = await advisorApi.asesorar({
      pregunta: limpio,
      imagen: adjunta || undefined,
      historial,
    });
    const consulta = respuesta.tipo === 'consulta';
    mensajes.value.push({
      id: ++consecutivo,
      rol: 'asesor',
      texto: respuesta.mensaje,
      fuera: respuesta.fuera_de_tema,
      consultados: consulta ? respuesta.resumen.consultados : undefined,
    });
    if (respuesta.tipo === 'despedida') {
      cierre = setTimeout(() => reiniciar(), CIERRE_MS);
    } else {
      programarSilencio();
    }
  } catch (causa) {
    mensajes.value.push({ id: ++consecutivo, rol: 'asesor', texto: describeApiError(causa), fuera: true });
    programarSilencio();
  } finally {
    enviando.value = false;
    await nextTick();
    campo.value?.focus();
  }
}

async function prepararFoto(archivo: File): Promise<string> {
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(archivo.type)) {
    throw new Error('La foto tiene que ser JPG, PNG o WebP.');
  }
  const bitmap = await createImageBitmap(archivo);
  const escala = Math.min(1, 1024 / Math.max(bitmap.width, bitmap.height));
  const lienzo = document.createElement('canvas');
  lienzo.width = Math.max(1, Math.round(bitmap.width * escala));
  lienzo.height = Math.max(1, Math.round(bitmap.height * escala));
  const contexto = lienzo.getContext('2d');
  if (!contexto) {
    bitmap.close();
    throw new Error('No pude preparar la foto.');
  }
  contexto.drawImage(bitmap, 0, 0, lienzo.width, lienzo.height);
  bitmap.close();
  const datos = lienzo.toDataURL('image/jpeg', 0.72);
  if (datos.length > 1_800_000) throw new Error('La foto quedó muy pesada. Prueba con otra.');
  return datos;
}

function onEnter(evento: KeyboardEvent): void {
  if (evento.shiftKey) return;
  evento.preventDefault();
  void enviar();
}
</script>

<template>
  <button
    v-if="visible"
    type="button"
    class="layout-topbar-action"
    :class="{ 'layout-topbar-action-highlight': abierto }"
    aria-label="Abrir a Nia"
    :aria-expanded="abierto"
    @click="alternar"
  >
    <i class="pi pi-comments" />
  </button>

  <Teleport to="body">
    <div v-if="abierto && visible" class="chat-panel" :class="{ amplio }" role="dialog" aria-label="Chat de Nia">
      <header class="chat-cabeza">
        <div class="chat-identidad">
          <span class="chat-agente" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 3v2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
              <circle cx="12" cy="3" r="1" fill="currentColor" />
              <rect x="5" y="6" width="14" height="11" rx="3" stroke="currentColor" stroke-width="1.8" />
              <circle cx="9.5" cy="11" r="1.2" fill="currentColor" />
              <circle cx="14.5" cy="11" r="1.2" fill="currentColor" />
              <path d="M9 14.5h6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
              <path d="M4 11H2.5M22 11h-1.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
            </svg>
          </span>
          <div>
            <div class="chat-titulo">Nia</div>
            <div class="chat-negocio">Listo para ayudarte</div>
          </div>
        </div>
        <div class="chat-acciones">
          <button
            type="button"
            class="chat-cerrar"
            aria-label="Borrar conversación"
            :disabled="enviando || mensajes.length === 0"
            @click="reiniciar"
          >
            <i class="pi pi-trash" />
          </button>
          <button
            type="button"
            class="chat-cerrar"
            :aria-label="amplio ? 'Reducir chat' : 'Ampliar chat'"
            :aria-pressed="amplio"
            @click="ampliar"
          >
            <i :class="amplio ? 'pi pi-window-minimize' : 'pi pi-window-maximize'" />
          </button>
          <button type="button" class="chat-cerrar" aria-label="Cerrar chat" @click="cerrar">
            <i class="pi pi-times" />
          </button>
        </div>
      </header>

      <div ref="lista" class="chat-lista">
        <div v-if="mensajes.length === 0" class="chat-vacio">
          <div class="chat-saludo-fila">
            <i class="pi pi-sparkles chat-saludo-icono" aria-hidden="true" />
            <div class="chat-bienvenida">
              <p>{{ saludoInicial }}</p>
              <p class="chat-pista">Puedes preguntarme por el stock, qué comprar, lo más vendido o adjuntar la foto de un producto.</p>
            </div>
          </div>
          <p class="chat-ejemplos-titulo">Ejemplos de preguntas</p>
          <div class="chat-ideas">
            <button v-for="idea in ideas" :key="idea" type="button" @click="enviar(idea)">{{ idea }}</button>
          </div>
        </div>

        <article v-for="mensaje in mensajes" :key="mensaje.id" class="burbuja" :class="[mensaje.rol, { 'con-foto': mensaje.foto }]">
          <figure v-if="mensaje.foto" class="chat-foto-enviada">
            <img :src="mensaje.foto" alt="Foto enviada" />
          </figure>
          <p v-if="mensaje.texto">{{ mensaje.texto }}</p>
        </article>

        <div v-if="enviando" class="burbuja asesor chat-escribiendo" role="status" aria-label="Nia está escribiendo">
          <div class="punto" />
          <div class="punto" />
          <div class="punto" />
        </div>
      </div>

      <form class="chat-entrada" @submit.prevent="enviar()">
        <div v-if="foto" class="chat-foto">
          <img :src="foto" alt="Foto adjunta" />
          <button type="button" aria-label="Quitar foto" @click="quitarFoto">
            <i class="pi pi-times" />
          </button>
        </div>
        <p v-if="avisoFoto" class="chat-aviso">{{ avisoFoto }}</p>
        <div class="chat-fila">
          <div class="chat-campo">
            <textarea
              ref="campo"
              v-model="pregunta"
              rows="1"
              placeholder="Escribe tu pregunta..."
              aria-label="Pregunta para Nia"
              @keydown.enter="onEnter"
            />
            <input
              ref="archivo"
              class="chat-archivo"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              aria-label="Adjuntar foto del producto"
              @change="onFoto"
            />
            <button
              type="button"
              class="chat-adjuntar"
              :class="{ 'chat-adjuntar-activa': foto }"
              aria-label="Adjuntar foto"
              :disabled="enviando"
              @click="archivo?.click()"
            >
              <i class="pi pi-image" />
            </button>
          </div>
          <button class="chat-enviar" type="submit" aria-label="Enviar" :disabled="enviando || (!pregunta.trim() && !foto)">
            <i class="pi pi-send" />
          </button>
        </div>
      </form>
    </div>
  </Teleport>
</template>

<style scoped>
.chat-panel {
  position: fixed;
  right: 1.25rem;
  bottom: 1.25rem;
  z-index: 996;
  display: flex;
  flex-direction: column;
  width: min(22rem, calc(100vw - 1.5rem));
  height: min(29rem, calc(100vh - 5.5rem));
  background: var(--surface-card);
  border: 1px solid var(--surface-border);
  border-radius: 1.25rem;
  overflow: hidden;
  box-shadow: 0 16px 40px color-mix(in srgb, var(--text-color) 12%, transparent);
  transition: width 0.18s ease, height 0.18s ease;
}

.chat-panel.amplio {
  width: min(30rem, calc(100vw - 2rem));
  height: auto;
  max-height: min(36rem, calc(100vh - 2.5rem));
}

.chat-panel.amplio .chat-lista {
  flex: 0 1 auto;
}

.chat-cabeza {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.1rem;
  border-bottom: 1px solid var(--surface-border);
}

.chat-identidad {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  min-width: 0;
}

.chat-agente {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 2.25rem;
  height: 2.25rem;
  flex-shrink: 0;
  border-radius: 999px;
  background: color-mix(in srgb, var(--primary-color) 14%, var(--surface-card));
  color: var(--primary-color);
}

.chat-agente svg {
  width: 1.25rem;
  height: 1.25rem;
}

.chat-titulo {
  font-weight: 600;
  color: var(--text-color);
}

.chat-negocio {
  color: var(--text-muted-color);
  font-size: 0.85rem;
}

.chat-acciones {
  display: flex;
  align-items: center;
  gap: 0.15rem;
}

.chat-cerrar {
  border: 0;
  background: transparent;
  color: var(--text-muted-color);
  width: 2rem;
  height: 2rem;
  border-radius: 999px;
  cursor: pointer;
}

.chat-cerrar:disabled {
  opacity: 0.35;
  cursor: default;
}

.chat-cerrar:hover {
  background: var(--surface-hover);
  color: var(--text-color);
}

.chat-lista {
  flex: 1 1 auto;
  min-height: 0;
  overflow: auto;
  padding: 1rem 1.1rem 1.25rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.chat-saludo-fila {
  display: flex;
  align-items: flex-start;
  gap: 0.45rem;
}

.chat-saludo-icono {
  flex-shrink: 0;
  margin-top: 0.15rem;
  color: var(--primary-color);
  font-size: 0.95rem;
}

.chat-bienvenida {
  padding: 0.7rem 0.8rem;
  border-radius: 1rem;
  background: var(--surface-ground);
  border-bottom-left-radius: 0.3rem;
}

.chat-bienvenida p {
  margin: 0;
  color: var(--text-color);
  line-height: 1.45;
}

.chat-pista {
  margin-top: 0.45rem !important;
  color: var(--text-muted-color);
  font-size: 0.85rem;
}

.chat-ejemplos-titulo {
  margin: 0.9rem 0 0.45rem;
  color: var(--text-muted-color);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.chat-ideas {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.35rem;
}

.chat-ideas button {
  width: auto;
  max-width: 100%;
  border: 1px solid var(--surface-border);
  background: var(--surface-card);
  color: var(--text-color);
  border-radius: 0.65rem;
  padding: 0.35rem 0.65rem;
  cursor: pointer;
  text-align: left;
  line-height: 1.3;
  font-size: 0.9rem;
}

.chat-ideas button:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.chat-ideas button:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.burbuja {
  max-width: 92%;
  padding: 0.75rem 0.9rem;
  border-radius: 1rem;
  line-height: 1.45;
}

.burbuja p {
  margin: 0;
  white-space: pre-wrap;
}

.burbuja.usuario {
  align-self: flex-end;
  background: var(--primary-color);
  color: var(--primary-contrast-color);
  border-bottom-right-radius: 0.3rem;
}

.burbuja.asesor {
  align-self: flex-start;
  background: var(--surface-ground);
  color: var(--text-color);
  border-bottom-left-radius: 0.3rem;
}

.chat-detalle {
  list-style: none;
  margin: 0.7rem 0 0;
  padding: 0.65rem 0 0;
  border-top: 1px solid var(--surface-border);
}

.chat-detalle li {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  padding: 0.35rem 0;
}

.chat-detalle span {
  color: var(--text-muted-color);
  font-size: 0.85rem;
}

.chat-escribiendo {
  display: flex;
  align-items: center;
  gap: 5px;
  width: fit-content;
  min-height: 2.6rem;
  color: var(--text-color);
}

.chat-escribiendo .punto {
  flex: 0 0 8px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: currentColor;
  animation: chat-punto 1.05s infinite ease-in-out;
  animation-duration: 1.05s !important;
}

.chat-escribiendo .punto:nth-child(2) {
  animation-delay: 0.16s;
}

.chat-escribiendo .punto:nth-child(3) {
  animation-delay: 0.32s;
}

@keyframes chat-punto {
  0%,
  80%,
  100% {
    transform: translateY(0);
    opacity: 0.35;
  }

  40% {
    transform: translateY(-6px);
    opacity: 1;
  }
}

.chat-entrada {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: flex-end;
  padding: 0.85rem 1rem 1rem;
  border-top: 1px solid var(--surface-border);
}

.chat-fila {
  display: flex;
  align-items: flex-end;
  gap: 0.5rem;
  width: 100%;
  min-width: 0;
}

.chat-campo {
  position: relative;
  flex: 1 1 0;
  min-width: 0;
}

.chat-entrada textarea {
  width: 100%;
  box-sizing: border-box;
  resize: none;
  border: 1px solid var(--surface-border);
  background: var(--surface-ground);
  color: var(--text-color);
  border-radius: 0.9rem;
  padding: 0.7rem 2.6rem 0.7rem 0.85rem;
  font: inherit;
  min-height: 2.75rem;
  max-height: 7rem;
}

.chat-entrada textarea:focus {
  outline: 1px solid var(--primary-color);
  border-color: var(--primary-color);
}

.chat-archivo {
  display: none;
}

.burbuja.con-foto {
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  width: min(100%, 18.5rem);
  padding: 0.4rem;
}

.burbuja.con-foto p {
  padding: 0.1rem 0.5rem 0.35rem;
}

.chat-foto-enviada {
  margin: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 10rem;
  background: #fff;
  border-radius: 0.75rem;
  overflow: hidden;
}

.chat-foto-enviada img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.chat-aviso {
  flex: 1 0 100%;
}

.chat-foto {
  position: relative;
  flex: 0 0 auto;
  align-self: flex-end;
  margin-left: auto;
  width: 7.5rem;
  height: 7.5rem;
  padding: 0;
  border-radius: 0.9rem;
  background: #fff;
  box-shadow: 0 6px 16px color-mix(in srgb, var(--text-color) 16%, transparent);
}

.chat-foto img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  border-radius: inherit;
  display: block;
}

.chat-foto button,
.chat-adjuntar {
  border: 0;
  background: transparent;
  color: var(--text-muted-color);
  cursor: pointer;
}

.chat-foto button {
  position: absolute;
  top: 0.3rem;
  right: 0.3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 1.45rem;
  height: 1.45rem;
  border-radius: 999px;
  background: color-mix(in srgb, #111 70%, transparent);
  color: #fff;
}

.chat-adjuntar {
  position: absolute;
  right: 0.15rem;
  bottom: 0.15rem;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 2.35rem;
  height: 2.35rem;
  border-radius: 999px;
}

.chat-adjuntar:hover,
.chat-adjuntar-activa {
  color: var(--primary-color);
}

.chat-foto button:hover {
  background: #111;
  color: #fff;
}

.chat-adjuntar:disabled {
  opacity: 0.45;
  cursor: default;
}

.chat-aviso {
  margin: 0;
  color: var(--text-muted-color);
  font-size: 0.8rem;
}

.chat-enviar {
  flex: 0 0 2.75rem;
  width: 2.75rem;
  height: 2.75rem;
  border: 0;
  border-radius: 999px;
  background: var(--primary-color);
  color: var(--primary-contrast-color);
  cursor: pointer;
}

.chat-enviar:disabled {
  opacity: 0.45;
  cursor: default;
}
</style>
