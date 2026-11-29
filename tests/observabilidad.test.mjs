import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = (path) => readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');

test('el frontend no publica las métricas', () => {
  const nginx = read('frontend/nginx.conf');
  const metrics = nginx.indexOf('location = /api/metrics');
  const proxy = nginx.indexOf('location ^~ /api/');
  assert.ok(metrics > 0);
  assert.ok(metrics < proxy);
  assert.match(nginx.slice(metrics, proxy), /return 404;/);
});

test('Prometheus calcula el SLO de disponibilidad en 99 por ciento', () => {
  const rules = read('deploy/helm/nexostock/files/rules.yml');
  assert.match(rules, /nexostock_health_probe_total\{result="ok"\}/);
  assert.match(rules, /< 0\.99/);
  assert.match(rules, /slo: gateway-availability/);
  const prometheus = read('deploy/observability/prometheus.yml');
  assert.match(prometheus, /metrics_path: \/api\/metrics/);
  assert.match(prometheus, /api-gateway:3000/);
});

test('Grafana muestra el SLI y la latencia del gateway', () => {
  const dashboard = JSON.parse(read('deploy/helm/nexostock/files/nexostock.json'));
  assert.equal(dashboard.uid, 'nexostock-gateway');
  const titles = dashboard.panels.map((panel) => panel.title);
  assert.ok(titles.includes('Disponibilidad (SLI 5m)'));
  assert.ok(titles.includes('Latencia p95 por ruta'));
  const expressions = dashboard.panels.flatMap((panel) => panel.targets.map((target) => target.expr));
  assert.ok(expressions.some((expr) => expr.includes('nexostock_health_probe_total')));
  assert.ok(expressions.some((expr) => expr.includes('histogram_quantile(0.95')));
  const compose = read('docker-compose.observability.yml');
  assert.match(compose, /prom\/prometheus:v2\.55\.1/);
  assert.match(compose, /grafana\/grafana:11\.4\.0/);
  assert.match(compose, /retention.time=30d/);
  assert.match(compose, /deploy\/helm\/nexostock\/files\/rules.yml/);
  assert.match(compose, /deploy\/helm\/nexostock\/files\/nexostock.json/);
  assert.doesNotMatch(compose, /laboratorio/);
});

test('el documento define el SLI, el SLO y la ventana', () => {
  const doc = read('docs/OBSERVABILIDAD.md');
  assert.match(doc, /SLI/);
  assert.match(doc, /99 %/);
  assert.match(doc, /30 días/);
  assert.match(doc, /\/api\/metrics/);
});
