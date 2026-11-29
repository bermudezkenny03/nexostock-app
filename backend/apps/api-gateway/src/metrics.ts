const BUCKETS = [0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10];

const ROUTE_PREFIXES = [
  'auth',
  'platform',
  'business',
  'users',
  'roles',
  'modules',
  'permissions',
  'categories',
  'products',
  'inventory',
  'sales',
  'reports',
];

type Histogram = { buckets: number[]; sum: number; count: number };

const requests = new Map<string, number>();
const durations = new Map<string, Histogram>();
const probes = new Map<string, number>();
const upstreams = new Map<string, number>();

export function routeGroup(path: string): string {
  const pathname = path.split('?')[0];
  if (pathname === '/api/health') {
    return 'health';
  }
  if (pathname === '/api/metrics') {
    return 'metrics';
  }
  for (const name of ROUTE_PREFIXES) {
    const prefix = `/api/${name}`;
    if (pathname === prefix || pathname.startsWith(`${prefix}/`)) {
      return name;
    }
  }
  return 'other';
}

export function observeHttp(method: string, path: string, status: number, seconds: number): void {
  const route = routeGroup(path);
  const verb = /^[A-Z]+$/.test(method) ? method : 'OTHER';
  const code = Number.isInteger(status) ? String(status) : '0';
  add(requests, `${verb}|${route}|${code}`, 1);

  const sample = Number.isFinite(seconds) && seconds >= 0 ? seconds : 0;
  const histogram = durations.get(route) ?? {
    buckets: BUCKETS.map(() => 0),
    sum: 0,
    count: 0,
  };
  const index = BUCKETS.findIndex((bound) => sample <= bound);
  if (index >= 0) {
    histogram.buckets[index] += 1;
  }
  histogram.sum += sample;
  histogram.count += 1;
  durations.set(route, histogram);
}

export function recordHealth(upstreamStatus: Record<string, 'up' | 'down'>): void {
  const names = Object.keys(upstreamStatus).sort();
  const degraded = names.some((name) => upstreamStatus[name] !== 'up');
  add(probes, degraded ? 'degraded' : 'ok', 1);
  upstreams.clear();
  for (const name of names) {
    upstreams.set(name, upstreamStatus[name] === 'up' ? 1 : 0);
  }
}

export function renderMetrics(): string {
  const lines: string[] = [];
  counter(
    lines,
    'nexostock_http_requests_total',
    'Solicitudes atendidas por el gateway.',
    requests,
    (key) => {
      const [method, route, status] = key.split('|');
      return `method="${method}",route="${route}",status="${status}"`;
    },
  );
  histogram(
    lines,
    'nexostock_http_request_duration_seconds',
    'Duración de las solicitudes atendidas por el gateway.',
    durations,
  );
  counter(
    lines,
    'nexostock_health_probe_total',
    'Sondas de salud del gateway. ok significa que todos los servicios respondieron.',
    probes,
    (result) => `result="${result}"`,
  );
  gauge(
    lines,
    'nexostock_upstream_up',
    '1 si el servicio respondió en la última sonda.',
    upstreams,
    (name) => `upstream="${name}"`,
  );
  return `${lines.join('\n')}\n`;
}

export function resetMetrics(): void {
  requests.clear();
  durations.clear();
  probes.clear();
  upstreams.clear();
}

function add(store: Map<string, number>, key: string, value: number): void {
  store.set(key, (store.get(key) ?? 0) + value);
}

function counter(
  lines: string[],
  name: string,
  help: string,
  store: Map<string, number>,
  labels: (key: string) => string,
): void {
  lines.push(`# HELP ${name} ${help}`);
  lines.push(`# TYPE ${name} counter`);
  for (const key of [...store.keys()].sort()) {
    lines.push(`${name}{${labels(key)}} ${store.get(key)}`);
  }
}

function gauge(
  lines: string[],
  name: string,
  help: string,
  store: Map<string, number>,
  labels: (key: string) => string,
): void {
  lines.push(`# HELP ${name} ${help}`);
  lines.push(`# TYPE ${name} gauge`);
  for (const key of [...store.keys()].sort()) {
    lines.push(`${name}{${labels(key)}} ${store.get(key)}`);
  }
}

function histogram(lines: string[], name: string, help: string, store: Map<string, Histogram>): void {
  lines.push(`# HELP ${name} ${help}`);
  lines.push(`# TYPE ${name} histogram`);
  for (const route of [...store.keys()].sort()) {
    const sample = store.get(route);
    if (!sample) {
      continue;
    }
    let cumulative = 0;
    BUCKETS.forEach((bound, index) => {
      cumulative += sample.buckets[index];
      lines.push(`${name}_bucket{route="${route}",le="${bound}"} ${cumulative}`);
    });
    lines.push(`${name}_bucket{route="${route}",le="+Inf"} ${sample.count}`);
    lines.push(`${name}_sum{route="${route}"} ${trim(sample.sum)}`);
    lines.push(`${name}_count{route="${route}"} ${sample.count}`);
  }
}

function trim(value: number): string {
  return Number(value.toFixed(6)).toString();
}
