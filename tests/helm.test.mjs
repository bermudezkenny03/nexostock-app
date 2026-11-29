import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = (path) => readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');

const services = [
  'auth-service',
  'products-service',
  'inventory-service',
  'sales-service',
  'reports-service',
  'insights-service',
  'api-gateway',
  'frontend',
];

test('el chart nombra cada servicio y el gateway que usa nginx', () => {
  const values = read('deploy/helm/nexostock/values.yaml');
  for (const service of services) {
    assert.match(values, new RegExp(`^  ${service}:`, 'm'));
  }
  assert.match(values, /serviceName: nexostock-gateway/);
  assert.match(values, /nexostock-insights-service/);
  assert.match(values, /metrics_path|probePath: \/api\/health/);
  const chart = read('deploy/helm/nexostock/Chart.yaml');
  assert.match(chart, /^name: nexostock/m);
  const lab = read('deploy/helm/nexostock/values-lab.yaml');
  assert.match(lab, /laboratorio-internal-key/);
  assert.doesNotMatch(lab, /local-dev-jwt-secret-not-for-production/);
  assert.match(read('deploy/helm/nexostock/files/create-databases.sh'), /auth products inventory sales/);
  assert.match(read('deploy/helm/nexostock/files/rules.yml'), /< 0\.99/);
  assert.match(read('docs/DESPLIEGUE-KUBERNETES.md'), /helm upgrade --install nexostock/);
});

test('helm template renderiza los workloads del laboratorio', (t) => {
  const candidates = ['helm', 'helm.exe'];
  let binary = '';
  for (const candidate of candidates) {
    const found = spawnSync(candidate, ['version', '--short'], { encoding: 'utf8' });
    if (found.status === 0) {
      binary = candidate;
      break;
    }
  }
  if (!binary) {
    const docker = spawnSync('docker', ['version', '--format', '{{.Server.Version}}'], { encoding: 'utf8' });
    if (docker.status !== 0) {
      t.skip('hace falta helm o docker para renderizar el chart');
      return;
    }
    const rendered = spawnSync(
      'docker',
      [
        'run',
        '--rm',
        '-v',
        `${process.cwd()}/deploy/helm/nexostock:/chart`,
        'alpine/helm:3.16.4',
        'template',
        'nexostock',
        '/chart',
        '-f',
        '/chart/values.yaml',
        '-f',
        '/chart/values-lab.yaml',
        '--set',
        'ingress.enabled=true',
      ],
      { encoding: 'utf8' },
    );
    assert.equal(rendered.status, 0, rendered.stderr);
    assertRendered(rendered.stdout);
    return;
  }
  const rendered = spawnSync(
    binary,
    [
      'template',
      'nexostock',
      'deploy/helm/nexostock',
      '-f',
      'deploy/helm/nexostock/values.yaml',
      '-f',
      'deploy/helm/nexostock/values-lab.yaml',
      '--set',
      'ingress.enabled=true',
    ],
    { encoding: 'utf8' },
  );
  assert.equal(rendered.status, 0, rendered.stderr);
  assertRendered(rendered.stdout);
});

function assertRendered(manifest) {
  for (const service of services) {
    assert.match(manifest, new RegExp(`component: ${service}`));
  }
  assert.match(manifest, /name: nexostock-gateway/);
  assert.match(manifest, /kind: StatefulSet/);
  assert.match(manifest, /kind: Ingress/);
  assert.match(manifest, /nexostock-gateway\.nexostock\.svc:3000/);
  assert.match(manifest, /postgresql:\/\/nexostock:\$\(POSTGRES_PASSWORD\)@postgres:5432\/auth\?schema=auth/);
  assert.match(manifest, /prisma migrate deploy && node dist\/bootstrap.js/);
  assert.doesNotMatch(manifest, /local-dev-jwt-secret/);
}
