import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = (path) => readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');

test('Argo CD sincroniza el chart y se corrige solo', (t) => {
  const application = read('gitops/argocd/application.yaml');
  assert.match(application, /kind: Application/);
  assert.match(application, /apiVersion: argoproj.io\/v1alpha1/);
  assert.match(application, /repoURL: https:\/\/github.com\/bermudezkenny03\/nexostock-app.git/);
  assert.match(application, /path: deploy\/helm\/nexostock/);
  assert.match(application, /- values.yaml/);
  assert.doesNotMatch(application, /values-lab\.yaml/);
  assert.match(application, /namespace: nexostock/);
  assert.match(application, /prune: true/);
  assert.match(application, /selfHeal: true/);
  assert.match(application, /CreateNamespace=true/);

  const project = read('gitops/argocd/project.yaml');
  assert.match(project, /kind: AppProject/);
  assert.match(project, /namespace: nexostock/);
  assert.match(project, /https:\/\/github.com\/bermudezkenny03\/nexostock-app.git/);
  assert.doesNotMatch(project, /namespace: '\*'/);

  const kustomization = read('gitops/argocd/kustomization.yaml');
  assert.match(kustomization, /project.yaml/);
  assert.match(kustomization, /application.yaml/);

  const doc = read('docs/GITOPS.md');
  assert.match(doc, /Argo CD/);
  assert.match(doc, /kubectl apply -k gitops\/argocd/);
  assert.match(doc, /selfHeal/);

  let rendered = spawnSync('kubectl', ['kustomize', 'gitops/argocd'], { encoding: 'utf8' });
  if (rendered.error) {
    rendered = spawnSync(
      'docker',
      [
        'run',
        '--rm',
        '-v',
        `${process.cwd()}:/work`,
        '-w',
        '/work',
        'registry.k8s.io/kustomize/kustomize:v5.4.3',
        'build',
        'gitops/argocd',
      ],
      { encoding: 'utf8' },
    );
  }
  assert.equal(rendered.status, 0, rendered.stderr);
  assert.match(rendered.stdout, /kind: AppProject/);
  assert.match(rendered.stdout, /kind: Application/);
  assert.match(rendered.stdout, /selfHeal: true/);
});
